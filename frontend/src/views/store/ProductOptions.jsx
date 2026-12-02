const Choices = ({ legend, name, items, value, onChange }) => (
  <fieldset className="mb-3">
    <legend className="h6">{legend}</legend>
    <div className="d-flex flex-wrap gap-2">
      {items.map((item) => (
        <div key={item.id}>
          <input type="radio" className="btn-check" name={name} id={`${name}-${item.id}`} value={item.name}
            checked={value === item.name} onChange={() => onChange(item.name)} />
          <label className="btn btn-outline-secondary" htmlFor={`${name}-${item.id}`}>
            {item.color_code && (
              <span className="d-inline-block rounded-circle border align-middle me-1" aria-hidden="true"
                style={{ width: 18, height: 18, backgroundColor: item.color_code }} />
            )}
            {item.name}
          </label>
        </div>
      ))}
    </div>
  </fieldset>
)

// What the shopper picks; `choice` is { size, color, qty }
const ProductOptions = ({ product, choice, onChange }) => {
  // Radio groups need names that are unique when many products share a page
  const group = (name) => `${name}-${product.id}`
  const set = (name) => (value) => onChange({ ...choice, [name]: value })
  return (
    <>
      {product.size.length > 0 && (
        <Choices legend="Size" name={group('size')} items={product.size} value={choice.size} onChange={set('size')} />
      )}
      {product.color.length > 0 && (
        <Choices legend="Colour" name={group('color')} items={product.color} value={choice.color} onChange={set('color')} />
      )}
      <label className="form-label d-block mb-3" style={{ maxWidth: '8rem' }}>
        Quantity
        <input type="number" name="qty" className="form-control" min="1" max={product.stock_qty} value={choice.qty}
          disabled={!product.in_stock} onChange={(e) => set('qty')(e.target.value)} />
      </label>
    </>
  )
}

export default ProductOptions
