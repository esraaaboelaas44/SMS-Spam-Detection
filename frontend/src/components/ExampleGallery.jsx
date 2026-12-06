import { useMemo } from 'react';

/**
 * Example gallery - accessible buttons grouped by category.
 */
export function ExampleGallery({ examples = [], onSelect, disabled = false }) {
  // Group examples by category
  const grouped = useMemo(() => {
    const groups = {};
    for (const ex of examples) {
      if (!groups[ex.category]) {
        groups[ex.category] = [];
      }
      groups[ex.category].push(ex);
    }
    return groups;
  }, [examples]);

  const categories = Object.keys(grouped).sort();

  if (categories.length === 0) return null;

  return (
    <section className="examples-section" aria-labelledby="examples-heading">
      <header className="examples-header">
        <h2 id="examples-heading">Try an example</h2>
      </header>
      <div className="examples-grid" role="list">
        {categories.map((category) => (
          <div key={category} role="group" aria-label={category}>
            {grouped[category].map((example) => (
              <button
                key={example.id}
                type="button"
                className="example-btn"
                role="listitem"
                onClick={() => !disabled && onSelect(example.text)}
                disabled={disabled}
              >
                <span className="example-category">{category}</span>
                <span className="example-text">{example.text}</span>
                <span className="example-hint">
                  Expected: {example.label_hint}
                </span>
              </button>
            ))}
          </div>
        ))}
      </div>
    </section>
  );
}