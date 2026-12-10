# StorePilot Website Audit — Executive Summary

**Date:** 8 December 2026  
**Auditor:** Senior Software Architect, Frontend Engineer, Backend Engineer, UI/UX Designer, QA Engineer, Security Specialist  
**Scope:** Complete technical, design, security, and performance audit of the StorePilot multi-vendor marketplace

---

## What Was Built

StorePilot is a **multi-vendor online marketplace** built with:

| Layer | Technology |
|-------|------------|
| Frontend | React 19 + Vite, React Router v7, Zustand, Bootstrap 5, FontAwesome 7 |
| Backend | Django 5.2.19, Django REST Framework, SimpleJWT |
| Database | PostgreSQL (production) / SQLite (development) |
| Payments | Stripe (cards), M-Pesa Safaricom Daraja API (mobile money) |
| SMS | Africa's Talking |
| Admin | Jazzmin (themed Django admin) |

### Feature Summary (from README and verified implementation)

| Feature | Status |
|---------|--------|
| User registration/login/logout | ✅ Implemented |
| JWT authentication with refresh tokens | ✅ Implemented |
| Password reset via email link | ✅ Implemented (printed to terminal in dev) |
| Product catalog with categories | ✅ Implemented |
| Product search | ✅ Implemented |
| Flash sales | ✅ Implemented |
| Shopping cart | ✅ Implemented |
| Order creation and checkout | ✅ Implemented |
| Stripe card payments | ✅ Implemented |
| M-Pesa mobile payments | ✅ Implemented |
| Vendor dashboard and analytics | ✅ Implemented |
| Vendor product management (CRUD) | ✅ Implemented |
| Vendor order management | ✅ Implemented |
| Vendor coupon management | ✅ Implemented |
| Vendor earnings and payouts | ✅ Implemented (UI only, no actual disbursement) |
| Customer order history | ✅ Implemented |
| Customer wishlist | ✅ Implemented |
| Customer notifications | ✅ Implemented |
| Product reviews | ✅ Implemented |
| Refund requests | ✅ Implemented |
| Contact form | ✅ Implemented |
| Public shop pages | ✅ Implemented |
| Admin panel (Jazzmin) | ✅ Implemented |
| Admin 2FA | ✅ Implemented |
| API documentation (Swagger) | ✅ Implemented |

---

## Overall Assessment

| Category | Score | Weight | Weighted |
|----------|-------|--------|----------|
| Functionality | 72/100 | 25% | 18.0 |
| UI/UX Design | 68/100 | 15% | 10.2 |
| Frontend Architecture | 70/100 | 15% | 10.5 |
| Backend Architecture | 78/100 | 15% | 11.7 |
| Database Design | 75/100 | 10% | 7.5 |
| Security | 58/100 | 10% | 5.8 |
| Performance | 70/100 | 5% | 3.5 |
| Testing | 55/100 | 5% | 2.75 |
| **OVERALL** | | | **69.95 ≈ 70/100** |

---

## Critical Issues Requiring Immediate Attention

### 1. JWT Tokens Not HttpOnly (CRITICAL - Security)
- **File:** `frontend/src/utils/auth.js` lines 11-14
- **Issue:** JWT access and refresh tokens stored in `js-cookie` without `httpOnly: true`
- **Impact:** XSS attacks can steal tokens, enabling full account takeover
- **Fix:** Server must set tokens as `HttpOnly`, `Secure` cookies; remove client-side token storage

### 2. hasShop Check Bug (MEDIUM - Functionality)
- **File:** `frontend/src/views/base/StoreHeader.jsx` line 32
- **Issue:** `hasShop = state.allUserData?.vendor_id > 0` — comparing potentially `null` with `> 0` yields incorrect results
- **Impact:** Vendors with `vendor_id = null` may not see vendor menu; users with `vendor_id = 0` incorrectly see vendor menu
- **Fix:** Should be `state.allUserData?.vendor_id > 0`

### 3. Cart ID Entropy (MEDIUM - Security)
- **File:** `frontend/src/utils/cartId.js`
- **Issue:** Cart IDs may have insufficient entropy for unguessability
- **Impact:** Users could potentially access other users' carts
- **Fix:** Verify cart_id is at least 32 characters with cryptographic randomness

### 4. No CSRF Protection on Cookie-Based Auth (MEDIUM - Security)
- **File:** `frontend/src/utils/auth.js`
- **Issue:** JWT tokens in cookies without CSRF tokens; Django CSRF middleware not configured for API usage
- **Impact:** CSRF attacks could be possible on state-changing operations
- **Fix:** Add CSRF token to requests or use `SameSite=Strict` cookies with double-submit pattern

### 5. Unverified Payment Bypass Risk (HIGH - Finance)
- **File:** `backend/store/payments.py` lines 59-67
- **Issue:** Stock decrement happens after payment confirmation but concurrent payments could succeed simultaneously
- **Impact:** Race condition could allow overselling
- **Fix:** Reserve stock when payment starts, not just when it completes

---

## What Works Well

1. **Clean Django Architecture** — Proper separation between store, vendor, customer, userauths apps
2. **Server-Side Price Calculation** — All prices computed server-side; frontend never trusted for amounts
3. **Comprehensive Input Validation** — DRF serializers validate all inputs thoroughly
4. **Flash Sale System** — Properly priced with time-based expiry
5. **Admin Security** — Rate limiting on login + TOTP 2FA is well-implemented
6. **Payment Reconciliation** — `reconcile_payments` command checks with Stripe/M-Pesa for payments started but not confirmed
7. **Review System** — Reviews require approval before appearing; vendor can reply
8. **Refund Flow** — Full request → decision → execution workflow
9. **Visual Design** — Consistent warm ochre/olive palette; custom CSS without Tailwind
10. **Responsive Layout** — Mobile-first with BottomNav, proper Bootstrap breakpoints

---

## Key Weaknesses

| # | Weakness | Severity | Effort to Fix |
|---|----------|----------|---------------|
| 1 | JWT tokens in non-HttpOnly cookies (XSS risk) | CRITICAL | Medium |
| 2 | Unverified shop verification | HIGH | Low |
| 3 | No live email service configured | HIGH | Low |
| 4 | 50-day refresh token lifetime | HIGH | Low |
| 5 | No stock reservation during payment | HIGH | Medium |
| 6 | DJANGO_SECRET_KEY not persistent | HIGH | Low |
| 7 | CORS origins not configured for production | HIGH | Low |
| 8 | Terms/Privacy/Returns pages are drafts | MEDIUM | Medium |
| 9 | No real SMS service configured | MEDIUM | Medium |
| 10 | Dollar exchange rate is hardcoded | MEDIUM | Low |

---

## Is StorePilot Ready for Real Users?

**NOT YET.** The codebase is substantial and well-structured, but:

**Must fix before launch:**
1. JWT token security (HttpOnly cookies)
2. Production CORS configuration
3. Real email service (reset links don't work)
4. Real SMS service (seller registration requires verification code)
5. DJANGO_SECRET_KEY must be permanent
6. Terms, Privacy, Returns pages must be finalized
7. Payment providers must be configured with live credentials

**The application is approximately 70% production-ready** from a functionality standpoint, but the critical security issues must be resolved before any real user traffic.

---

## Verdict by Question

| # | Question | Verdict |
|---|----------|---------|
| 1 | Is StorePilot technically well-built? | **Yes, mostly** — Good Django structure, proper separation of concerns |
| 2 | Is the website visually professional? | **Yes** — Consistent design language, good typography, cohesive palette |
| 3 | Does every page work as intended? | **Mostly** — Core features work; some edge cases unverified |
| 4 | Are frontend and backend properly integrated? | **Yes** — REST API, proper error handling, loading states |
| 5 | Is the database well designed? | **Yes** — Proper constraints, indexes, referential integrity |
| 6 | Is the application secure? | **No** — Critical JWT storage issue, needs CSRF, production config |
| 7 | Is it responsive across devices? | **Yes** — Mobile-first, breakpoints, BottomNav |
| 8 | Is it sufficiently performant? | **Likely yes** — Lazy loading, pagination, N+1 queries avoided |
| 9 | Is it ready for real users? | **No** — Security and operational issues must be fixed first |
| 10 | What are the five biggest weaknesses? | See "Key Weaknesses" above |
| 11 | What should be fixed immediately? | JWT security, email, SMS, CORS, secret key |
| 12 | What can safely wait? | Visual refinements, additional features |
| 13 | What would improve before public launch? | All security items, finalize legal pages, configure services |
