// Horizontal bars drawn with plain HTML, so the numbers are readable by everyone
const BarChart = ({ title, rows }) => {
  const most = Math.max(1, ...rows.map(([, value]) => value))
  return (
    <section className="mb-4">
      <h2 className="h5">{title}</h2>
      {rows.length === 0 && <p className="text-secondary">Nothing yet.</p>}
      <ul className="list-unstyled">
        {rows.map(([label, value]) => (
          <li className="d-flex align-items-center gap-2 mb-1" key={label}>
            <span className="small text-secondary" style={{ width: '5rem' }}>{label}</span>
            <span className="flex-grow-1" aria-hidden="true">
              <span className="d-block bg-primary rounded" style={{ width: `${(value / most) * 100}%`, height: '1rem' }} />
            </span>
            <strong className="small text-end" style={{ minWidth: '3rem' }}>{value}</strong>
          </li>
        ))}
      </ul>
    </section>
  )
}

export default BarChart
