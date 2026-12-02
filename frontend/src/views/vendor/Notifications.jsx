import dayjs from 'dayjs'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { send } from '../../utils/send'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import StatCards from '../StatCards'

export const SaleNotices = ({ data, onSeen }) => (
  <>
    <StatCards stats={[['Unread', data.unread], ['Read', data.read], ['All', data.total]]} />
    {data.notifications.length === 0 ? <p>No new notifications.</p> : (
      <ul className="list-group">
        {data.notifications.map((note) => (
          <li className="list-group-item d-flex justify-content-between align-items-center gap-3" key={note.id}>
            <div>
              <strong>New sale{note.item && `: ${note.item} × ${note.qty}`}</strong>
              <div className="small text-secondary">
                {dayjs(note.date).format('D MMMM YYYY')}
                {note.oid && <> · <Link to={`/vendor/orders/${note.oid}`}>{note.oid}</Link></>}
              </div>
            </div>
            <button type="button" className="btn btn-sm btn-outline-success" onClick={() => onSeen?.(note.id)}>Mark as read</button>
          </li>
        ))}
      </ul>
    )}
  </>
)

const Notifications = () => {
  const notices = useGet('vendor/notifications/', { auth: true })
  const [error, setError] = useState(null)

  const markSeen = async (id) => {
    const result = await send('post', `vendor/notifications/${id}/seen/`, undefined, 'Could not mark it as read.')
    setError(result.error)
    if (!result.error) notices.reload()
  }

  return (
    <>
      <h1 className="h3 mb-3">Notifications</h1>
      {error && <p role="alert" className="alert alert-danger">{error}</p>}
      <Loaded result={notices} what="your notifications">{(data) => <SaleNotices data={data} onSeen={markSeen} />}</Loaded>
    </>
  )
}

export default Notifications
