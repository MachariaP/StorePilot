import { useEffect, useRef, useState } from 'react'
import { parts } from '../../utils/countdown'

// Counts down from the server's figure against this device's own elapsed time
const Countdown = ({ seconds, onEnd }) => {
  const [left, setLeft] = useState(seconds)
  const ended = useRef(onEnd)
  useEffect(() => {
    ended.current = onEnd
  }, [onEnd])
  useEffect(() => {
    const until = Date.now() + seconds * 1000
    const timer = setInterval(() => {
      const rest = Math.round((until - Date.now()) / 1000)
      setLeft(rest)
      if (rest <= 0) {
        clearInterval(timer)
        ended.current?.()
      }
    }, 1000)
    return () => clearInterval(timer)
  }, [seconds])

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
