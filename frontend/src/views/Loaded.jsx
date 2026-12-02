// Loading and error states for one useGet result; renders the children once the data is there
const Loaded = ({ result, what, children }) => {
  if (result.loading) {
    return (
      <p role="status" className="text-secondary py-4 text-center">
        <span className="spinner-border spinner-border-sm text-primary me-2" aria-hidden="true" />Loading {what}…
      </p>
    )
  }
  if (result.error) {
    return (
      <p role="alert" className="alert alert-danger">
        {result.error.response?.status === 403 ? 'You do not have a shop yet.' : `Could not load ${what}.`}
      </p>
    )
  }
  return children(result.data)
}

export default Loaded
