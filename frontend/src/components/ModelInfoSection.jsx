import { CollapsibleSection } from './CollapsibleSection';

/**
 * About the model section from /api/model-info.
 */
export function ModelInfoSection({ modelInfo }) {
  if (!modelInfo) return null;

  const {
    model_name,
    best_params,
    preprocessing_recipe,
    preprocessing_config,
    decision_threshold,
    label_map,
    test_metrics_spam_class,
    cv_metrics_spam_class,
    n_messages_after_dedup,
    n_train,
    n_test,
    sklearn_version,
  } = modelInfo;

  return (
    <section aria-labelledby="model-info-heading" style={{ marginTop: 'var(--space-xl)' }}>
      <CollapsibleSection title="About the model" defaultOpen={false}>
        <div className="model-info-grid">
          <div className="model-info-item">
            <div className="model-info-label">Model</div>
            <div className="model-info-value">{model_name}</div>
          </div>
          <div className="model-info-item">
            <div className="model-info-label">Decision threshold</div>
            <div className="model-info-value">{decision_threshold}</div>
          </div>
          <div className="model-info-item">
            <div className="model-info-label">Preprocessing</div>
            <div className="model-info-value">{preprocessing_recipe}</div>
          </div>
          <div className="model-info-item">
            <div className="model-info-label">scikit-learn version</div>
            <div className="model-info-value">{sklearn_version}</div>
          </div>
          <div className="model-info-item">
            <div className="model-info-label">Training messages</div>
            <div className="model-info-value">{n_train.toLocaleString()}</div>
          </div>
          <div className="model-info-item">
            <div className="model-info-label">Test messages</div>
            <div className="model-info-value">{n_test.toLocaleString()}</div>
          </div>
          <div className="model-info-item" style={{ gridColumn: '1 / -1' }}>
            <div className="model-info-label">Test metrics (spam class)</div>
            <div className="model-info-value" style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-md)' }}>
              {Object.entries(test_metrics_spam_class).map(([key, value]) => (
                <span key={key} style={{ fontFamily: 'var(--font-mono)' }}>
                  {key}: {typeof value === 'number' ? value.toFixed(4) : value}
                </span>
              ))}
            </div>
          </div>
          <div className="model-info-item" style={{ gridColumn: '1 / -1' }}>
            <div className="model-info-label">CV metrics (spam class)</div>
            <div className="model-info-value" style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-md)' }}>
              {Object.entries(cv_metrics_spam_class).map(([key, value]) => (
                <span key={key} style={{ fontFamily: 'var(--font-mono)' }}>
                  {key}: {typeof value === 'number' ? value.toFixed(4) : value}
                </span>
              ))}
            </div>
          </div>
          <div className="model-info-item" style={{ gridColumn: '1 / -1' }}>
            <div className="model-info-label">Best parameters</div>
            <div className="model-info-value" style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-md)' }}>
              {Object.entries(best_params).map(([key, value]) => (
                <span key={key} style={{ fontFamily: 'var(--font-mono)' }}>
                  {key}: {value}
                </span>
              ))}
            </div>
          </div>
          <div className="model-info-item" style={{ gridColumn: '1 / -1' }}>
            <div className="model-info-label">Preprocessing config</div>
            <div className="model-info-value" style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-md)' }}>
              {Object.entries(preprocessing_config).map(([key, value]) => (
                <span key={key} style={{ fontFamily: 'var(--font-mono)' }}>
                  {key}: {String(value)}
                </span>
              ))}
            </div>
          </div>
          <div className="model-info-item" style={{ gridColumn: '1 / -1' }}>
            <div className="model-info-label">Label map</div>
            <div className="model-info-value" style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-md)' }}>
              {Object.entries(label_map).map(([key, value]) => (
                <span key={key} style={{ fontFamily: 'var(--font-mono)' }}>
                  {key} → {value}
                </span>
              ))}
            </div>
          </div>
        </div>
        <div className="model-info-note">
          Nothing you type is sent to any third party or stored. Classification runs entirely on the backend server.
        </div>
      </CollapsibleSection>
    </section>
  );
}