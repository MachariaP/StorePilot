import { useParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import PagedProducts, { usePage } from './PagedProducts'
import usePageMeta from '../../utils/usePageMeta'

export const ShopHeader = ({ shop }) => (
  <header className="text-center mb-4">
    {shop.image && (
      <img src={shop.image} alt="" width="120" height="120" className="rounded-circle mb-2" style={{ objectFit: 'cover' }}
        onError={(event) => { event.currentTarget.hidden = true }} />
    )}
    <h1 className="h3">{shop.name}</h1>
    {shop.code && <p className="small text-secondary mb-1">Shop ID {shop.code}</p>}
    <p className="text-secondary" style={{ whiteSpace: 'pre-line' }}>{shop.description}</p>
  </header>
)

const Shop = () => {
  const { slug } = useParams()
  const shop = useGet(`shop/${encodeURIComponent(slug)}/`)
  const [page, turn] = usePage()
  const products = useGet(`shop/${encodeURIComponent(slug)}/products/?page=${page}`)
  usePageMeta(shop.data?.name ?? 'Shop')

  return (
    <main className="container py-4 flex-grow-1">
      <Loaded result={shop} what="the shop">{(data) => <ShopHeader shop={data} />}</Loaded>
      <Loaded result={products} what="the products">
        {(data) => <PagedProducts data={data} page={page} onTurn={turn} empty="No products yet." />}
      </Loaded>
    </main>
  )
}

export default Shop
