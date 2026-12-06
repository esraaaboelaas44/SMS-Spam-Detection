import { renderHighlightedText } from '../utils';

/**
 * Renders original text with signal highlights inline.
 * Highlights don't rely on color alone - they use underline styles.
 */
export function HighlightedText({ text, highlights = [] }) {
  const parts = renderHighlightedText(text, highlights);

  if (parts.length === 0) {
    return <span className="highlighted-text">(empty)</span>;
  }

  return (
    <div className="highlighted-text" aria-label="Original message with detected signals highlighted">
      {parts.map((part, index) =>
        part.type === 'highlight' ? (
          <mark
            key={index}
            data-type={part.highlightType}
            title={`Detected: ${part.highlightType}`}
          >
            {part.content}
          </mark>
        ) : (
          <span key={index}>{part.content}</span>
        )
      )}
    </div>
  );
}

/**
 * Legend for highlight types.
 */
export function HighlightLegend() {
  const types = [
    { type: 'phone', label: 'Phone number' },
    { type: 'money', label: 'Money amount' },
    { type: 'url', label: 'URL' },
    { type: 'email', label: 'Email' },
    { type: 'caps', label: 'ALL CAPS word' },
    { type: 'exclamation', label: 'Exclamation mark' },
  ];

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-sm)', marginTop: 'var(--space-sm)', fontSize: 'var(--font-size-xs)' }}>
      {types.map(({ type, label }) => (
        <span
          key={type}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 'var(--space-2xs)',
            padding: 'var(--space-2xs) var(--space-xs)',
            backgroundColor: `var(--color-highlight-${type}-bg)`,
            color: `var(--color-highlight-${type})`,
            border: `1px solid var(--color-highlight-${type})`,
            borderRadius: 'var(--radius-sm)',
            fontWeight: 500,
            textDecoration: 'underline',
            textDecorationStyle: 'wavy',
            textUnderlineOffset: '2px',
          }}
        >
          {label}
        </span>
      ))}
    </div>
  );
}