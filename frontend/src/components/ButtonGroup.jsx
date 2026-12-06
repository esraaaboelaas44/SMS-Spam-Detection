/**
 * Action buttons: Check message and Clear.
 */
export function ButtonGroup({
  onCheck,
  onClear,
  disabled = false,
  loading = false,
}) {
  return (
    <div className="button-group" role="group" aria-label="Message actions">
      <button
        type="button"
        className="btn btn-primary"
        onClick={onCheck}
        disabled={disabled || loading}
        aria-busy={loading}
      >
        {loading ? (
          <>
            <span className="spinner" style={{ width: '16px', height: '16px', borderWidth: '2px' }} aria-hidden="true" />
            Checking...
          </>
        ) : (
          'Check message'
        )}
      </button>
      <button
        type="button"
        className="btn btn-secondary"
        onClick={onClear}
        disabled={disabled}
      >
        Clear
      </button>
    </div>
  );
}