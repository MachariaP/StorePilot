import { Link } from 'react-router-dom'

// Where you are, and the categories beside or below it. `path` runs from the top category to this one.
const SubLinks = ({ path }) => {
  const current = path.at(-1)
  const parent = current?.children?.length ? current : path.at(-2)
  if (!parent) return null
  return (
    <ul className="sub-links list-unstyled mb-3" aria-label={`Inside ${parent.title}`}>
      {[{ ...parent, title: `All ${parent.title}` }, ...parent.children].map((item) => (
        <li key={item.slug}>
          <Link to={`/category/${encodeURIComponent(item.slug)}`} aria-current={item.slug === current.slug ? 'page' : undefined}>
            {item.title}
          </Link>
        </li>
      ))}
    </ul>
  )
}

export default SubLinks
