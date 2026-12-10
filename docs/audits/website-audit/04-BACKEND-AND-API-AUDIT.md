# 04 - Backend and API Audit

## Architecture

### Tech Stack
- **Framework:** Django 5.2.19
- **API:** Django REST Framework
- **Authentication:** SimpleJWT (access: 5 min, refresh: 50 days)
- **Database:** PostgreSQL (production) / SQLite (development)
- **Admin:** Jazzmin with Cyborg dark theme

### App Structure

| App | Purpose |
|-----|---------|
| `store` | Products, categories, cart, orders, payments, reviews, coupons |
| `userauths` | User accounts, profiles, authentication |
| `vendor` | Vendor/shop management |
| `customer` | Customer-specific views (orders, wishlist, notifications) |
| `api` | Contact form, sitemap, health check |

### URL Structure (`/api/v1/`)

#### Authentication & User
| Endpoint | Method | View | Auth | Purpose |
|----------|--------|------|------|---------|
| `user/token/` | POST | `MyTokenObtainPairView` | None | Login (rate-limited: 10/min) |
| `user/token/refresh/` | POST | `TokenRefreshView` | None | Refresh JWT token |
| `user/logout/` | POST | `TokenBlacklistView` | None | Blacklist refresh token |
| `user/register/` | POST | `RegisterView` | None | Create account (rate-limited: 10/hour) |
| `user/password-reset/` | POST | `PasswordResetRequestView` | None | Request reset email (rate-limited: 5/hour) |
| `user/password-change/` | POST | `PasswordChangeView` | None | Set new password from reset link |
| `user/password/` | POST | `PasswordUpdateAPIView` | JWT | Change password while logged in |
| `user/profile/` | GET/PATCH | `ProfileAPIView` | JWT | Read/update own profile |

#### Store (Public)
| Endpoint | Method | View | Auth | Purpose |
|----------|--------|------|------|---------|
| `category/` | GET | `CategoryListAPIView` | None | List categories (hierarchical) |
| `products/` | GET | `ProductListAPIView` | None | List products (filterable, paginated) |
| `products/<slug>/` | GET | `ProductDetailAPIView` | None | Single product |
| `search/?query=` | GET | `ProductSearchAPIView` | None | Search products |
| `flash-sale/` | GET | `FlashSaleAPIView` | None | Active flash sale |
| `cart/?cart_id=` | GET | `CartAPIView` | Optional | Get cart lines |
| `cart/` | POST | `CartAPIView` | Optional | Add/update cart line |
| `cart/totals/?cart_id=` | GET | `CartTotalsAPIView` | Optional | Cart totals |
| `cart/<id>/` | DELETE | `CartLineDeleteAPIView` | Optional | Remove cart line |
| `orders/` | POST | `CreateOrderAPIView` | Optional | Create order from cart |
| `checkout/<oid>/` | GET | `CheckoutAPIView` | Optional | Get order details |
| `coupon/` | POST | `CouponAPIView` | Optional | Apply coupon (rate-limited: 30/hour) |
| `stripe-checkout/<oid>/` | POST | `StripeCheckoutAPIView` | Optional | Start Stripe payment |
| `payment-success/` | POST | `PaymentSuccessAPIView` | Optional | Verify Stripe payment |
| `mpesa/<oid>/` | POST | `MpesaAPIView` | Optional | Initiate M-Pesa (rate-limited: 10/hour) |
| `mpesa/<oid>/status/` | POST | `MpesaStatusAPIView` | Optional | Check M-Pesa status |
| `reviews/<product_id>/` | GET/POST | `ReviewAPIView` | Optional/Required | List/add reviews |
| `stripe-webhook/` | POST | `StripeWebhookAPIView` | None (signed) | Stripe webhook |
| `payment-callback/` | POST | `MpesaCallbackAPIView` | None | M-Pesa callback |

#### Customer (Authenticated)
| Endpoint | Method | View | Auth | Purpose |
|----------|--------|------|------|---------|
| `customer/orders/` | GET | `OrderListAPIView` | JWT | List paid orders |
| `customer/orders/<oid>/` | GET | `OrderDetailAPIView` | JWT | Order detail |
| `customer/orders/<oid>/refund/` | POST | `RefundRequestAPIView` | JWT | Request refund |
| `customer/wishlist/` | GET/POST | `WishlistAPIView` | JWT | List/add/remove wishlist |
| `customer/notifications/` | GET | `NotificationListAPIView` | JWT | Unread notifications |
| `customer/notifications/<id>/seen/` | POST | `NotificationSeenAPIView` | JWT | Mark seen |
| `customer/summary/` | GET | `SummaryAPIView` | JWT | Order/wishlist/notification counts |

#### Vendor (Authenticated + Vendor)
| Endpoint | Method | View | Auth | Purpose |
|----------|--------|------|------|---------|
| `vendor/stats/` | GET | `StatsAPIView` | JWT | Dashboard stats |
| `vendor/charts/` | GET | `ChartsAPIView` | JWT | Monthly charts data |
| `vendor/products/` | GET/POST | `ProductListAPIView` | JWT | List/create products |
| `vendor/products/<pid>/` | GET/PATCH/DELETE | `ProductDetailAPIView` | JWT | Product CRUD |
| `vendor/orders/` | GET | `OrderListAPIView` | JWT | List sales orders |
| `vendor/orders/<oid>/` | GET/PATCH | `OrderDetailAPIView` | JWT | Sale detail / delivery update |
| `vendor/revenue/` | GET | `RevenueAPIView` | JWT | Total revenue |
| `vendor/earnings/` | GET | `EarningsAPIView` | JWT | Earnings breakdown |
| `vendor/reviews/` | GET | `ReviewListAPIView` | JWT | Product reviews |
| `vendor/reviews/<id>/` | GET/PATCH | `ReviewDetailAPIView` | JWT | Review reply |
| `vendor/coupons/` | GET/POST | `CouponListAPIView` | JWT | List/create coupons |
| `vendor/coupons/<id>/` | GET/PATCH/DELETE | `CouponDetailAPIView` | JWT | Coupon CRUD |
| `vendor/notifications/` | GET | `NotificationListAPIView` | JWT | Unread notifications |
| `vendor/notifications/<id>/seen/` | POST | `NotificationSeenAPIView` | JWT | Mark seen |
| `vendor/shop/` | GET/PATCH | `ShopSettingsAPIView` | JWT | Shop settings |
| `vendor/register/` | POST | `ShopRegisterAPIView` | Optional | Register shop |
| `vendor/register/code/` | POST | `ShopCodeAPIView` | JWT | Send SMS verification |
| `vendor/payouts/` | GET | `PayoutListAPIView` | JWT | Payout history |

#### Public Shop Pages
| Endpoint | Method | View | Auth | Purpose |
|----------|--------|------|------|---------|
| `shop/<slug>/` | GET | `ShopAPIView` | None | Public shop info |
| `shop/<slug>/products/` | GET | `ShopProductsAPIView` | None | Shop's published products |

#### Other
| Endpoint | Method | View | Auth | Purpose |
|----------|--------|------|------|---------|
| `contact/` | POST | `ContactAPIView` | None | Contact form (rate-limited: 5/hour) |
| `sitemap.xml` | GET | `sitemap` | None | XML sitemap |
| `health/` | GET | `health` | None | Health check |

---

## Business Logic Analysis

### Cart → Order Flow

1. **Add to cart** (`CartAPIView.create`)
   - Validates product is on sale and vendor is active
   - Creates or updates cart line with qty
   - Recalculates price via `price_line()`
   - Returns success message

2. **Create order** (`CreateOrderAPIView.post`)
   - Validates all cart lines still available
   - Prices each line at current rates
   - Uses `select_for_update()` to prevent race conditions
   - Creates `CartOrder` and `CartOrderItem` records
   - Associates vendors via M2M

**Assessment:** Transactional integrity is maintained. Server-side pricing prevents manipulation. **Good.**

### Payment Flow

#### Stripe
1. `start_payment()` creates Stripe Checkout session
2. Customer pays on Stripe's hosted page
3. `verify_payment()` confirms payment via Stripe API
4. Stock is decremented
5. Cart lines are deleted
6. Notifications are sent

#### M-Pesa
1. `start_mpesa()` initiates STK push
2. Safaricom sends payment prompt to phone
3. Customer enters PIN
4. Safaricom calls callback with result
5. `check_mpesa()` verifies with Safaricom API
6. Same fulfillment steps as Stripe

**Issues Found:**
- `close_session()` cancels old Stripe sessions when order is updated
- `reconcile()` command checks pending payments — good for recovery
- M-Pesa uses polling model, not just callbacks — resilient

**Assessment:** Payment flow is well-designed with proper idempotency. **Good.**

### Stock Management

**Issue:** Stock is checked when payment starts (`_require_payable()`) but NOT reserved. Only decremented when payment completes (`_take_stock()`).

```python
# payments.py lines 59-67
for item in order.items.all():
    product = Product.objects.select_for_update().get(pk=item.product_id)
    if item.qty > product.stock_qty:
        logger.error('Order %s is paid but %s is oversold', order.oid, product.title)
    product.stock_qty = max(product.stock_qty - item.qty, 0)
```

**Risk:** Two customers could start Stripe checkout for the last item simultaneously. Both would pass the stock check. Whichever pays first succeeds; the second would also succeed because stock isn't reserved.

**Assessment:** Race condition possible. Comment in code acknowledges this. **Medium risk.**

### Coupon Logic

- Coupons are vendor-specific
- One coupon per order line
- Coupons reduce the `subtotal` (goods price), not shipping/tax/fees
- Coupon use is tracked per user via M2M

**Assessment:** Sound coupon logic. **Good.**

### Review System

- Reviews are created inactive (`active=False`)
- Only activated by admin in Django admin
- Product `rating` is recomputed via signal on review save/delete
- Users can only review products they haven't already reviewed

**Assessment:** Review integrity is maintained. **Good.**

### Refund Flow

1. Buyer submits refund request with reason
2. Staff review in admin
3. Staff marks as refunded (with M-Pesa reference) or rejected (with response)
4. If refunded by card: Stripe refund is initiated
5. Pending delivery items are restocked
6. Buyer notified by email

**Assessment:** Complete refund workflow. **Good.**

---

## Request/Response Validation

### Serializer Validation

All input serializers validate thoroughly:

- `CartInputSerializer`: Validates stock qty, size/color choices
- `OrderInputSerializer`: Validates required fields
- `MpesaSerializer`: Validates phone number regex
- `ProductInputSerializer`: Validates status transitions, gallery limits
- `ReviewInputSerializer`: Validates rating range

**Assessment:** Input validation is comprehensive. **Good.**

### Response Serialization

All serializers use `ReadOnlySerializer` base class that:
- Sets all fields to read-only
- Removes validators
- Nulls out querysets

This prevents mass assignment even if view permissions are misconfigured.

**Assessment:** Defense in depth. **Good.**

---

## Endpoint Issues

### 1. Customer Refund IDOR (MEDIUM)

**File:** `customer/views.py` line 51

```python
def get_queryset(self):
    return CartOrder.objects.filter(buyer=self.me, payment_status=CartOrder.PaymentStatus.PAID)
```

The `RefundRequestAPIView` filters orders by buyer, but then the `post()` method creates a refund request. However, it checks `order.refunds.filter(status=...)` for existing requests.

**Issue:** A user could theoretically iterate through order OIDs and create refund requests for any paid order they can guess.

**Fix:** The view already filters `get_queryset()` to only orders belonging to the current user. The OID is unguessable (ShortUUID). This is likely safe.

### 2. Cart Line Access (LOW)

**File:** `store/views.py` line 186

```python
def get_queryset(self):
    return cart_lines(self.request)  # a line outside your cart is simply "not found"
```

Cart lines use `cart_id` for guests, which is generated client-side and stored in localStorage. If a user guesses another user's `cart_id`, they could delete those cart items.

**Severity:** LOW — `cart_id` is 20+ characters, unguessable. But the issue is noted.

### 3. Vendor Can Access Any Order Detail (MEDIUM)

**File:** `vendor/views.py` lines 133-135

```python
class OrderListAPIView(MyOrders, generics.ListAPIView):
    pass
```

The vendor orders endpoint shows ALL paid orders that contain the vendor's products. This is correct behavior — vendors should see orders for their products.

**Assessment:** Authorization is correct. **Good.**

### 4. Public Shop Products Endpoint (LOW)

**File:** `vendor/views.py` line 258

```python
def get_queryset(self):
    shop = get_object_or_404(Vendor, slug=self.kwargs['slug'], active=True)
    return public_products().filter(vendor=shop)
```

Shows only published products from active vendors. Correct.

**Assessment:** Access control is proper. **Good.**

---

## Error Handling

### Consistent Error Responses

DRF automatically returns validation errors in a consistent format:

```json
{"field": ["Error message"]}
```

Custom errors use `raise ValidationError({'detail': 'message'})` which returns:

```json
{"detail": "message"}
```

**Assessment:** Error responses are consistent. **Good.**

### Payment Errors

All payment functions raise `PaymentError` or `PaymentsOff` exceptions which are caught and logged. The error message shown to users is sanitized.

**Assessment:** Errors are handled gracefully. **Good.**

---

## Rate Limiting

Rate limits configured in `settings.py`:

```python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_RATES': {
        'login': '10/min',
        'register': '10/hour',
        'contact': '5/hour',
        'password_reset': '5/hour',
        'coupon': '30/hour',
        'mpesa': '10/hour',
        'sms': '10/hour',
        'admin_login': '10/hour',
        'admin_code': '10/hour',
    },
}
```

**Assessment:** Comprehensive rate limiting. **Good.**

---

## Logging

Configured in `settings.py`:

```python
'loggers': {
    name: {'handlers': ['console', 'mail'], 'level': 'INFO', 'propagate': False}
    for name in ('django', 'store', 'userauths', 'vendor', 'customer', 'api')
}
```

Logs are written to console and emailed to admins in production.

**Notable logged events:**
- Payment reconciliation failures (line 65 in payments.py: "Order %s is paid but %s is oversold")
- Stripe session mismatches (line 192)
- Health check database failures

**Assessment:** Logging is appropriate. **Good.**

---

## Admin Security

### Login Rate Limiting

**File:** `userauths/admin_security.py` lines 25-29

```python
class LoginRate(SimpleRateThrottle):
    scope = 'admin_login'
    def get_cache_key(self, request, view):
        return f'{self.scope}:{self.get_ident(request)}'
```

Limits to 10 login attempts per hour per IP.

### TOTP 2FA

**File:** `userauths/admin_security.py` lines 39-55

```python
def totp(secret, step):
    digest = hmac.new(base64.b32decode(secret), ...)
    return f'{number % 10 ** 6:06}'

def accept(factor, code, now=None):
    # Validates 6-digit code with 1 step tolerance
```

2FA is required when `ADMIN_2FA_REQUIRED=True` (set automatically when hosted).

**Assessment:** Admin security is well-implemented. **Good.**

---

## API Documentation

Swagger UI is provided via `drf_yasg` at the root URL when `DEBUG=True` or `DJANGO_API_DOCS=true`.

**Issue:** API docs are public (no auth required) which could leak API structure. However, docs are only available when explicitly enabled.

**Assessment:** API documentation is available for development. Should be disabled in production (which it is by default). **Good.**

---

## Summary

| Aspect | Score | Notes |
|--------|-------|-------|
| Architecture | 82/100 | Clean separation, well-organized apps |
| API Design | 80/100 | Logical structure, good naming |
| Business Logic | 78/100 | Sound logic, stock race condition |
| Security | 75/100 | Rate limiting good, but JWT in cookies issue |
| Error Handling | 80/100 | Consistent responses, proper logging |
| Performance | 78/100 | Indexed queries, select_related/prefetch |
| Documentation | 75/100 | Swagger available, code comments adequate |
| **Overall Backend** | **78/100** | Solid Django implementation |

---

## Backend Findings Summary

| Severity | Finding | File | Issue |
|----------|---------|------|-------|
| HIGH | Stock not reserved during payment | `store/payments.py:59` | Race condition for last item |
| MEDIUM | Admin 2FA not enforced locally | `settings.py:282` | Only enforced when hosted |
| MEDIUM | cart_id guest access | `store/views.py:186` | Potential cart access if ID guessed |
| LOW | Demo data commands not blocked | `store/management/commands/seed_demo.py` | Won't run when DEBUG=False (safe) |
| LOW | Refresh token lifetime 50 days | `settings.py:251` | Should be shorter |
| INFORMATIONAL | API docs public | `backend/urls.py` | Only if DJANGO_API_DOCS=True |
