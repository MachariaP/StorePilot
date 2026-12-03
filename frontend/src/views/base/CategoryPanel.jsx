import { Link } from 'react-router-dom'

const to = (category) => `/category/${encodeURIComponent(category.slug)}`

// The menu under a category: its headings, each with the links below it
const CategoryPanel = ({ category, onPick }) => (
  <div className="cat-panel d-none d-md-block" id="category-panel">
    <div className="cat-panel-body">
      <div className="container py-3">
        <div className="cat-columns">
          {category.children.map((heading) => (
            <div key={heading.slug}>
              <h2><Link to={to(heading)} onClick={onPick}>{heading.title}</Link></h2>
              <ul className="list-unstyled">
                {heading.children?.map((link) => <li key={link.slug}><Link to={to(link)} onClick={onPick}>{link.title}</Link></li>)}
              </ul>
            </div>
          ))}
        </div>
        <Link className="fw-semibold" to={to(category)} onClick={onPick}>See everything in {category.title}</Link>
      </div>
    </div>
  </div>
)

export default CategoryPanel
