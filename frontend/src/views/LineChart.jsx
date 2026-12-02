// A line drawn with plain SVG; the same numbers are listed underneath so everyone can read them
const LineChart = ({ title, rows }) => {
  const most = Math.max(1, ...rows.map(([, value]) => value))
  const x = (index) => (rows.length === 1 ? 300 : 20 + (index * 560) / (rows.length - 1))
  const y = (value) => 150 - (value / most) * 130
  const points = rows.map(([, value], index) => `${x(index)},${y(value)}`).join(' ')
  return (
    <section className="side p-3 mb-4">
      <h2 className="h6">{title}</h2>
      {rows.length === 0 ? <p className="text-secondary mb-0">Nothing yet.</p> : (
        <>
          <svg viewBox="0 0 600 170" className="w-100" aria-hidden="true">
            <line x1="20" y1="150" x2="580" y2="150" stroke="#d8dbe8" />
            <polygon points={`${x(0)},150 ${points} ${x(rows.length - 1)},150`} fill="#3b4cb8" opacity=".12" />
            <polyline points={points} fill="none" stroke="#3b4cb8" strokeWidth="3" strokeLinejoin="round" />
            {rows.map(([label, value], index) => <circle key={label} cx={x(index)} cy={y(value)} r="5" fill="#3b4cb8" />)}
          </svg>
          <ul className="list-unstyled d-flex justify-content-between small mb-0">
            {rows.map(([label, value]) => <li key={label}><span className="text-secondary">{label}</span> <strong>{value}</strong></li>)}
          </ul>
        </>
      )}
    </section>
  )
}

export default LineChart
