import { GATE_ICON } from '../constants'

export default function GateBanner({ gate, elapsed }) {
  return (
    <div className={`gate-banner ${gate.decision}`}>
      <span className="gate-icon">{GATE_ICON[gate.decision]}</span>

      <div className="gate-text">
        <div className={`decision ${gate.decision}`}>{gate.decision}</div>
        <div className="reason">{gate.reason}</div>
        {gate.blockers?.length > 0 && (
          <div className="blockers">
            {gate.blockers.map(b => <span key={b} className="blocker-tag">{b}</span>)}
          </div>
        )}
      </div>

      <div className="gate-meta">
        <div className="time">{elapsed}s</div>
        <div>tiempo total</div>
      </div>
    </div>
  )
}
