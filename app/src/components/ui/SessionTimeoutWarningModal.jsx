import React, { useRef } from 'react';
import { AlertTriangle } from 'lucide-react';
import { useModalA11y } from '../../hooks/useModalA11y';

const SessionTimeoutWarningModal = ({ isOpen, remainingSeconds, onStaySignedIn, onSignOutNow }) => {
  const modalRef = useRef(null);
  useModalA11y(isOpen, onStaySignedIn, modalRef);

  if (!isOpen) return null;

  const handleBackdropClick = (e) => {
    if (e.target === e.currentTarget) {
      onStaySignedIn();
    }
  };

  return (
    <>
      <div
        className="fixed inset-0 modal-overlay z-40"
        onClick={handleBackdropClick}
      />

      <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
        <div
          ref={modalRef}
          className="modal-content max-w-md w-full"
          role="dialog"
          aria-modal="true"
          aria-labelledby="session-timeout-title"
          tabIndex={-1}
        >
          <div className="flex items-center gap-3 px-6 py-5 border-b border-border">
            <div className="w-10 h-10 rounded-lg bg-loss-bg flex items-center justify-center">
              <AlertTriangle className="w-5 h-5 text-loss" />
            </div>
            <h3 id="session-timeout-title" className="font-display text-xl text-text-primary">
              Session Expiring
            </h3>
          </div>

          <div className="p-6">
            <p className="font-mono text-sm text-text-secondary mb-6 leading-relaxed">
              You've been inactive for a while. For your security, you'll be signed out in{' '}
              <span className="text-text-primary font-medium">{remainingSeconds}s</span> unless you choose to stay signed in.
            </p>

            <div className="flex gap-3 justify-end">
              <button
                onClick={onSignOutNow}
                className="btn-secondary"
              >
                Sign Out Now
              </button>
              <button
                onClick={onStaySignedIn}
                className="btn-primary"
              >
                Stay Signed In
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default SessionTimeoutWarningModal;
