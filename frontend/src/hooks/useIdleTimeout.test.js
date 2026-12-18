import { act, renderHook } from '@testing-library/react';
import { useIdleTimeout } from './useIdleTimeout';

// Exercises the default configuration (15 min timeout / 60s warning) since
// the module reads env vars once at import time.
const IDLE_TIMEOUT_MS = 900 * 1000;
const IDLE_WARNING_MS = 60 * 1000;

describe('useIdleTimeout', () => {
  beforeEach(() => {
    jest.useFakeTimers();
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  it('shows the warning at (timeout - warning) and fires onTimeout at the deadline if untouched', () => {
    const onTimeout = jest.fn().mockResolvedValue();
    const { result } = renderHook(() => useIdleTimeout({ isActive: true, onTimeout }));

    expect(result.current.showWarning).toBe(false);

    act(() => {
      jest.advanceTimersByTime(IDLE_TIMEOUT_MS - IDLE_WARNING_MS);
    });
    expect(result.current.showWarning).toBe(true);
    expect(onTimeout).not.toHaveBeenCalled();

    act(() => {
      jest.advanceTimersByTime(IDLE_WARNING_MS);
    });
    expect(onTimeout).toHaveBeenCalledTimes(1);
  });

  it('an activity event before the warning resets the deadline', () => {
    const onTimeout = jest.fn().mockResolvedValue();
    const { result } = renderHook(() => useIdleTimeout({ isActive: true, onTimeout }));

    act(() => {
      jest.advanceTimersByTime(IDLE_TIMEOUT_MS / 2);
      document.dispatchEvent(new Event('mousedown'));
      jest.advanceTimersByTime(IDLE_TIMEOUT_MS / 2);
    });

    // Original deadline (IDLE_TIMEOUT_MS from mount) has passed, but
    // activity at the halfway point should have pushed it out further.
    expect(onTimeout).not.toHaveBeenCalled();
    expect(result.current.showWarning).toBe(false);
  });

  it('resetting via staySignedIn prevents onTimeout at the original deadline', () => {
    const onTimeout = jest.fn().mockResolvedValue();
    const { result } = renderHook(() => useIdleTimeout({ isActive: true, onTimeout }));

    act(() => {
      jest.advanceTimersByTime(IDLE_TIMEOUT_MS - IDLE_WARNING_MS);
    });
    expect(result.current.showWarning).toBe(true);

    act(() => {
      result.current.staySignedIn();
    });
    expect(result.current.showWarning).toBe(false);

    act(() => {
      jest.advanceTimersByTime(IDLE_WARNING_MS);
    });
    expect(onTimeout).not.toHaveBeenCalled();
  });

  it('clears all timers when isActive becomes false, preventing a later onTimeout', () => {
    const onTimeout = jest.fn().mockResolvedValue();
    const { result, rerender } = renderHook(
      ({ isActive }) => useIdleTimeout({ isActive, onTimeout }),
      { initialProps: { isActive: true } }
    );

    act(() => {
      jest.advanceTimersByTime(IDLE_TIMEOUT_MS - IDLE_WARNING_MS);
    });
    expect(result.current.showWarning).toBe(true);

    rerender({ isActive: false });
    expect(result.current.showWarning).toBe(false);

    act(() => {
      jest.advanceTimersByTime(IDLE_TIMEOUT_MS);
    });
    expect(onTimeout).not.toHaveBeenCalled();
  });

  it('signOutNow calls onTimeout immediately', () => {
    const onTimeout = jest.fn().mockResolvedValue();
    const { result } = renderHook(() => useIdleTimeout({ isActive: true, onTimeout }));

    act(() => {
      result.current.signOutNow();
    });
    expect(onTimeout).toHaveBeenCalledTimes(1);
  });
});
