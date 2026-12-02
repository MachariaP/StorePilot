const StatCards = ({ stats }) => (
  <dl className="row g-3 mb-3">
    {stats.map(([label, value]) => (
      <div className="col-sm-4" key={label}>
        <div className="border rounded p-3 text-center">
          <dt className="small text-secondary fw-normal">{label}</dt>
          <dd className="h4 mb-0">{value}</dd>
        </div>
      </div>
    ))}
  </dl>
)

export default StatCards
