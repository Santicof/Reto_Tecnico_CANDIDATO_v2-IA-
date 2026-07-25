export default function PipelineBar({ step }) {
  const detecting = ['detecting', 'gate', 'done'].includes(step)
  const gating    = ['gate', 'done'].includes(step)
  const done      = step === 'done'

  const stepClass = (active, finished) => {
    if (finished) return 'pipe-step done'
    if (active)   return 'pipe-step active'
    return 'pipe-step'
  }

  return (
    <div className="pipeline">
      <div className={stepClass(detecting, done || (detecting && gating))}>
        <div className="step-title">
          {detecting && !gating ? <><span className="spinner" />  Bug Detector</> : '🔍 Bug Detector'}
        </div>
        <div className="step-sub">Detecta bugs · Genera fix · Valida con pytest</div>
      </div>

      <span className={`pipe-arrow ${detecting ? 'active' : ''}`}>→</span>

      <div className={stepClass(gating, done)}>
        <div className="step-title">
          {step === 'gate' ? <><span className="spinner" />  Gate Agent</> : '🚦 Gate Agent'}
        </div>
        <div className="step-sub">Evalúa criterios · Decide go / no-go</div>
      </div>
    </div>
  )
}
