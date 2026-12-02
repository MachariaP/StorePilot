import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useCurrencyStore } from '../../store/currency'
import { discount } from '../../utils/discount'
import { money } from '../../utils/money'
import Countdown from './Countdown'

// Every slide says only what is true now: a running sale, the best real discounts, and the shop itself
export const buildSlides = (sale, deals) => [
  ...(sale?.products?.length ? [{
    key: 'sale', tone: 'sale', kicker: 'Hot deals', title: `${sale.title}: ${sale.percent}% off`,
    text: 'Prices return to normal when the clock stops.', to: `/detail/${sale.products[0].slug}`, action: 'Grab the deal',
    products: sale.products.slice(0, 3), seconds: sale.seconds_left,
  }] : []),
  ...(deals.length ? [{
    key: 'deals', tone: 'deals', kicker: 'On offer now', title: `Save up to ${discount(deals[0])}%`,
    text: 'Reduced prices from independent shops.', to: `/detail/${deals[0].slug}`, action: 'See the offer',
    products: deals.slice(0, 3),
  }] : []),
  {
    key: 'shop', tone: 'shop', kicker: 'Independent shops, one cart', title: 'Shop from independent sellers',
    text: 'Pay by M-Pesa or card, and follow your order to the door.', to: '/products', action: 'Shop now', products: [],
  },
]

const Offer = ({ product, order }) => {
  const currency = useCurrencyStore((state) => state.currency)
  return (
    <Link className="offer-card" to={`/detail/${product.slug}`} style={{ animationDelay: `${0.15 + order * 0.12}s` }}>
      <span className="offer-off">-{discount(product)}%</span>
      <img src={product.image} alt="" />
      <span className="offer-name">{product.title}</span>
      <strong>{money(product.price, currency)}</strong>
    </Link>
  )
}

const HeroBanner = ({ sale, deals, onSaleEnd }) => {
  const slides = buildSlides(sale, deals)
  const [index, setIndex] = useState(0)
  const [held, setHeld] = useState(false) // paused by the shopper, or while they are reading or tabbing through
  const [paused, setPaused] = useState(false)
  const current = slides[index % slides.length]

  useEffect(() => {
    const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
    if (held || paused || still || slides.length < 2) return undefined
    const timer = setTimeout(() => setIndex((old) => (old + 1) % slides.length), 6000)
    return () => clearTimeout(timer)
  }, [index, held, paused, slides.length])

  return (
    <section className={`banner banner-${current.tone} h-100 position-relative overflow-hidden`} aria-roledescription="carousel"
      aria-label="Offers" onMouseEnter={() => setHeld(true)} onMouseLeave={() => setHeld(false)}
      onFocus={() => setHeld(true)} onBlur={() => setHeld(false)}>
      <div className="slide d-flex flex-wrap align-items-center gap-4 p-4 p-lg-5" key={current.key}>
        <div className="slide-copy">
          <p className="text-uppercase fw-semibold mb-2">
            {current.key === 'sale' && <i className="fa-solid fa-fire flame me-2" aria-hidden="true" />}{current.kicker}
          </p>
          <h1 className="display-6 fw-bold">{current.title}</h1>
          <p className="mb-3">{current.text}</p>
          {current.seconds > 0 && <Countdown seconds={current.seconds} onEnd={onSaleEnd} />}
          <Link className="btn btn-light fw-bold px-4 mt-3 pulse" to={current.to}>{current.action}</Link>
        </div>
        {current.products.length > 0 && (
          <div className="offer-cards ms-lg-auto">
            {current.products.map((product, order) => <Offer key={product.id} product={product} order={order} />)}
          </div>
        )}
      </div>
      {slides.length > 1 && (
        <div className="slide-controls">
          {slides.map((slide, at) => (
            <button type="button" key={slide.key} className="slide-dot" aria-label={`Show: ${slide.title}`}
              aria-current={at === index % slides.length ? 'true' : undefined} onClick={() => setIndex(at)} />
          ))}
          <button type="button" className="slide-pause" aria-label={paused ? 'Play offers' : 'Pause offers'}
            onClick={() => setPaused((old) => !old)}>
            <i className={`fa-solid ${paused ? 'fa-play' : 'fa-pause'}`} aria-hidden="true" />
          </button>
        </div>
      )}
    </section>
  )
}

export default HeroBanner
