import { FILES } from '../constants'

export default function FileSelector({ selected, onSelect, disabled }) {
  return (
    <div>
      <p className="section-label">Seleccionar archivo del codebase</p>
      <div className="file-grid">
        {FILES.map(f => (
          <button
            key={f.path}
            className={`file-btn ${selected === f.path ? 'active' : ''}`}
            onClick={() => onSelect(f.path)}
            disabled={disabled}
          >
            <span className="fname">📄 {f.label}</span>
            <span className="fdesc">{f.desc}</span>
          </button>
        ))}
      </div>
    </div>
  )
}
