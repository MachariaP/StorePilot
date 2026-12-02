import { useEffect, useRef, useState } from 'react'
import { deadline, parts } from '../../utils/countdown'

// Counts down from the server's figure against this device's own elapsed time
const Countdown = ({ sale, onEnd }) => {
  const until = deadline(sale)
  const [left, setLeft] = useState(() => Math.round((until - Date.now()) / 1000))
  const ended = useRef(onEnd)
  useEffect(() => {
    ended.current = onEnd
  }, [onEnd])
  useEffect(() => {
    const timer = setInterval(() => {
      const rest = Math.round((until - Date.now()) / 1000)
      setLeft(rest)
      if (rest <= 0) {
        clearInterval(timer)
        ended.current?.()
      }
    }, 1000)
    return () => clearInterval(timer)
  }, [until])

  const shown = parts(left)
  return (
    <div className="countdown" role="timer" aria-label={`Ends in ${shown.map(([value, unit]) => `${value} ${unit}`).join(' ')}`}>
      {shown.map(([value, unit]) => (
        <span className="count-box" key={unit} aria-hidden="true">
          <strong key={value}>{value}</strong><small>{unit}</small>
        </span>
      ))}
    </div>
  )
}

export default Countdown
