import { useState } from 'react'
import FileSelector from './components/FileSelector'
import PipelineBar from './components/PipelineBar'
import GateBanner from './components/GateBanner'
import BugCard from './components/BugCard'
import ValidationDetail from './components/ValidationDetail'

export default function App() {
  const [selected, setSelected]  = useState(null)
  const [customPath, setCustom]  = useState('')
  const [pipeStep, setPipeStep]  = useState(null)
  const [result, setResult]      = useState(null)
  const [error, setError]        = useState(null)
  const [loading, setLoading]    = useState(false)

  const analyze = async (filePath) => {
    if (!filePath) return
    setLoading(true)
    setResult(null)
    setError(null)
    setPipeStep('detecting')

    const timer = setTimeout(() => setPipeStep('gate'), 6000)

    try {
      const res = await fetch('/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ file_path: filePath }),
      })
      clearTimeout(timer)

      if (!res.ok) {
        const err = await res.json()
        setError(err.detail || 'Error desconocido')
        setPipeStep(null)
        return
      }

      const data = await res.json()
      setPipeStep('done')
      setResult(data)
    } catch {
      clearTimeout(timer)
      setError('No se pudo conectar al servidor. ¿Está corriendo uvicorn?')
      setPipeStep(null)
    } finally {
      setLoading(false)
    }
  }

  const handleFileSelect = (path) => {
    setSelected(path)
    analyze(path)
  }

  const handleCustom = () => {
    setSelected(null)
    analyze(customPath)
  }

  return (
    <>
      <header>
        <span className="header-icon">🤖</span>
        <h1>E-commerce AI Agent System</h1>
        <span className="header-badge">Bug Detection + Gate Decision</span>
      </header>

      <main>
        <FileSelector
          selected={selected}
          onSelect={handleFileSelect}
          disabled={loading}
        />

        <div className="custom-row">
          <input
            value={customPath}
            onChange={e => setCustom(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleCustom()}
            placeholder="o escribí un path personalizado: mini_ecommerce/products.py"
            disabled={loading}
          />
          <button
            className="btn-analyze"
            disabled={loading || !customPath}
            onClick={handleCustom}
          >
            {loading
              ? <><span className="spinner" /> Analizando…</>
              : 'Analizar →'}
          </button>
        </div>

        {pipeStep && <PipelineBar step={pipeStep} />}

        {error && <div className="error-box">⚠️ {error}</div>}

        {result && (
          <>
            <GateBanner gate={result.gate} elapsed={result.elapsed_seconds} />
            <ValidationDetail detail={result.bug_detector?.validation_detail} />

            <div className="bugs-header">
              {result.bug_detector.bug_count} bugs encontrados
              {result.bug_detector.critical_count > 0 && (
                <span className="critical-count">
                  ({result.bug_detector.critical_count} críticos)
                </span>
              )}
            </div>

            {result.bug_detector.bugs.map(bug => (
              <BugCard key={bug.id} bug={bug} />
            ))}
          </>
        )}

        {!pipeStep && !result && !error && (
          <div className="empty-state">
            <div className="icon">🔍</div>
            <p>Seleccioná un archivo para analizarlo con el pipeline de agentes</p>
          </div>
        )}
      </main>
    </>
  )
}
