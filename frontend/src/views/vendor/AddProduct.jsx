import { useNavigate } from 'react-router-dom'
import ProductForm from './ProductForm'

const AddProduct = () => {
  const navigate = useNavigate()

  return (
    <>
      <h1 className="h3 mb-3">Add a product</h1>
      <ProductForm onSaved={() => navigate('/vendor/products')} />
    </>
  )
}

export default AddProduct
