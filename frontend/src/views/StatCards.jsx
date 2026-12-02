const StatCards = ({ stats }) => (
  <dl className="row g-3 mb-4">
    {stats.map(([label, value], index) => (
      <div className="col-sm" key={label}>
        <div className={`stat stat-${index % 3} h-100`}>
          <dt className="small fw-normal text-uppercase">{label}</dt>
          <dd className="h2 text-white mb-0">{value}</dd>
        </div>
      </div>
    ))}
  </dl>
)

export default StatCards
