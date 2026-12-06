import { formatConfidence, getExplanation } from '../utils';
import { ProbabilityBar } from './ProbabilityBar';
import { CollapsibleSection } from './CollapsibleSection';
import { HighlightedText, HighlightLegend } from './HighlightedText';
import { CleanedText, TokenLegend } from './CleanedText';

/**
 * SVG icons for verdict.
 */
function SpamIcon({ className }) {
  return (
    <svg
      className={className}
      width="28"
      height="28"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <circle cx="12" cy="12" r="10" />
      <line x1="15" y1="9" x2="9" y2="15" />
      <line x1="9" y1="9" x2="15" y2="15" />
    </svg>
  );
}

function HamIcon({ className }) {
  return (
    <svg
      className={className}
      width="28"
      height="28"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
      <polyline points="22 4 12 14.01 9 11.01" />
    </svg>
  );
}

/**
 * Main result panel showing verdict, probability, explanation, and collapsible details.
 */
export function ResultPanel({
  result,
  onAnnounce,
}) {
  const { label, spam_probability, confidence, clean_text, empty_after_cleaning, lookalikes, signals, highlights, token_counts } = result;

  const isSpam = label === 'SPAM';
  const verdictIcon = isSpam ? <SpamIcon className="verdict-icon" /> : <HamIcon className="verdict-icon" />;
  const explanation = getExplanation(label, spam_probability);

  // Announce result to screen readers
  if (onAnnounce) {
    onAnnounce(`${label}. ${explanation}`);
  }

  return (
    <section className="result-panel" aria-live="polite" aria-atomic="true">
      <header className="result-header">
        <div className="verdict">
          {verdictIcon}
          <span className={`verdict-label ${isSpam ? 'spam' : 'ham'}`}>
            {label}
          </span>
        </div>
        <div className="confidence">
          <span className="confidence-label">Confidence</span>
          <span className="confidence-value">{formatConfidence(confidence)}</span>
        </div>
      </header>

      <ProbabilityBar spamProbability={spam_probability} label={label} />

      <div className="explanation">
        {explanation}
      </div>

      {/* Signature feature: Original message with highlights (always visible) */}
      <div style={{ marginTop: 'var(--space-lg)', paddingTop: 'var(--space-lg)', borderTop: '1px solid var(--color-border)' }}>
        <h3 style={{ margin: '0 0 var(--space-md)', fontSize: 'var(--font-size-lg)', fontWeight: 600 }}>
          Original message with highlights
        </h3>
        <HighlightedText text={result.original_text || ''} highlights={highlights} />
        <HighlightLegend />
      </div>

      {/* Collapsible: Detected signals */}
      <CollapsibleSection title="Detected signals">
        <div className="signals-list">
          <div className="signal-item">
            <span className="signal-name">Phone numbers</span>
            <span className={`signal-value ${signals.phone_numbers > 0 ? 'positive' : ''}`}>{signals.phone_numbers}</span>
          </div>
          <div className="signal-item">
            <span className="signal-name">Money amounts</span>
            <span className={`signal-value ${signals.money_amounts > 0 ? 'positive' : ''}`}>{signals.money_amounts}</span>
          </div>
          <div className="signal-item">
            <span className="signal-name">URLs</span>
            <span className={`signal-value ${signals.urls > 0 ? 'positive' : ''}`}>{signals.urls}</span>
          </div>
          <div className="signal-item">
            <span className="signal-name">Emails</span>
            <span className={`signal-value ${signals.emails > 0 ? 'positive' : ''}`}>{signals.emails}</span>
          </div>
          <div className="signal-item">
            <span className="signal-name">ALL CAPS words</span>
            <span className="signal-value">{signals.all_caps_words.length}</span>
          </div>
          <div className="signal-item">
            <span className="signal-name">Exclamation marks</span>
            <span className="signal-value">{signals.exclamation_marks}</span>
          </div>
          <div className="signal-item">
            <span className="signal-name">Digit count</span>
            <span className="signal-value">{signals.digit_count}</span>
          </div>
        </div>
        {signals.all_caps_words.length > 0 && (
          <p style={{ marginTop: 'var(--space-sm)', fontSize: 'var(--font-size-xs)', color: 'var(--color-text-muted)' }}>
            Caps: {signals.all_caps_words.join(', ')}
          </p>
        )}
        <HighlightLegend />
      </CollapsibleSection>

      {/* Collapsible: Cleaned text with tokens */}
      <CollapsibleSection title="Cleaned text with placeholder tokens">
        <CleanedText text={clean_text} />
        <TokenLegend />
        {empty_after_cleaning && (
          <p style={{ marginTop: 'var(--space-sm)', fontSize: 'var(--font-size-sm)', color: 'var(--color-spam)' }}>
            Warning: Message becomes empty after cleaning.
          </p>
        )}
      </CollapsibleSection>

      {/* Collapsible: Token counts */}
      <CollapsibleSection title="Tokens before and after cleaning">
        <div className="token-counts">
          <div className="token-count">
            <span className="token-count-label">Before cleaning</span>
            <span className="token-count-value">{token_counts.before_cleaning}</span>
          </div>
          <div className="token-count">
            <span className="token-count-label">After cleaning</span>
            <span className="token-count-value">{token_counts.after_cleaning}</span>
          </div>
        </div>
      </CollapsibleSection>

      {/* Collapsible: Edit-distance look-alikes */}
      <CollapsibleSection
        title="Edit-distance look-alikes"
        infoIcon="(informational only)"
      >
        {lookalikes && lookalikes.length > 0 ? (
          <div className="lookalikes-list">
            {lookalikes.map(([text, distance], index) => (
              <div key={index} className="lookalike-item">
                <span className="lookalike-distance">distance: {distance}</span>
                <span className="lookalike-text">{text}</span>
              </div>
            ))}
          </div>
        ) : (
          <p style={{ color: 'var(--color-text-muted)' }}>No close look-alikes found.</p>
        )}
        <p style={{ marginTop: 'var(--space-sm)', fontSize: 'var(--font-size-xs)', color: 'var(--color-text-subtle)' }}>
          This shows training messages most similar to your input by edit distance.
          It is informational only and does not affect the classification.
        </p>
      </CollapsibleSection>
    </section>
  );
}