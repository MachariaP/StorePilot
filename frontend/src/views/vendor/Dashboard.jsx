import { useState } from 'react'
import { useCurrencyStore } from '../../store/currency'
import { money } from '../../utils/money'
import useGet from '../../utils/useGet'
import LineChart from '../LineChart'
import Loaded from '../Loaded'
import StatCards from '../StatCards'
import { SalesTable } from './Orders'
import { ProductTable } from './Products'

const QuickView = () => {
  const [show, setShow] = useState('products')
  const list = useGet(`vendor/${show}/`, { auth: true })

  return (
    <section>
      <div className="btn-group mb-3" role="group" aria-label="Quick view">
        {['products', 'orders'].map((name) => (
          <button type="button" key={name} aria-pressed={show === name} onClick={() => setShow(name)}
            className={`btn btn-sm text-capitalize ${show === name ? 'btn-primary' : 'btn-outline-primary'}`}>{name}</button>
        ))}
      </div>
      <Loaded result={list} what={`your ${show}`}>
        {(data) => (show === 'products'
          ? <ProductTable products={data.slice(0, 8)} compact />
          : <SalesTable orders={data.slice(0, 8)} />)}
      </Loaded>
    </section>
  )
}

const Dashboard = () => {
  const stats = useGet('vendor/stats/', { auth: true })
  const charts = useGet('vendor/charts/', { auth: true })
  const currency = useCurrencyStore((state) => state.currency)

  return (
    <>
      <h1 className="h3 mb-3">Shop dashboard</h1>
      <Loaded result={stats} what="your figures">
        {(data) => (
          <StatCards stats={[['Products', data.products], ['Paid orders', data.orders], ['Revenue', money(data.revenue, currency)]]} />
        )}
      </Loaded>
      <Loaded result={charts} what="your charts">
        {(data) => (
          <div className="row">
            <div className="col-xl-6"><LineChart title="Paid orders by month" rows={data.orders.map((row) => [row.month, row.count])} /></div>
            <div className="col-xl-6"><LineChart title="Products added by month" rows={data.products.map((row) => [row.month, row.count])} /></div>
          </div>
        )}
      </Loaded>
      <QuickView />
    </>
  )
}

export default Dashboard
