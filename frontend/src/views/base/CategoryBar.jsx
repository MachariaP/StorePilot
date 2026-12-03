import { NavLink } from 'react-router-dom'
import useGet from '../../utils/useGet'

// Picked by words in the title; anything else gets a tag
const ICONS = [
  [/phone/i, 'fa-mobile-screen'], [/comput|office equip/i, 'fa-laptop'], [/electronic/i, 'fa-tv'],
  [/home equip/i, 'fa-screwdriver-wrench'], [/furniture/i, 'fa-couch'], [/kitchen/i, 'fa-utensils'],
  [/fashion/i, 'fa-shirt'], [/beauty|health/i, 'fa-spa'], [/sport/i, 'fa-futbol'], [/grocer/i, 'fa-basket-shopping'],
  [/book/i, 'fa-book'], [/home/i, 'fa-house'],
]
const categoryIcon = (title) => ICONS.find(([word]) => word.test(title))?.[1] ?? 'fa-tag'

const Item = ({ to, icon, children }) => (
  <li><NavLink to={to} end><i className={`fa-solid ${icon}`} aria-hidden="true" />{children}</NavLink></li>
)

const CategoryBar = () => {
  const categories = useGet('category/')

  return (
    <nav className="category-bar" aria-label="Categories">
      <ul className="container list-unstyled mb-0">
        <Item to="/products" icon="fa-border-all">All products</Item>
        {categories.data?.map((category) => (
          <Item key={category.id} to={`/category/${encodeURIComponent(category.slug)}`} icon={categoryIcon(category.title)}>
            {category.title}
          </Item>
        ))}
      </ul>
    </nav>
  )
}

export default CategoryBar
