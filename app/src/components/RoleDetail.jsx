function RoleDetail({ role, onClose }) {
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose}>
          &times;
        </button>

        <h2>{role.normalized_title}</h2>

        <div className="role-detail-meta">
          <span className="role-family">{role.role_family}</span>
          <span className="role-seniority">{role.seniority}</span>
          {role.career_change_friendly && (
            <span className="career-friendly">Career-change friendly</span>
          )}
          <span className="source-count">
            {role.source_count} open posting{role.source_count !== 1 ? 's' : ''}
          </span>
        </div>

        {role.description && (
          <div className="detail-section">
            <h3>About this role</h3>
            <p>{role.description}</p>
          </div>
        )}

        {role.responsibilities?.length > 0 && (
          <div className="detail-section">
            <h3>Key responsibilities</h3>
            <ul>
              {role.responsibilities.map((r, i) => (
                <li key={i}>{r}</li>
              ))}
            </ul>
          </div>
        )}

        {role.requirements?.length > 0 && (
          <div className="detail-section">
            <h3>Requirements</h3>
            <ul>
              {role.requirements.map((r, i) => (
                <li key={i}>{r}</li>
              ))}
            </ul>
          </div>
        )}

        {role.skills?.length > 0 && (
          <div className="detail-section">
            <h3>Skills</h3>
            <div className="skill-chips">
              {role.skills.map(s => (
                <span key={s} className="skill-chip">{s}</span>
              ))}
            </div>
          </div>
        )}

        {role.transferable_skills?.length > 0 && (
          <div className="detail-section">
            <h3>Transferable skills</h3>
            <div className="skill-chips">
              {role.transferable_skills.map(s => (
                <span key={s} className="skill-chip transferable">{s}</span>
              ))}
            </div>
          </div>
        )}

        <div className="detail-section">
          <h3>Work style</h3>
          <div className="dimensions">
            <Dimension label="People-facing" value={role.people_facing} />
            <Dimension label="Operational" value={role.operational} />
            <Dimension label="Analytical" value={role.analytical} />
            <Dimension label="Leadership" value={role.leadership} />
          </div>
        </div>

        {role.adjacent_roles?.length > 0 && (
          <div className="detail-section">
            <h3>Similar roles</h3>
            <div className="adjacent-list">
              {role.adjacent_roles.map(adj => (
                <span key={adj.role_id} className="adjacent-chip">
                  {adj.normalized_title}
                </span>
              ))}
            </div>
          </div>
        )}

        {role.career_ladder && (
          <div className="detail-section">
            <h3>Career path</h3>
            <p>{role.career_ladder}</p>
          </div>
        )}
      </div>
    </div>
  )
}

function Dimension({ label, value }) {
  const pct = Math.round(value * 100)
  return (
    <div className="dimension">
      <span className="dimension-label">{label}</span>
      <div className="dimension-bar">
        <div className="dimension-fill" style={{ width: `${pct}%` }} />
      </div>
      <span className="dimension-value">{pct}%</span>
    </div>
  )
}

export default RoleDetail
