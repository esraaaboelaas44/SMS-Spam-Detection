/**
 * Utility functions for the frontend.
 */

/**
 * Render text with highlights as an array of React nodes.
 * Highlights from the API include: start, end, type, text
 * Types: phone, money, url, email, caps, exclamation
 */
export function renderHighlightedText(text, highlights = []) {
  if (!text) return [];

  // Sort highlights by start position
  const sortedHighlights = [...highlights].sort((a, b) => a.start - b.start);

  const parts = [];
  let lastEnd = 0;

  for (const h of sortedHighlights) {
    // Add text before highlight
    if (h.start > lastEnd) {
      parts.push({
        type: 'text',
        content: text.slice(lastEnd, h.start),
      });
    }

    // Add highlighted portion
    parts.push({
      type: 'highlight',
      content: h.text,
      highlightType: h.type,
    });

    lastEnd = h.end;
  }

  // Add remaining text
  if (lastEnd < text.length) {
    parts.push({
      type: 'text',
      content: text.slice(lastEnd),
    });
  }

  return parts;
}

/**
 * Render cleaned text with placeholder tokens highlighted.
 * Placeholder tokens: phonetoken, moneytoken, urltoken, numtoken, emailtoken
 */
export function renderCleanedText(text) {
  if (!text) return [];

  // Token patterns in cleaned text
  const tokenPatterns = [
    { pattern: /\bphonetoken\b/gi, type: 'phonetoken' },
    { pattern: /\bmoneytoken\b/gi, type: 'moneytoken' },
    { pattern: /\burltoken\b/gi, type: 'urltoken' },
    { pattern: /\bnumtoken\b/gi, type: 'numtoken' },
    { pattern: /\bemailtoken\b/gi, type: 'emailtoken' },
  ];

  // Find all token matches
  const matches = [];
  for (const { pattern, type } of tokenPatterns) {
    let match;
    while ((match = pattern.exec(text)) !== null) {
      matches.push({
        start: match.index,
        end: match.index + match[0].length,
        type,
        text: match[0],
      });
    }
  }

  // Sort by position
  matches.sort((a, b) => a.start - b.start);

  const parts = [];
  let lastEnd = 0;

  for (const m of matches) {
    if (m.start > lastEnd) {
      parts.push({
        type: 'text',
        content: text.slice(lastEnd, m.start),
      });
    }

    parts.push({
      type: 'token',
      content: m.text,
      tokenType: m.type,
    });

    lastEnd = m.end;
  }

  if (lastEnd < text.length) {
    parts.push({
      type: 'text',
      content: text.slice(lastEnd),
    });
  }

  return parts;
}

/**
 * Format probability as percentage string.
 */
export function formatProbability(p) {
  return `${(p * 100).toFixed(1)}%`;
}

/**
 * Format confidence as percentage string.
 */
export function formatConfidence(c) {
  return `${(c * 100).toFixed(1)}%`;
}

/**
 * Get plain-language explanation for the verdict.
 */
export function getExplanation(label, spamProbability) {
  const pct = Math.round(spamProbability * 100);

  if (label === 'SPAM') {
    if (spamProbability >= 0.95) {
      return `This message is almost certainly spam (${pct}% probability). It contains multiple strong spam indicators such as prize claims, urgent calls to action, or suspicious contact information.`;
    }
    if (spamProbability >= 0.75) {
      return `This message is likely spam (${pct}% probability). It shows several characteristics common in spam messages.`;
    }
    return `This message is classified as spam (${pct}% probability). It has some suspicious elements but may be a borderline case.`;
  }

  if (spamProbability <= 0.05) {
    return `This message is almost certainly legitimate (${(100 - pct)}% confidence). It reads like a normal personal or informational message.`;
  }
  if (spamProbability <= 0.25) {
    return `This message is likely legitimate (${(100 - pct)}% confidence). It doesn't show typical spam patterns.`;
  }
  return `This message is classified as ham (${(100 - pct)}% confidence). It has some unusual elements but doesn't match spam patterns.`;
}

/**
 * Debounce function.
 */
export function debounce(fn, delay) {
  let timeoutId;
  return (...args) => {
    clearTimeout(timeoutId);
    timeoutId = setTimeout(() => fn(...args), delay);
  };
}

/**
 * Generate a unique ID for React keys.
 */
export function generateId() {
  return Math.random().toString(36).slice(2, 11);
}