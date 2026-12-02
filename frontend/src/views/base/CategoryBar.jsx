import { Link } from 'react-router-dom'
import useGet from '../../utils/useGet'

const CategoryBar = () => {
  const categories = useGet('category/')

  return (
    <nav className="category-bar" aria-label="Categories">
      <ul className="container list-unstyled mb-0">
        <li><Link to="/products">All products</Link></li>
        {categories.data?.map((category) => (
          <li key={category.id}><Link to={`/category/${encodeURIComponent(category.slug)}`}>{category.title}</Link></li>
        ))}
      </ul>
    </nav>
  )
}

export default CategoryBar
