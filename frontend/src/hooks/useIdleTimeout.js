import { useEffect, useRef, useState, useCallback } from 'react';

const ACTIVITY_EVENTS = ['mousemove', 'mousedown', 'keydown', 'wheel', 'touchstart'];
const RESCHEDULE_THROTTLE_MS = 1000;

const parsePositiveInt = (raw, fallback) => {
  const n = Number(raw);
  return Number.isFinite(n) && n > 0 ? Math.floor(n) : fallback;
};

const IDLE_TIMEOUT_SECONDS = parsePositiveInt(process.env.REACT_APP_IDLE_TIMEOUT_SECONDS, 900);
const IDLE_WARNING_SECONDS = Math.min(
  parsePositiveInt(process.env.REACT_APP_IDLE_WARNING_SECONDS, 60),
  Math.max(IDLE_TIMEOUT_SECONDS - 1, 1)
);

const IDLE_TIMEOUT_MS = IDLE_TIMEOUT_SECONDS * 1000;
const IDLE_WARNING_MS = IDLE_WARNING_SECONDS * 1000;

/**
 * Bank-style idle session timeout: warns the user with a countdown before
 * forcing onTimeout, and resets fully on explicit activity or staySignedIn.
 */
export const useIdleTimeout = ({ isActive, onTimeout }) => {
  const [showWarning, setShowWarning] = useState(false);
  const [remainingSeconds, setRemainingSeconds] = useState(IDLE_WARNING_SECONDS);

  const warnTimeoutRef = useRef(null);
  const logoutTimeoutRef = useRef(null);
  const countdownIntervalRef = useRef(null);
  const deadlineRef = useRef(null);
  const lastScheduleRef = useRef(0);
  const warningActiveRef = useRef(false);
  const onTimeoutRef = useRef(onTimeout);
  const resetTimersRef = useRef(() => {});
  onTimeoutRef.current = onTimeout;

  const clearAllTimers = useCallback(() => {
    if (warnTimeoutRef.current) clearTimeout(warnTimeoutRef.current);
    if (logoutTimeoutRef.current) clearTimeout(logoutTimeoutRef.current);
    if (countdownIntervalRef.current) clearInterval(countdownIntervalRef.current);
    warnTimeoutRef.current = null;
    logoutTimeoutRef.current = null;
    countdownIntervalRef.current = null;
  }, []);

  // Separated from resetTimers (rather than mutually recursive) via a ref so
  // neither callback needs to forward-reference the other's identity.
  const doLogout = useCallback(async () => {
    clearAllTimers();
    warningActiveRef.current = false;
    setShowWarning(false);
    try {
      await onTimeoutRef.current();
    } catch (err) {
      // signOut failed (e.g. network error) - re-arm a fresh countdown
      // instead of leaving the user stuck with no active timer.
      resetTimersRef.current();
    }
  }, [clearAllTimers]);

  const resetTimers = useCallback(() => {
    clearAllTimers();
    warningActiveRef.current = false;
    setShowWarning(false);
    const now = Date.now();
    deadlineRef.current = now + IDLE_TIMEOUT_MS;

    warnTimeoutRef.current = setTimeout(() => {
      warningActiveRef.current = true;
      setShowWarning(true);
      setRemainingSeconds(Math.max(0, Math.ceil((deadlineRef.current - Date.now()) / 1000)));
      countdownIntervalRef.current = setInterval(() => {
        setRemainingSeconds(Math.max(0, Math.ceil((deadlineRef.current - Date.now()) / 1000)));
      }, 1000);
    }, Math.max(IDLE_TIMEOUT_MS - IDLE_WARNING_MS, 0));

    logoutTimeoutRef.current = setTimeout(doLogout, IDLE_TIMEOUT_MS);
  }, [clearAllTimers, doLogout]);

  resetTimersRef.current = resetTimers;

  const handleActivity = useCallback(() => {
    if (warningActiveRef.current) return;
    const now = Date.now();
    if (now - lastScheduleRef.current < RESCHEDULE_THROTTLE_MS) return;
    lastScheduleRef.current = now;
    resetTimers();
  }, [resetTimers]);

  const reconcile = useCallback(() => {
    if (!deadlineRef.current) return;
    const now = Date.now();
    if (now >= deadlineRef.current) {
      doLogout();
    } else if (now >= deadlineRef.current - IDLE_WARNING_MS && !warningActiveRef.current) {
      warningActiveRef.current = true;
      if (warnTimeoutRef.current) clearTimeout(warnTimeoutRef.current);
      setShowWarning(true);
      setRemainingSeconds(Math.max(0, Math.ceil((deadlineRef.current - now) / 1000)));
    }
  }, [doLogout]);

  useEffect(() => {
    if (!isActive) {
      clearAllTimers();
      warningActiveRef.current = false;
      setShowWarning(false);
      deadlineRef.current = null;
      return undefined;
    }

    resetTimers();

    ACTIVITY_EVENTS.forEach((event) => {
      document.addEventListener(event, handleActivity, { passive: true });
    });
    document.addEventListener('scroll', handleActivity, { passive: true, capture: true });
    document.addEventListener('visibilitychange', reconcile);
    window.addEventListener('focus', reconcile);

    return () => {
      ACTIVITY_EVENTS.forEach((event) => {
        document.removeEventListener(event, handleActivity);
      });
      document.removeEventListener('scroll', handleActivity, { capture: true });
      document.removeEventListener('visibilitychange', reconcile);
      window.removeEventListener('focus', reconcile);
      clearAllTimers();
    };
  }, [isActive, handleActivity, reconcile, resetTimers, clearAllTimers]);

  const staySignedIn = useCallback(() => {
    resetTimers();
  }, [resetTimers]);

  const signOutNow = useCallback(() => {
    doLogout();
  }, [doLogout]);

  return { showWarning, remainingSeconds, staySignedIn, signOutNow };
};
