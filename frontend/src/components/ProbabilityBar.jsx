/**
 * Spam probability bar with 0.5 threshold marker.
 */
export function ProbabilityBar({ spamProbability, label }) {
  const percentage = spamProbability * 100;
  const thresholdPosition = 50; // 0.5 = 50%

  return (
    <div className="probability-bar" role="img" aria-label={`Spam probability: ${percentage.toFixed(1)}%`}>
      <div className="probability-bar-label">
        <span>Ham (0%)</span>
        <span>Spam (100%)</span>
      </div>
      <div className="probability-bar-track">
        <div
          className={`probability-bar-fill ${label.toLowerCase()}`}
          style={{ width: `${percentage}%` }}
          role="progressbar"
          aria-valuenow={percentage.toFixed(1)}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label="Spam probability"
        />
        <div
          className="probability-bar-threshold"
          style={{ left: `${thresholdPosition}%` }}
          aria-hidden="true"
          title="Decision threshold (0.5)"
        />
      </div>
      <div className="probability-bar-labels">
        <span>0%</span>
        <span>0.5</span>
        <span>100%</span>
      </div>
    </div>
  );
}