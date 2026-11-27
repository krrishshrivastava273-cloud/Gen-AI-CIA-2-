import React from 'react';
import CodeComparison from './CodeComparison';

/**
 * ResultView Component
 * Renders all analysis sections:
 * - Code Summary
 * - Big-O Complexity Badges (Time & Space) with Reasoning
 * - Inefficient Logic Identification
 * - Optimization Explanation
 * - Side-by-side Code Comparison
 * - AI Disclaimer
 */
function ResultView({ result, originalCode }) {
  if (!result) return null;

  const {
    summary,
    time_complexity,
    space_complexity,
    inefficiencies,
    optimized_code,
    optimized_time_complexity,
    optimized_space_complexity,
    optimization_explanation,
    already_optimal,
    assumptions,
    confidence,
    disclaimer
  } = result;

  return (
    <div className="results-container">
      {/* 1. Summary Card */}
      <div className="card result-card">
        <div className="card-header-row">
          <h3 className="card-title">Code Summary & Explanation</h3>
          {confidence && (
            <span className={`confidence-badge confidence-${confidence}`}>
              Confidence: {confidence.toUpperCase()}
            </span>
          )}
        </div>
        <p className="summary-text">{summary}</p>

        {already_optimal && (
          <div className="optimal-notice">
            <span className="notice-icon">✨</span>
            <div>
              <strong>Already Optimal:</strong> This code is already using an efficient
              algorithmic approach. No unnecessary changes were made.
            </div>
          </div>
        )}
      </div>

      {/* 2. Big-O Complexity Estimation Card */}
      <div className="card result-card">
        <h3 className="card-title">Estimated Algorithmic Complexity</h3>
        <p className="card-subtitle">
          Evaluated theoretical Big-O bounds based on control flow and memory allocations.
        </p>

        <div className="complexity-grid">
          {/* Time Complexity */}
          <div className="complexity-box">
            <div className="complexity-header">
              <span className="complexity-label">Time Complexity</span>
              <span className="complexity-tag badge-time">
                {time_complexity?.notation || 'N/A'}
              </span>
            </div>
            <p className="complexity-reasoning">
              {time_complexity?.reasoning || 'No details provided.'}
            </p>
            {optimized_time_complexity && (
              <div className="complexity-comparison-inline">
                <span>Optimised Time: </span>
                <strong className="badge-time-better">
                  {optimized_time_complexity.notation}
                </strong>
                <p className="sub-reasoning">{optimized_time_complexity.reasoning}</p>
              </div>
            )}
          </div>

          {/* Space Complexity */}
          <div className="complexity-box">
            <div className="complexity-header">
              <span className="complexity-label">Space Complexity</span>
              <span className="complexity-tag badge-space">
                {space_complexity?.notation || 'N/A'}
              </span>
            </div>
            <p className="complexity-reasoning">
              {space_complexity?.reasoning || 'No details provided.'}
            </p>
            {optimized_space_complexity && (
              <div className="complexity-comparison-inline">
                <span>Optimised Space: </span>
                <strong className="badge-space-better">
                  {optimized_space_complexity.notation}
                </strong>
                <p className="sub-reasoning">{optimized_space_complexity.reasoning}</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* 3. Inefficiencies & Optimisation Explanation */}
      <div className="card-two-col">
        {/* Inefficient Logic */}
        <div className="card sub-card">
          <h4 className="sub-card-title text-warning">
            ⚠️ Identified Inefficiencies
          </h4>
          {inefficiencies && inefficiencies.length > 0 ? (
            <ul className="explanation-list">
              {inefficiencies.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          ) : (
            <p className="text-muted">No major algorithmic bottlenecks found.</p>
          )}
        </div>

        {/* Optimisation Explanation */}
        <div className="card sub-card">
          <h4 className="sub-card-title text-success">
            💡 Optimisation Improvements
          </h4>
          {optimization_explanation && optimization_explanation.length > 0 ? (
            <ul className="explanation-list">
              {optimization_explanation.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          ) : (
            <p className="text-muted">
              {already_optimal
                ? 'The implementation is optimal for general input cases.'
                : 'No specific optimisation steps reported.'}
            </p>
          )}
        </div>
      </div>

      {/* 4. Assumptions & Notes if any */}
      {assumptions && assumptions.length > 0 && (
        <div className="card sub-card assumptions-card">
          <h4 className="sub-card-title">📌 Assumptions & Context</h4>
          <ul className="explanation-list">
            {assumptions.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      {/* 5. Side-by-Side Code Comparison */}
      {optimized_code && (
        <CodeComparison
          originalCode={originalCode}
          optimizedCode={optimized_code}
          originalComplexity={time_complexity?.notation}
          optimizedComplexity={optimized_time_complexity?.notation}
        />
      )}

      {/* 6. AI Disclaimer */}
      <div className="disclaimer-banner">
        <span className="disclaimer-icon">ℹ️</span>
        <p className="disclaimer-text">
          {disclaimer ||
            'AI-generated complexity analysis may be an estimate and should be verified, especially for non-trivial or highly recursive code.'}
        </p>
      </div>
    </div>
  );
}

export default ResultView;
