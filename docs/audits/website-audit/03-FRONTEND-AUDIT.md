# 03 - Frontend Audit

## Architecture Overview

### Tech Stack
- **Framework:** React 19.3.1 (with StrictMode enabled)
- **Bundler:** Vite 8.4.0
- **Routing:** React Router DOM v7.18.3
- **State Management:** Zustand 5.1.0
- **HTTP Client:** Axios 1.21.1
- **Styling:** Bootstrap 5 + custom CSS
- **Icons:** FontAwesome 7 (Free)
- **Utilities:** js-cookie, jwt-decode, dayjs, sweetalert2

### Directory Structure

```
frontend/src/
├── App.jsx                    # Route definitions
├── main.jsx                   # Entry point
├── index.css                  # Global styles + CSS variables
├── layouts/
│   ├── MainWrapper.jsx        # Wraps all pages
│   ├── PrivateRoute.jsx       # Auth guard
│   └── PrivateRoute.test.jsx
├── store/
│   ├── auth.js                # Auth state (Zustand)
│   ├── cart.js                # Cart count state
│   ├── country.js             # Country detection state
│   └── currency.js            # Currency preference state
├── utils/
│   ├── auth.js                # Login/register/logout/refresh token logic
│   ├── axios.js               # Public API client
│   ├── useAxios.js            # Auth-aware API client
│   ├── cartApi.js             # Cart operations
│   ├── addToCart.js           # Add to cart helper
│   ├── applyCoupon.js         # Coupon application
│   ├── createOrder.js         # Order creation
│   ├── startPayment.js        # Stripe payment initiation
│   ├── verifyPayment.js       # Stripe payment verification
│   ├── mpesa.js               # M-Pesa integration
│   ├── createReview.js        # Review creation
│   ├── toggleWishlist.js      # Wishlist toggle
│   ├── updateProfile.js       # Profile update
│   ├── useGet.js              # Data fetching hook
│   ├── usePageMeta.js         # Document title/description
│   ├── money.js               # Currency formatting
│   ├── discount.js            # Discount calculation
│   ├── cartId.js              # Cart ID generation/retrieval
│   ├── categories.js          # Category utilities
│   ├── countdown.js           # Flash sale countdown
│   ├── detectCountry.js       # Country detection from IP
│   ├── constants.js           # API URLs, exchange rates
│   ├── errorText.js           # Error message formatting
│   ├── send.js                # Generic API POST helper
│   ├── toForm.js              # FormData conversion
│   ├── toast.js               # SweetAlert2 toast wrapper
│   ├── productForm.js         # Product form validation
│   └── ... (many more utility files)
└── views/
    ├── auth/                  # Login, Register, Logout, ForgotPassword, CreatePassword
    ├── base/                  # StoreHeader, StoreFooter, BottomNav, Menu, CategoryBar, etc.
    ├── store/                 # Products, Browse, Cart, Checkout, ProductDetail, etc.
    ├── customer/               # Orders, Wishlist, Notifications, Settings, etc.
    ├── vendor/                 # Dashboard, Products, Orders, Earnings, etc.
    ├── info/                   # Contact, InfoPage, pages.js
    └── ... (shared components)
```

### Routing Architecture

Routes defined in `App.jsx` using React Router v7 `Routes` component:

| Route Pattern | Component | Auth Required |
|-------------|-----------|---------------|
| `/` | Products | No |
| `/detail/:slug` | ProductDetail | No |
| `/products` | Browse | No |
| `/category/:slug` | Browse | No |
| `/sell` | Sell | No |
| `/about\|help\|terms\|privacy\|returns` | InfoPage | No |
| `/contact` | Contact | No |
| `/search` | Search | No |
| `/shop/:slug` | Shop | No |
| `/cart` | Cart | No |
| `/checkout/:orderId` | Checkout | No (but needs order access) |
| `/payment-success/:orderId` | PaymentSuccess | No |
| `/vendor/*` | VendorLayout + children | Yes + Vendor |
| `/customer/*` | CustomerLayout + children | Yes |
| `/forgot-password\|/create-new-password\|/login\|/register\|/logout` | Auth pages | No (redirect if logged in) |
| `*` | NotFound | No |

**Issue:** `PrivateRoute` only checks if user is logged in, NOT if they have a vendor. Vendor routes should additionally check `vendor_id > 0` in the token.

---

## Component Architecture

### State Management (Zustand)

**Stores:**

1. **auth store** (`store/auth.js`)
```javascript
{
  allUserData: null,  // JWT token payload
  loading: false,
  user: () => ({ user_id, username }),
  setUser: (user) => set({ allUserData: user }),
  setLoading: (loading) => set({ loading }),
  isLoggedIn: () => allUserData !== null
}
```
**Issue:** `isLoggedIn` is a method that returns a boolean, but in `PrivateRoute.jsx` it's called as `state.isLoggedIn()`. This works but the pattern is unusual — typically Zustand stores expose raw values.

2. **cart store** (`store/cart.js`)
```javascript
{ count: 0, refresh: async () => { ... } }
```
Refreshes cart count from API. Returns early on error to preserve last known count.

3. **currency store** (`store/currency.js`)
```javascript
{ currency: 'KES', setCurrency: (c) => set({ currency: c }) }
```

4. **country store** (`store/country.js`)
```javascript
{ country: null, detectCountry: async () => { ... } }
```

**Assessment:** Zustand stores are lightweight and appropriate. No complex derived state. **Good.**

### Data Fetching Pattern

All API data fetching uses the `useGet` hook:

```javascript
const useGet = (path, { auth = false } = {}) => {
  const [result, setResult] = useState({ path: null })
  const [version, setVersion] = useState(0)
  const reload = useCallback(() => setVersion(old => old + 1), [])

  useEffect(() => {
    let current = true
    const client = auth ? createClient() : apiInstance
    client.get(path)
      .then(response => current && setResult({ path, data: response.data }))
      .catch(error => current && setResult({ path, error }))
    return () => { current = false }
  }, [path, auth, version])

  return result.path === path ? { ...result, reload } : { loading: true, reload }
}
```

**Issues:**
1. `version` state is incremented to trigger reloads, but the reload callback captures the old `version` value due to closure. This means `reload()` might not always work correctly if called rapidly.
2. The pattern of checking `result.path === path` to distinguish loading from errored state is clever but fragile.

**Assessment:** Functional but fragile. The reload pattern may have race conditions. **Adequate.**

### Loading States

Pages use a `Loaded` component to handle loading/error/data states:

```javascript
const Loaded = ({ result, what, children }) => {
  if (result.loading) return <p>Loading your {what}…</p>
  if (result.error) return <p>Could not load {what}.</p>
  return children(result.data)
}
```

**Assessment:** Simple and effective pattern. Consistent across pages. **Good.**

---

## Authentication Flow

### Token Storage

```javascript
// auth.js - setAuthUser
const COOKIE = { secure: true, sameSite: 'strict' }
Cookies.set('access_token', access, { ...COOKIE, expires: 1 })     // 1 day
Cookies.set('refresh_token', refresh, { ...COOKIE, expires: 7 })   // 7 days
```

**CRITICAL SECURITY ISSUE:** Tokens stored without `httpOnly: true`. JavaScript can read them via `Cookies.get()`, enabling XSS token theft.

### Token Refresh

```javascript
// useAxios.js - request interceptor
let access = Cookies.get('access_token')
if (!access || isAccessTokenExpired(access)) {
  if (!Cookies.get('refresh_token')) return request
  access = (await refreshTokens()).access
}
request.headers.Authorization = `Bearer ${access}`
```

**Issue:** If multiple requests fire simultaneously while the token is expired, multiple refresh requests could be made. However, `refreshTokens()` in auth.js implements a pending promise pattern that deduplicates simultaneous refresh calls:

```javascript
let pendingRefresh = null
export const refreshTokens = () => {
  pendingRefresh ??= apiInstance.post('user/token/refresh/', { refresh: Cookies.get('refresh_token') })
    ...
    .finally(() => { pendingRefresh = null })
  return pendingRefresh
}
```

**Assessment:** Token refresh deduplication is well-implemented. However, the non-HttpOnly storage is a critical vulnerability. **Poor from security standpoint.**

### PrivateRoute

```javascript
const PrivateRoute = ({ children }) => {
  const loggedIn = useAuthStore((state) => state.isLoggedIn())
  return loggedIn ? children : <Navigate to="/login" replace />
}
```

**Issue:** `isLoggedIn()` is a method on the store, but it's being called correctly. However, the vendor routes don't check if the user actually has a vendor (just that they're logged in). Any logged-in user can access `/vendor/*` routes, but the API will reject non-vendors.

**Assessment:** Basic auth guard works, but vendor access should be validated. **Adequate.**

---

## API Integration

### Public Client (`utils/axios.js`)

```javascript
const apiInstance = axios.create({
  baseURL: BASE_URL,  // from constants.js or VITE_API_URL
  timeout: 5000,
  headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
})
```

**Issue:** No request/response interceptors for error handling. Errors must be handled per-call.

### Auth Client (`utils/useAxios.js`)

```javascript
const useAxios = () => {
  const instance = axios.create({ baseURL: BASE_URL, timeout: 5000 })
  instance.interceptors.request.use(async (request) => {
    let access = Cookies.get('access_token')
    if (!access || isAccessTokenExpired(access)) {
      if (!Cookies.get('refresh_token')) return request
      access = (await refreshTokens()).access
    }
    request.headers.Authorization = `Bearer ${access}`
    return request
  })
  return instance
}
```

**Issues:**
1. No retry logic if refresh fails mid-request
2. No request timeout after token refresh
3. If `BASE_URL` is undefined from `constants.js`, requests will fail silently

**Assessment:** Basic auth integration works but lacks resilience. **Adequate.**

### Error Handling Pattern

All API calls follow a consistent error handling pattern:

```javascript
export const someAction = async (...params) => {
  try {
    const { data } = await createClient().post('path/', payload)
    return { result: data, error: null }
  } catch (error) {
    const detail = error.response?.status < 500 ? error.response.data : null
    return { result: null, error: detail ? errorText(detail.detail ?? detail) : 'Something went wrong' }
  }
}
```

**Assessment:** Consistent error handling across the codebase. Uses `errorText()` utility to format error messages for users. **Good.**

---

## Code Quality

### Duplication Issues

1. **Error handling** — Repeated in almost every utility. Could be extracted to a helper.

2. **`money()` formatting** — Defined in `utils/money.js` and also as inline function in vendor `Earnings.jsx` and `Dashboard.jsx`.

3. **Product card rendering** — `ProductCard` is well-isolated, but the "view on site" link appears in multiple vendor tables.

4. **Sort/filter patterns** — `SORTS` object in `Browse.jsx` and `Products.jsx` (vendor) are similar but not shared.

### Large Components

| Component | Lines | Issue |
|-----------|-------|-------|
| `ProductDetail.jsx` | 120 | Manageable, well-structured |
| `Checkout.jsx` | 96 | Contains `OrderView` sub-component |
| `SellerSignup.jsx` | 125 | Contains `ShopSignup` sub-component |
| `VendorProductSerializer` (backend) | 227 | Large but well-organized |

**Assessment:** No component is excessively large. Good use of sub-components. **Good.**

### Potential Memory Leaks

1. **useEffect cleanup** — `useGet.js` uses a `current` flag to ignore stale responses, which is correct.

2. **No cleanup in auth store** — No subscription cleanup needed for simple state.

3. **No interval cleanup** — `Countdown.jsx` uses `setInterval` but cleans up via `useEffect` return.

**Assessment:** No obvious memory leaks. **Good.**

### Console Errors

**NOT VERIFIED:** Cannot run the frontend without a running backend. Recommend running `yarn dev` and checking browser console for:
- React hooks warnings
- Missing dependencies
- CORS errors if API unavailable

---

## Build Configuration

### vite.config.js

```javascript
export default defineConfig({
  plugins: [react()],
})
```

**Issues:**
1. No build optimizations configured (no minification settings, no chunking)
2. No environment variable validation
3. No build analysis plugin

**Assessment:** Minimal config works but could be optimized. **Adequate.**

### package.json Scripts

```json
{
  "dev": "vite",
  "build": "vite build",
  "lint": "oxlint",
  "preview": "vite preview",
  "test": "vitest run"
}
```

**Assessment:** Standard scripts. Test runner uses `vitest` which is good. **Good.**

---

## Testing

### Test Files Found

32 test files across frontend:
- `utils/*.test.js` (16 files)
- `views/**/*.test.jsx` (11 files)
- `store/*.test.js` (2 files)
- `layouts/*.test.jsx` (1 file)
- `*.test.js` (2 files)

**NOT VERIFIED:** Cannot run tests without dependencies installed. Recommend running `yarn test` to verify test status.

**Assessment:** Good test coverage for utility functions. View tests are minimal (mostly smoke tests). **Adequate but not comprehensive.**

---

## Dependency Health

### Dependencies (from package.json)

| Package | Version | Purpose |
|---------|---------|---------|
| react | ^19.3.1 | UI framework |
| react-dom | ^19.3.1 | DOM rendering |
| react-router-dom | ^7.18.3 | Routing |
| axios | ^1.21.1 | HTTP client |
| bootstrap | ^5 | CSS framework |
| @fortawesome/fontawesome-free | ^7.3.1 | Icons |
| dayjs | ^1.11.23 | Date formatting |
| js-cookie | ^3.0.8 | Cookie handling |
| jwt-decode | ^4.0.0 | JWT parsing |
| sweetalert2 | ^11.26.26 | Toast notifications |
| zustand | ^5.1.0 | State management |

**Assessment:** Dependencies are well-chosen and up-to-date. No obvious problematic packages. **Good.**

---

## Summary

| Aspect | Score | Notes |
|--------|-------|-------|
| Architecture | 78/100 | Clean separation, appropriate tools |
| State Management | 75/100 | Zustand is good, but reload pattern fragile |
| API Integration | 72/100 | Consistent error handling, lacks resilience |
| Authentication | 55/100 | Works but tokens not HttpOnly (CRITICAL) |
| Code Quality | 75/100 | Minor duplication, no major issues |
| Build Config | 68/100 | Minimal, could be optimized |
| Testing | 60/100 | Utility tests good, view tests minimal |
| Maintainability | 78/100 | Good structure, consistent patterns |
| **Overall Frontend** | **70/100** | Solid foundation, security issues need fixing |

---

## Frontend Findings Summary

| Severity | Finding | File | Issue |
|----------|---------|------|-------|
| CRITICAL | JWT tokens readable by JavaScript | `utils/auth.js` | XSS can steal tokens |
| HIGH | Vendor routes don't check vendor_id | `App.jsx` | Any logged-in user can access |
| MEDIUM | Reload pattern may have race conditions | `utils/useGet.js` | `version` closure issue |
| MEDIUM | No retry on failed token refresh | `utils/useAxios.js` | Requests fail after token expiry |
| LOW | Duplicate error handling code | Multiple files | Should be extracted to helper |
| LOW | No build optimizations | `vite.config.js` | Missing chunking, minification config |
| LOW | `hasShop` check compares null to 0 | `StoreHeader.jsx` | `vendor_id > 0` when `null > 0` is false but confusing |
