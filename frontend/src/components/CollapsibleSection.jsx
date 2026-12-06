import { useState, useRef, useEffect } from 'react';

/**
 * Accessible collapsible section using <details>/<summary>.
 */
export function CollapsibleSection({ title, children, defaultOpen = false, infoIcon = null }) {
  const [isOpen, setIsOpen] = useState(defaultOpen);
  const contentRef = useRef(null);

  // Handle smooth height animation
  useEffect(() => {
    const content = contentRef.current;
    if (!content) return;

    if (isOpen) {
      content.style.maxHeight = content.scrollHeight + 'px';
    } else {
      content.style.maxHeight = '0px';
    }
  }, [isOpen]);

  return (
    <details className="collapsible" open={isOpen} onToggle={() => setIsOpen(!isOpen)}>
      <summary className="collapsible-summary">
        <span>{title}</span>
        {infoIcon && (
          <span style={{ marginLeft: 'var(--space-sm)', color: 'var(--color-text-subtle)', fontSize: 'var(--font-size-xs)' }}>
            {infoIcon}
          </span>
        )}
        <svg
          className="collapsible-icon"
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <polyline points="6 9 12 15 18 9" />
        </svg>
      </summary>
      <div className="collapsible-content" ref={contentRef} style={{ overflow: 'hidden', transition: 'max-height var(--duration-normal) var(--ease-standard)' }}>
        {children}
      </div>
    </details>
  );
}