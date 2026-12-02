import { Component } from 'react'

export const CrashScreen = () => (
  <main className="container py-5 flex-grow-1 text-center" role="alert">
    <h1 className="h3">Something went wrong on this page</h1>
    <p>Reload to try again. Your cart and account are not affected.</p>
    <button type="button" className="btn btn-primary me-2" onClick={() => window.location.reload()}>Reload</button>
    <a className="btn btn-outline-primary" href="/">Go to the home page</a>
  </main>
)

// Without this, one broken component leaves the whole site blank
class ErrorBoundary extends Component {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch(error, info) {
    console.error('The page crashed', error, info.componentStack)
  }

  render() {
    return this.state.failed ? <CrashScreen /> : this.props.children
  }
}

export default ErrorBoundary
