/**
 * Loading state component.
 */
export function Loading({ message = 'Analyzing message...' }) {
  return (
    <div className="loading" role="status" aria-live="polite" aria-busy="true">
      <div className="spinner" aria-hidden="true" />
      <p>{message}</p>
    </div>
  );
}

/**
 * Error panel component.
 */
export function ErrorPanel({ message, onRetry, retryLabel = 'Try again' }) {
  return (
    <div className="error-panel" role="alert">
      <h3 className="error-title">Unable to check message</h3>
      <p className="error-message">{message}</p>
      <div className="error-actions">
        {onRetry && (
          <button type="button" className="btn btn-primary" onClick={onRetry}>
            {retryLabel}
          </button>
        )}
      </div>
    </div>
  );
}

/**
 * Empty state shown before a real prediction is available.
 */
export function EmptyState({ title = 'Your result will appear here', message = 'Enter a message above or choose one of the examples to get started.' }) {
  return (
    <div className="empty-state">
      <svg className="empty-state-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
      </svg>
      <h3 className="empty-state-title">{title}</h3>
      <p className="empty-state-text">{message}</p>
    </div>
  );
}