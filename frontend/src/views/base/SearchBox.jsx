import { useNavigate } from 'react-router-dom'

const SearchBox = ({ onSearch }) => {
  const navigate = useNavigate()

  const submit = (event) => {
    event.preventDefault()
    const query = new FormData(event.currentTarget).get('query').trim()
    if (!query) return
    navigate(`/search?${new URLSearchParams({ query })}`)
    onSearch?.()
  }

  return (
    <form className="d-flex ms-lg-3 my-2 my-lg-0" role="search" onSubmit={submit}>
      <input className="form-control form-control-sm me-2" type="search" name="query" maxLength="100"
        placeholder="Search products" aria-label="Search products" />
      <button type="submit" className="btn btn-sm btn-outline-light">Search</button>
    </form>
  )
}

export default SearchBox
