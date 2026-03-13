function Results({ results, onViewRole, onRestart }) {
  const { recommendations, career_paths, profile } = results

  const bestFit = recommendations.filter(r => r.category === 'best_fit')
  const adjacent = recommendations.filter(r => r.category === 'adjacent')
  const future = recommendations.filter(r => r.category === 'future_path')

  const strengths = profile.inferred_strengths || []

  return (
    <div className="results">
      <div className="results-header">
        <h2>Your Results</h2>
        <button className="btn-secondary" onClick={onRestart}>
          Start again
        </button>
      </div>

      {strengths.length > 0 && (
        <div className="strengths-section">
          <h3>Your strengths</h3>
          <div className="strength-chips">
            {strengths.map(s => (
              <span key={s} className="strength-chip">{s}</span>
            ))}
          </div>
        </div>
      )}

      {bestFit.length > 0 && (
        <ResultSection
          title="Best fit for you"
          subtitle="These roles closely match your skills and preferences"
          roles={bestFit}
          onViewRole={onViewRole}
        />
      )}

      {adjacent.length > 0 && (
        <ResultSection
          title="Adjacent options"
          subtitle="A step into something new, building on your transferable skills"
          roles={adjacent}
          onViewRole={onViewRole}
        />
      )}

      {future.length > 0 && (
        <ResultSection
          title="Future possibilities"
          subtitle="Longer-term goals that develop new expertise"
          roles={future}
          onViewRole={onViewRole}
        />
      )}

      {career_paths.length > 0 && (
        <div className="career-paths-section">
          <h3>Typical career paths</h3>
          <p className="section-subtitle">
            Common progression routes based on Tesco role patterns
          </p>
          {career_paths.map(path => (
            <div key={path.family} className="career-path-card">
              <h4>{path.path_name}</h4>
              <p>{path.description}</p>
              <div className="path-steps">
                {path.steps.map((step, i) => (
                  <span key={i} className="path-step">
                    {step}
                    {i < path.steps.length - 1 && (
                      <span className="path-arrow">&rarr;</span>
                    )}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function ResultSection({ title, subtitle, roles, onViewRole }) {
  return (
    <div className="result-section">
      <h3>{title}</h3>
      <p className="section-subtitle">{subtitle}</p>
      <div className="role-cards">
        {roles.map(role => (
          <div key={role.role_id} className="role-card">
            <div className="role-card-header">
              <h4>{role.normalized_title}</h4>
              <div className="role-meta">
                <span className="role-family">{role.role_family}</span>
                <span className="role-seniority">{role.seniority}</span>
                <span className={`confidence confidence-${role.confidence}`}>
                  {role.confidence} match
                </span>
              </div>
            </div>
            <p className="role-rationale">{role.rationale}</p>
            {role.matched_strengths.length > 0 && (
              <div className="matched-strengths">
                {role.matched_strengths.map(s => (
                  <span key={s} className="matched-chip">{s}</span>
                ))}
              </div>
            )}
            <button
              className="btn-link"
              onClick={() => onViewRole(role.role_id)}
            >
              View details
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}

export default Results
