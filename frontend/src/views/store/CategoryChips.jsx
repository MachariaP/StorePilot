import { Link } from 'react-router-dom'

// Categories with their pictures, as in the home page's side list, each saying how much is in it
const CategoryChips = ({ categories, current }) => (
  <ul className="category-grid side-categories list-unstyled mb-0">
    {categories.map((category) => (
      <li key={category.id}>
        <Link to={`/category/${encodeURIComponent(category.slug)}`} aria-current={category.slug === current ? 'page' : undefined}>
          <img src={category.image} alt="" width="36" height="36" loading="lazy" className="rounded flex-shrink-0" />
          <span>{category.title}</span>
          <small>{category.product_count ?? 0}<span className="visually-hidden"> products</span></small>
        </Link>
      </li>
    ))}
  </ul>
)

export default CategoryChips
