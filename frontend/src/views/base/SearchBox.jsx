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
    <form className="input-group" role="search" onSubmit={submit}>
      <input className="form-control" type="search" name="query" maxLength="100"
        placeholder="Search products and categories" aria-label="Search products" />
      <button type="submit" className="btn btn-primary px-4">Search</button>
    </form>
  )
}

export default SearchBox
