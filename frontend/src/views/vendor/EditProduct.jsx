import { Link, useNavigate, useParams } from 'react-router-dom'
import useGet from '../../utils/useGet'
import Loaded from '../Loaded'
import ProductForm from './ProductForm'

const EditProduct = () => {
  const { pid } = useParams()
  const navigate = useNavigate()
  const product = useGet(`vendor/products/${encodeURIComponent(pid)}/`, { auth: true })

  return (
    <>
      <p><Link to="/vendor/products">← All products</Link></p>
      <h1 className="h3 mb-3">Edit product</h1>
      <Loaded result={product} what="the product">
        {(data) => <ProductForm product={data} onSaved={() => navigate('/vendor/products')} />}
      </Loaded>
    </>
  )
}

export default EditProduct
