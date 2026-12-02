import dayjs from 'dayjs'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import useGet from '../../utils/useGet'
import createClient from '../../utils/useAxios'

export const NotificationList = ({ notifications, onSeen }) => {
  if (notifications.length === 0) return <p>No new notifications.</p>
  return (
    <ul className="list-group">
      {notifications.map((item) => (
        <li className="list-group-item d-flex justify-content-between align-items-center gap-3" key={item.id}>
          <div>
            <strong>Order confirmed</strong>
            <p className="mb-0">
              Your payment was received
              {item.oid && <> for order <Link to={`/customer/orders/${item.oid}`}>{item.oid}</Link></>}.
            </p>
            <span className="small text-secondary">{dayjs(item.date).format('D MMMM YYYY')}</span>
          </div>
          <button type="button" className="btn btn-sm btn-outline-success" onClick={() => onSeen?.(item.id)}>
            Mark as read
          </button>
        </li>
      ))}
    </ul>
  )
}

const Notifications = () => {
  const notifications = useGet('customer/notifications/', { auth: true })
  const [failed, setFailed] = useState(false)

  const markSeen = async (id) => {
    setFailed(false)
    try {
      await createClient().post(`customer/notifications/${id}/seen/`)
      notifications.reload()
    } catch {
      setFailed(true)
    }
  }

  return (
    <>
      <h1 className="h3 mb-3">Notifications</h1>
      {failed && <p role="alert" className="alert alert-danger">Could not mark it as read.</p>}
      {notifications.loading && <p role="status">Loading notifications…</p>}
      {notifications.error && <p role="alert" className="alert alert-danger">Could not load your notifications.</p>}
      {notifications.data && <NotificationList notifications={notifications.data} onSeen={markSeen} />}
    </>
  )
}

export default Notifications
