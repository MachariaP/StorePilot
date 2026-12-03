import { BrowserRouter, Route, Routes } from 'react-router-dom'
import MainWrapper from './layouts/MainWrapper'
import PrivateRoute from './layouts/PrivateRoute'
import CreatePassword from './views/auth/CreatePassword'
import ForgotPassword from './views/auth/ForgotPassword'
import Login from './views/auth/Login'
import Logout from './views/auth/Logout'
import Register from './views/auth/Register'
import StoreFooter from './views/base/StoreFooter'
import BottomNav from './views/base/BottomNav'
import ErrorBoundary from './views/base/ErrorBoundary'
import NotFound from './views/base/NotFound'
import Contact from './views/info/Contact'
import InfoPage from './views/info/InfoPage'
import Sell from './views/Sell'
import StoreHeader from './views/base/StoreHeader'
import Account from './views/customer/Account'
import Dashboard from './views/vendor/Dashboard'
import VendorLayout from './views/vendor/VendorLayout'
import Payouts from './views/vendor/Payouts'
import EditProduct from './views/vendor/EditProduct'
import AddProduct from './views/vendor/AddProduct'
import ShopSettings from './views/vendor/ShopSettings'
import ProfileSettings from './views/vendor/ProfileSettings'
import VendorNotifications from './views/vendor/Notifications'
import EditCoupon from './views/vendor/EditCoupon'
import Coupons from './views/vendor/Coupons'
import VendorReviews from './views/vendor/Reviews'
import Earnings from './views/vendor/Earnings'
import VendorOrderDetail from './views/vendor/OrderDetail'
import VendorOrders from './views/vendor/Orders'
import VendorProducts from './views/vendor/Products'
import CustomerLayout from './views/customer/CustomerLayout'
import Invoice from './views/customer/Invoice'
import Notifications from './views/customer/Notifications'
import OrderDetail from './views/customer/OrderDetail'
import Orders from './views/customer/Orders'
import Settings from './views/customer/Settings'
import Wishlist from './views/customer/Wishlist'
import Cart from './views/store/Cart'
import Checkout from './views/store/Checkout'
import PaymentSuccess from './views/store/PaymentSuccess'
import Browse from './views/store/Browse'
import ProductDetail from './views/store/ProductDetail'
import Products from './views/store/Products'
import Search from './views/store/Search'
import Shop from './views/store/Shop'

function App() {
  return (
    <BrowserRouter>
      <MainWrapper>
        <StoreHeader />
        <ErrorBoundary>
        <Routes>
          <Route path="/" element={<Products />} />
          <Route path="/detail/:slug" element={<ProductDetail />} />
          <Route path="/products" element={<Browse />} />
          <Route path="/category/:slug" element={<Browse />} />
          <Route path="/sell" element={<Sell />} />
          <Route path="/about" element={<InfoPage key="about" name="about" />} />
          <Route path="/help" element={<InfoPage key="help" name="help" />} />
          <Route path="/terms" element={<InfoPage key="terms" name="terms" />} />
          <Route path="/privacy" element={<InfoPage key="privacy" name="privacy" />} />
          <Route path="/returns" element={<InfoPage key="returns" name="returns" />} />
          <Route path="/contact" element={<Contact />} />
          <Route path="/search" element={<Search />} />
          <Route path="/shop/:slug" element={<Shop />} />
          <Route path="/cart" element={<Cart />} />
          <Route path="/checkout/:orderId" element={<Checkout />} />
          <Route path="/payment-success/:orderId" element={<PaymentSuccess />} />
          <Route path="/vendor" element={<PrivateRoute><VendorLayout /></PrivateRoute>}>
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="products" element={<VendorProducts />} />
            <Route path="orders" element={<VendorOrders />} />
            <Route path="orders/:orderId" element={<VendorOrderDetail />} />
            <Route path="earnings" element={<Earnings />} />
            <Route path="reviews" element={<VendorReviews />} />
            <Route path="coupons" element={<Coupons />} />
            <Route path="coupons/:couponId" element={<EditCoupon />} />
            <Route path="notifications" element={<VendorNotifications />} />
            <Route path="profile" element={<ProfileSettings />} />
            <Route path="shop" element={<ShopSettings />} />
            <Route path="products/new" element={<AddProduct />} />
            <Route path="products/:pid/edit" element={<EditProduct />} />
            <Route path="payouts" element={<Payouts />} />
            {/* vendor pages */}
          </Route>
          <Route path="/customer" element={<PrivateRoute><CustomerLayout /></PrivateRoute>}>
            <Route path="account" element={<Account />} />
            <Route path="orders" element={<Orders />} />
            <Route path="orders/:orderId" element={<OrderDetail />} />
            <Route path="orders/:orderId/invoice" element={<Invoice />} />
            <Route path="wishlist" element={<Wishlist />} />
            <Route path="notifications" element={<Notifications />} />
            <Route path="settings" element={<Settings />} />
          </Route>
          <Route path="/forgot-password" element={<ForgotPassword />} />
          <Route path="/create-new-password" element={<CreatePassword />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/logout" element={<Logout />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
        </ErrorBoundary>
        <StoreFooter />
        <BottomNav />
      </MainWrapper>
    </BrowserRouter>
  )
}

export default App
