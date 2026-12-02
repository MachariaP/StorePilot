// A list of small forms the vendor can grow and shrink: specifications, colours, sizes
const Rows = ({ legend, fields, rows, onChange }) => {
  const blank = Object.fromEntries(fields.map(([name, , , start = '']) => [name, start]))
  const edit = (index, name, value) => onChange(rows.map((row, i) => (i === index ? { ...row, [name]: value } : row)))

  return (
    <fieldset className="border rounded p-3 mb-3">
      <legend className="h6 float-none w-auto px-2">{legend}</legend>
      {rows.map((row, index) => (
        <div className="row g-2 align-items-end mb-2" key={index}>
          {fields.map(([name, label, type]) => (
            <label className="col" key={name}>{label}
              <input className={`form-control mt-1${type === 'color' ? ' form-control-color' : ''}`} type={type} required
                {...(type === 'number' && { min: 0, step: '0.01' })} value={row[name]}
                onChange={(event) => edit(index, name, event.target.value)} />
            </label>
          ))}
          <div className="col-auto">
            <button type="button" className="btn btn-outline-danger" aria-label={`Remove ${legend} ${index + 1}`}
              onClick={() => onChange(rows.filter((_, i) => i !== index))}>
              <i className="fa-solid fa-trash" aria-hidden="true" />
            </button>
          </div>
        </div>
      ))}
      <button type="button" className="btn btn-sm btn-outline-primary" onClick={() => onChange([...rows, blank])}>Add</button>
    </fieldset>
  )
}

export default Rows
