import { Link } from 'react-router-dom'

// Categories as chips, each saying how much is in it
const CategoryChips = ({ categories, current }) => (
  <ul className="chips list-unstyled mb-0">
    {categories.map((category) => (
      <li key={category.id}>
        <Link to={`/category/${encodeURIComponent(category.slug)}`} aria-current={category.slug === current ? 'page' : undefined}>
          {category.title}
          <small>{category.product_count ?? 0}<span className="visually-hidden"> products</span></small>
        </Link>
      </li>
    ))}
  </ul>
)

export default CategoryChips
