import { SEV_ICON } from '../constants'

export default function BugCard({ bug }) {
  return (
    <div className="bug-card">
      <span className={`severity-badge ${bug.severity}`}>
        {SEV_ICON[bug.severity]} {bug.severity}
      </span>

      <div className="bug-body">
        <div className="bug-title">{bug.id}</div>
        <div className="bug-desc">{bug.description}</div>
        <div className="bug-fix">{bug.proposed_fix}</div>
        <div className="bug-meta">
          <span className="line-tag">línea {bug.line}</span>
          <span className="cat-tag">{bug.category}</span>
          <span className={`val-tag val-${bug.validation_status}`}>
            {bug.validation_status}
          </span>
        </div>
      </div>
    </div>
  )
}
