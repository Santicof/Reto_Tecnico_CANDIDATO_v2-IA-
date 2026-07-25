export default function ValidationDetail({ detail }) {
  if (!detail?.before || detail.before.passed === undefined) return null
  const { before, after, reason, tests_improved } = detail

  return (
    <div className="val-detail">
      <h3>Validación del fix — pytest antes / después</h3>
      <div className="test-row">
        <span className="test-num pass">{before.passed}✓</span>
        <span className="fail">{before.failed}✗</span>
        <span className="arrow-anim">→</span>
        <span className="test-num pass">{after.passed}✓</span>
        <span className="fail">{after.failed}✗</span>
        {tests_improved > 0 && (
          <span className="improved">+{tests_improved} tests corregidos</span>
        )}
      </div>
      <p className="val-reason">{reason}</p>
    </div>
  )
}
