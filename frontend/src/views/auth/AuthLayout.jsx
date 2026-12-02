// Centred card shared by the account pages
export const AuthPage = ({ title, children }) => (
  <main className="container py-5 flex-grow-1" style={{ maxWidth: '30rem' }}>
    <div className="card shadow-sm">
      <div className="card-body p-4">
        <h1 className="h3 text-center mb-4">{title}</h1>
        {children}
      </div>
    </div>
  </main>
)

export const SubmitButton = ({ busy, icon, children }) => (
  <button type="submit" className="btn btn-primary w-100" disabled={busy}>
    {busy ? (
      <><span className="spinner-border spinner-border-sm me-2" aria-hidden="true" />Processing…</>
    ) : (
      <><i className={`fa-solid ${icon} me-2`} aria-hidden="true" />{children}</>
    )}
  </button>
)
