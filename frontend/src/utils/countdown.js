const deadlines = new WeakMap()

// The moment a fetched sale ends on this device's clock, fixed the first time it is asked for
export const deadline = (sale, now = Date.now()) => {
  if (!deadlines.has(sale)) deadlines.set(sale, now + sale.seconds_left * 1000)
  return deadlines.get(sale)
}

// "1d 02:03:04" style parts for a number of seconds, never below zero
export const parts = (seconds) => {
  const left = Math.max(0, Math.floor(seconds))
  const two = (n) => String(n).padStart(2, '0')
  const days = Math.floor(left / 86400)
  return [
    ...(days ? [[String(days), 'days']] : []),
    [two(Math.floor(left / 3600) % 24), 'hrs'], [two(Math.floor(left / 60) % 60), 'min'], [two(left % 60), 'sec'],
  ]
}
