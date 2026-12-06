import { useState, useCallback } from 'react';

/**
 * Textarea with character counter and validation.
 * Max 2000 characters.
 */
export function TextareaWithCounter({
  value,
  onChange,
  onSubmit,
  disabled = false,
  error = null,
}) {
  const [charCount, setCharCount] = useState(value?.length || 0);
  const MAX_CHARS = 2000;

  const handleChange = useCallback((e) => {
    const newValue = e.target.value;
    if (newValue.length <= MAX_CHARS) {
      onChange(newValue);
    }
  }, [onChange]);

  const handleKeyDown = useCallback((e) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      if (!disabled && value.trim()) {
        onSubmit();
      }
    }
  }, [disabled, value, onSubmit]);

  const counterClass = charCount > MAX_CHARS
    ? 'error'
    : charCount > MAX_CHARS * 0.9
      ? 'warning'
      : '';

  return (
    <div className="textarea-section">
      <label className="textarea-label" htmlFor="message-input">
        Message to check
        <span
          className={`char-counter ${counterClass}`}
          aria-live="polite"
          aria-atomic="true"
        >
          {charCount} / {MAX_CHARS}
        </span>
      </label>
      <div className="textarea-wrapper">
        <textarea
          id="message-input"
          className="textarea"
          value={value}
          onChange={handleChange}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder="Paste or type an SMS message here..."
          maxLength={MAX_CHARS}
          rows={6}
          aria-describedby="char-counter"
          aria-invalid={charCount > MAX_CHARS}
        />
      </div>
      {error && (
        <p className="visually-hidden" role="alert">{error}</p>
      )}
    </div>
  );
}