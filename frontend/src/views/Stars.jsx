const Stars = ({ rating }) => {
  const full = Math.round(Number(rating) || 0)
  return (
    <span className="stars" role="img" aria-label={`${full} out of 5 stars`}>
      {'★'.repeat(full)}{'☆'.repeat(5 - full)}
    </span>
  )
}

export default Stars
