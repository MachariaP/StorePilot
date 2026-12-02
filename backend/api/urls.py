from django.urls import path
from rest_framework_simplejwt.views import TokenBlacklistView, TokenRefreshView

from api import views as api_views
from customer import views as customer_views
from store import views as store_views
from userauths import views as userauths_views
from vendor import views as vendor_views

urlpatterns = [
    path('user/logout/', TokenBlacklistView.as_view()),
    path('user/password/', userauths_views.PasswordUpdateAPIView.as_view()),
    path('user/password-change/', userauths_views.PasswordChangeView.as_view()),
    path('user/password-reset/', userauths_views.PasswordResetRequestView.as_view()),
    path('user/profile/', userauths_views.ProfileAPIView.as_view()),
    path('user/register/', userauths_views.RegisterView.as_view()),
    path('user/token/', userauths_views.MyTokenObtainPairView.as_view()),
    path('user/token/refresh/', TokenRefreshView.as_view()),

    # Store
    path('cart/', store_views.CartAPIView.as_view()),
    path('cart/<int:pk>/', store_views.CartLineDeleteAPIView.as_view()),
    path('cart/totals/', store_views.CartTotalsAPIView.as_view()),
    path('checkout/<str:oid>/', store_views.CheckoutAPIView.as_view()),
    path('coupon/', store_views.CouponAPIView.as_view()),
    path('stripe-checkout/<str:oid>/', store_views.StripeCheckoutAPIView.as_view()),
    path('payment-success/', store_views.PaymentSuccessAPIView.as_view()),
    path('mpesa/<str:oid>/', store_views.MpesaAPIView.as_view()),
    path('mpesa/<str:oid>/status/', store_views.MpesaStatusAPIView.as_view()),
    path('reviews/<int:product_id>/', store_views.ReviewAPIView.as_view()),
    path('search/', store_views.ProductSearchAPIView.as_view()),
    path('customer/orders/', customer_views.OrderListAPIView.as_view()),
    path('customer/orders/<str:oid>/', customer_views.OrderDetailAPIView.as_view()),
    path('customer/wishlist/', customer_views.WishlistAPIView.as_view()),
    path('customer/notifications/', customer_views.NotificationListAPIView.as_view()),
    path('customer/notifications/<int:pk>/seen/', customer_views.NotificationSeenAPIView.as_view()),
    path('vendor/stats/', vendor_views.StatsAPIView.as_view()),
    path('vendor/charts/', vendor_views.ChartsAPIView.as_view()),
    path('vendor/products/', vendor_views.ProductListAPIView.as_view()),
    path('vendor/products/<str:pid>/', vendor_views.ProductDetailAPIView.as_view()),
    path('vendor/orders/', vendor_views.OrderListAPIView.as_view()),
    path('vendor/orders/<str:oid>/', vendor_views.OrderDetailAPIView.as_view()),
    path('vendor/revenue/', vendor_views.RevenueAPIView.as_view()),
    path('vendor/earnings/', vendor_views.EarningsAPIView.as_view()),
    path('vendor/reviews/', vendor_views.ReviewListAPIView.as_view()),
    path('vendor/reviews/<int:pk>/', vendor_views.ReviewDetailAPIView.as_view()),
    path('vendor/coupons/', vendor_views.CouponListAPIView.as_view()),
    path('vendor/coupons/<int:pk>/', vendor_views.CouponDetailAPIView.as_view()),
    path('vendor/notifications/', vendor_views.NotificationListAPIView.as_view()),
    path('vendor/notifications/<int:pk>/seen/', vendor_views.NotificationSeenAPIView.as_view()),
    path('vendor/shop/', vendor_views.ShopSettingsAPIView.as_view()),
    path('shop/<slug:slug>/', vendor_views.ShopAPIView.as_view()),
    path('shop/<slug:slug>/products/', vendor_views.ShopProductsAPIView.as_view()),
    path('stripe-webhook/', store_views.StripeWebhookAPIView.as_view()),
    path('payment-callback/', store_views.MpesaCallbackAPIView.as_view()),
    path('customer/summary/', customer_views.SummaryAPIView.as_view()),
    path('vendor/register/', vendor_views.ShopRegisterAPIView.as_view()),
    path('vendor/register/code/', vendor_views.ShopCodeAPIView.as_view()),
    path('contact/', api_views.ContactAPIView.as_view()),
    path('sitemap.xml', api_views.sitemap),
    path('health/', api_views.health),
    path('customer/orders/<str:oid>/refund/', customer_views.RefundRequestAPIView.as_view()),
    path('vendor/payouts/', vendor_views.PayoutListAPIView.as_view()),
    path('flash-sale/', store_views.FlashSaleAPIView.as_view()),
    path('orders/', store_views.CreateOrderAPIView.as_view()),
    path('category/', store_views.CategoryListAPIView.as_view()),
    path('products/', store_views.ProductListAPIView.as_view()),
    path('products/<slug:slug>/', store_views.ProductDetailAPIView.as_view()),
]
