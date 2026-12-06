import { renderCleanedText } from '../utils';

/**
 * Renders cleaned text with placeholder tokens highlighted.
 * Tokens: phonetoken, moneytoken, urltoken, numtoken, emailtoken
 */
export function CleanedText({ text }) {
  const parts = renderCleanedText(text);

  if (parts.length === 0) {
    return <div className="cleaned-text">(empty after cleaning)</div>;
  }

  return (
    <div className="cleaned-text" aria-label="Cleaned message with placeholder tokens highlighted">
      {parts.map((part, index) =>
        part.type === 'token' ? (
          <span
            key={index}
            className={`token token-${part.tokenType}`}
            title={`Placeholder: ${part.tokenType}`}
          >
            {part.content}
          </span>
        ) : (
          <span key={index}>{part.content}</span>
        )
      )}
    </div>
  );
}

/**
 * Legend for token types.
 */
export function TokenLegend() {
  const tokens = [
    { type: 'phonetoken', label: 'Phone number' },
    { type: 'moneytoken', label: 'Money amount' },
    { type: 'urltoken', label: 'URL' },
    { type: 'numtoken', label: 'Number' },
    { type: 'emailtoken', label: 'Email' },
  ];

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-sm)', marginTop: 'var(--space-sm)', fontSize: 'var(--font-size-xs)' }}>
      {tokens.map(({ type, label }) => (
        <span
          key={type}
          className={`token token-${type}`}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 'var(--space-2xs)',
            padding: 'var(--space-2xs) var(--space-xs)',
            borderRadius: 'var(--radius-sm)',
            fontWeight: 500,
            border: `1px solid var(--color-token-${type})`,
          }}
        >
          {label}
        </span>
      ))}
    </div>
  );
}