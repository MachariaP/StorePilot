import { useCallback, useEffect, useRef, useState } from 'react'
import { NavLink } from 'react-router-dom'
import useGet from '../../utils/useGet'
import CategoryPanel from './CategoryPanel'

// Picked by words in the title; anything else gets a tag
const ICONS = [
  [/phone/i, 'fa-mobile-screen'], [/comput|office equip/i, 'fa-laptop'], [/electronic/i, 'fa-tv'],
  [/home equip/i, 'fa-screwdriver-wrench'], [/furniture/i, 'fa-couch'], [/kitchen/i, 'fa-utensils'],
  [/fashion/i, 'fa-shirt'], [/beauty|health/i, 'fa-spa'], [/sport/i, 'fa-futbol'], [/grocer/i, 'fa-basket-shopping'],
  [/book/i, 'fa-book'], [/home/i, 'fa-house'],
]
const categoryIcon = (title) => ICONS.find(([word]) => word.test(title))?.[1] ?? 'fa-tag'

const Item = ({ to, icon, children, ...events }) => (
  <li><NavLink to={to} end {...events}><i className={`fa-solid ${icon}`} aria-hidden="true" />{children}</NavLink></li>
)

// One row that scrolls, with arrows; pointing at a category opens its menu underneath
const CategoryBar = () => {
  const categories = useGet('category/')
  const row = useRef(null)
  const timer = useRef(null)
  const [open, setOpen] = useState(null)
  const [more, setMore] = useState({ left: false, right: false })

  const measure = useCallback(() => {
    const list = row.current
    if (!list) return
    setMore({ left: list.scrollLeft > 4, right: list.scrollLeft + list.clientWidth < list.scrollWidth - 4 })
  }, [])
  useEffect(() => {
    measure()
    window.addEventListener('resize', measure)
    return () => window.removeEventListener('resize', measure)
  }, [measure, categories.data])
  useEffect(() => () => clearTimeout(timer.current), [])

  // A short wait, so passing the pointer over the row does not flash menus open
  const show = (category, wait = 120) => {
    clearTimeout(timer.current)
    timer.current = setTimeout(() => setOpen(category?.children?.length ? category : null), wait)
  }
  const close = () => {
    clearTimeout(timer.current)
    setOpen(null)
  }
  const scroll = (way) => {
    close()
    row.current.scrollBy({ left: way * row.current.clientWidth * 0.8, behavior: 'smooth' })
  }

  return (
    <nav className="category-bar" aria-label="Categories" onMouseLeave={() => show(null, 200)}
      onBlur={(event) => { if (!event.currentTarget.contains(event.relatedTarget)) close() }}
      onKeyDown={(event) => { if (event.key === 'Escape') close() }}>
      <div className="container position-relative">
        <ul className="list-unstyled mb-0" ref={row} onScroll={measure}>
          <Item to="/products" icon="fa-border-all" onMouseEnter={() => show(null)} onFocus={close} onClick={close}>All products</Item>
          {categories.data?.map((category) => (
            <Item key={category.id} to={`/category/${encodeURIComponent(category.slug)}`} icon={categoryIcon(category.title)}
              onMouseEnter={() => show(category)} onFocus={() => show(category, 0)} onClick={close}
              aria-expanded={category.children?.length ? open?.id === category.id : undefined}
              onKeyDown={(event) => {
                if (event.key !== 'ArrowDown' || open?.id !== category.id) return
                event.preventDefault()
                document.querySelector('#category-panel a')?.focus()
              }}>
              {category.title}
            </Item>
          ))}
        </ul>
        {more.left && (
          <button type="button" className="cat-arrow start-0 d-none d-md-grid" aria-label="Earlier categories" onClick={() => scroll(-1)}>
            <i className="fa-solid fa-chevron-left" aria-hidden="true" />
          </button>
        )}
        {more.right && (
          <button type="button" className="cat-arrow end-0 d-none d-md-grid" aria-label="More categories" onClick={() => scroll(1)}>
            <i className="fa-solid fa-chevron-right" aria-hidden="true" />
          </button>
        )}
      </div>
      {open && <div onMouseEnter={() => clearTimeout(timer.current)}><CategoryPanel category={open} onPick={close} /></div>}
    </nav>
  )
}

export default CategoryBar
