import usePageMeta from '../../utils/usePageMeta'
import { PAGES } from './pages'

const InfoPage = ({ name }) => {
  const page = PAGES[name]
  usePageMeta(page.title)

  return (
    <main className="container py-5 flex-grow-1" style={{ maxWidth: '46rem' }}>
      <h1 className="h2 mb-3">{page.title}</h1>
      {page.draft && (
        <p className="alert alert-warning" role="note">Draft: this policy has not been reviewed and is not yet in force.</p>
      )}
      {page.sections.map(([heading, text]) => (
        <section className="mb-4" key={heading}>
          <h2 className="h5">{heading}</h2>
          <p>{text}</p>
        </section>
      ))}
    </main>
  )
}

export default InfoPage
