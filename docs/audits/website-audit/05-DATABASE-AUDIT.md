# 05 - Database Audit

## Database Configuration

### Development
- **Engine:** SQLite (`sqlite:///<BASE_DIR>/db.sqlite3`)
- **Connection:** `DATABASE_URL` not set

### Production
- **Engine:** PostgreSQL (via `dj_database_url`)
- **Connection:** Set via `DATABASE_URL` environment variable
- **Connection health checks:** Enabled
- **Connection max age:** 600 seconds

---

## Schema Analysis

### Tables and Relationships

```
User (userauths)
├── Profile (1:1)
├── Vendor (1:1, optional)
└── CartOrder (buyer, many)
    ├── CartOrderItem (many)
    │   ├── Product (FK, PROTECT)
    │   └── Vendor (FK, PROTECT)
    ├── RefundRequest (1:1, optional)
    └── Notification (many)

Vendor (vendor)
├── Product (many)
├── Coupon (many)
├── Payout (many)
└── Notification (many)

Category (store) [self-referential]
├── Product (many, nullable FK)

Product (store)
├── Gallery (many)
├── Specification (many)
├── Size (many)
├── Color (many)
├── Review (many)
├── Wishlist (many)
├── ProductFaq (many)
├── Cart (many)
├── FlashSale (M2M)
└── CartOrderItem (FK, PROTECT)

Cart (store)
├── Product (FK)
└── User (FK, nullable) ← guest carts have no user

Notification (store)
├── User (FK, nullable)
├── Vendor (FK, nullable)
├── CartOrder (FK, nullable)
└── CartOrderItem (FK, nullable)
```

---

## Model Field Analysis

### User (userauths)

| Field | Type | Constraints |
|-------|------|-------------|
| `username` | VARCHAR(100) | UNIQUE |
| `email` | EMAIL | UNIQUE |
| `full_name` | VARCHAR(100) | NULLABLE |
| `phone` | VARCHAR(100) | NULLABLE |
| USERNAME_FIELD | email | Login uses email |

**Assessment:** Clean user model. Email-based login is appropriate. **Good.**

### Profile (userauths)

| Field | Type | Constraints |
|-------|------|-------------|
| `user` | FK(User) | 1:1, ON DELETE CASCADE |
| `image` | FILE | NULLABLE, default='default/default-user.jpg' |
| `full_name` | VARCHAR(100) | NULLABLE |
| `about` | TEXT | NULLABLE |
| `gender` | VARCHAR(100) | NULLABLE |
| `country` | VARCHAR(100) | NULLABLE |
| `state` | VARCHAR(100) | NULLABLE |
| `city` | VARCHAR(100) | NULLABLE |
| `address` | VARCHAR(100) | NULLABLE |
| `pid` | ShortUUID | UNIQUE |

**Assessment:** Comprehensive profile. Signal auto-creates on user creation. **Good.**

### Vendor (vendor)

| Field | Type | Constraints |
|-------|------|-------------|
| `user` | FK(User) | 1:1, ON DELETE CASCADE |
| `image` | FILE | NULLABLE, default='vendor.jpg' |
| `name` | VARCHAR(100) | REQUIRED |
| `description` | TEXT | NULLABLE |
| `mobile` | VARCHAR(100) | NULLABLE |
| `active` | BOOLEAN | DEFAULT FALSE |
| `slug` | VARCHAR(500) | UNIQUE, auto-generated |
| `code` | ShortUUID | UNIQUE, auto-generated |
| `verified_phone` | VARCHAR(12) | UNIQUE, NULLABLE |

**Issue:** `verified_phone` is limited to 12 characters but Kenyan numbers with + prefix could be longer.

**Assessment:** Vendor model is comprehensive. **Good.**

### Payout (vendor)

| Field | Type | Constraints |
|-------|------|-------------|
| `vendor` | FK(Vendor) | ON DELETE PROTECT |
| `amount` | DECIMAL(12,2) | NOT NULLABLE, EDITABLE=FALSE |
| `status` | VARCHAR(10) | CHOICES: DUE, PAID |
| `reference` | VARCHAR(100) | NULLABLE |
| `paid_date` | DATETIME | NULLABLE, EDITABLE=FALSE |

**Assessment:** Simple, functional payout tracking. **Good.**

### Product (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `title` | VARCHAR(100) | REQUIRED |
| `image` | FILE | default='product.jpg' |
| `description` | TEXT | NULLABLE |
| `category` | FK(Category) | NULLABLE, ON DELETE SET NULL |
| `price` | DECIMAL(12,2) | DEFAULT 0.00 |
| `old_price` | DECIMAL(12,2) | DEFAULT 0.00 |
| `shipping_amount` | DECIMAL(12,2) | DEFAULT 0.00 |
| `stock_qty` | POSITIVE INTEGER | DEFAULT 1 |
| `in_stock` | BOOLEAN | EDITABLE=FALSE (computed) |
| `status` | VARCHAR(100) | CHOICES: DRAFT, DISABLED, IN_REVIEW, PUBLISHED |
| `featured` | BOOLEAN | DEFAULT FALSE |
| `views` | POSITIVE INTEGER | DEFAULT 0 |
| `rating` | DECIMAL(3,2) | EDITABLE=FALSE (computed) |
| `vendor` | FK(Vendor) | ON DELETE CASCADE |
| `pid` | ShortUUID | UNIQUE |
| `slug` | VARCHAR(500) | UNIQUE, auto-generated |
| `date` | DATETIME | auto_now_add |

**Assessment:** Well-designed with computed fields. `in_stock` is properly computed from `stock_qty`. **Good.**

### Cart (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `product` | FK(Product) | ON DELETE CASCADE |
| `user` | FK(User) | NULLABLE |
| `qty` | POSITIVE INTEGER | DEFAULT 0 |
| `price` | DECIMAL(12,2) | DEFAULT 0.00 |
| `country` | VARCHAR(100) | NULLABLE |
| `size` | VARCHAR(100) | NULLABLE |
| `color` | VARCHAR(100) | NULLABLE |
| `cart_id` | VARCHAR(1000) | INDEXED |
| UNIQUE CONSTRAINT | `(cart_id, product)` | One line per product per cart |

**Issue:** `qty` defaults to 0 — a cart line with qty=0 would be confusing.

**Assessment:** Model allows empty lines. The cart view should filter these. **Acceptable.**

### CartOrder (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `vendor` | M2M(Vendor) | BLANK allowed |
| `buyer` | FK(User) | NULLABLE (guest orders) |
| `payment_status` | VARCHAR(100) | CHOICES: PAID, PENDING, PROCESSING, CANCELLED, REFUNDED |
| `order_status` | VARCHAR(100) | CHOICES: PENDING, FULFILLED, CANCELLED |
| `cart_id` | VARCHAR(1000) | INDEXED |
| `stripe_session_id` | VARCHAR(1000) | NULLABLE |
| `mpesa_request_id` | VARCHAR(100) | NULLABLE |
| `payment_method` | VARCHAR(10) | CHOICES: STRIPE, MPESA |
| `initial_total` | DECIMAL(12,2) | Before coupons |
| `saved` | DECIMAL(12,2) | From coupons |
| `full_name`, `email`, `mobile`, `address`, `city`, `state`, `country` | Various | Delivery details |
| `oid` | ShortUUID | UNIQUE, auto-generated |

**Assessment:** Comprehensive order tracking. Guest checkout is supported via nullable buyer. **Good.**

### CartOrderItem (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `order` | FK(CartOrder) | ON DELETE CASCADE |
| `product` | FK(Product) | ON DELETE PROTECT |
| `vendor` | FK(Vendor) | ON DELETE PROTECT |
| `qty` | POSITIVE INTEGER | DEFAULT 0 |
| `color`, `size` | VARCHAR(100) | NULLABLE |
| `coupon` | M2M(Coupon) | BLANK |
| `payout` | FK(Payout) | NULLABLE, ON DELETE PROTECT |
| `recovered_in` | FK(Payout) | NULLABLE, ON DELETE PROTECT |
| `delivery_status` | VARCHAR(20) | CHOICES: PENDING, SHIPPED, DELIVERED |
| `courier`, `tracking_number` | VARCHAR(100) | NULLABLE |

**Assessment:** Well-structured with payout tracking for vendor earnings. **Good.**

### Coupon (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `vendor` | FK(Vendor) | ON DELETE CASCADE |
| `used_by` | M2M(User) | BLANK |
| `code` | VARCHAR(1000) | REQUIRED |
| `discount` | POSITIVE INTEGER | 1-100% |
| `expires` | DATE | NULLABLE |
| `max_uses` | POSITIVE INTEGER | NULLABLE |
| `active` | BOOLEAN | DEFAULT TRUE |
| UNIQUE CONSTRAINT | `(vendor, code)` | One code per vendor |

**Assessment:** Good coupon model with use limits and expiration. **Good.**

### Review (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `user` | FK(User) | NULLABLE, ON DELETE SET NULL |
| `product` | FK(Product) | ON DELETE CASCADE |
| `review` | TEXT | REQUIRED |
| `reply` | TEXT | NULLABLE (vendor reply) |
| `rating` | INTEGER | 1-5 |
| `active` | BOOLEAN | DEFAULT FALSE (needs approval) |

**Signal:** `update_product_rating` connected to post_save/post_delete of Review.

**Assessment:** Clean review model. **Good.**

### Wishlist (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `user` | FK(User) | ON DELETE CASCADE |
| `product` | FK(Product) | ON DELETE CASCADE |
| UNIQUE CONSTRAINT | `(user, product)` | One wish per product |

**Assessment:** Simple and correct. **Good.**

### Notification (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `user` | FK(User) | NULLABLE |
| `vendor` | FK(Vendor) | NULLABLE |
| `order` | FK(CartOrder) | NULLABLE, ON DELETE SET NULL |
| `order_item` | FK(CartOrderItem) | NULLABLE, ON DELETE SET NULL |
| `seen` | BOOLEAN | DEFAULT FALSE |

**Issue:** Notification can have user OR vendor, not both. This is by design but unusual.

**Assessment:** Acceptable for one-way notifications. **Adequate.**

### RefundRequest (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `order` | FK(CartOrder) | ON DELETE PROTECT |
| `reason` | TEXT | REQUIRED |
| `status` | VARCHAR(20) | CHOICES: REQUESTED, REFUNDED, REJECTED |
| `reference` | VARCHAR(100) | NULLABLE (M-Pesa/bank ref for manual refunds) |
| `response` | TEXT | NULLABLE (sent to buyer) |
| `decided` | DATETIME | NULLABLE, EDITABLE=FALSE |
| UNIQUE CONSTRAINT | `(order)` WHERE `status='requested'` | One open refund per order |

**Assessment:** Well-designed with proper status tracking. **Good.**

### FlashSale (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `title` | VARCHAR(100) | DEFAULT 'Flash sale' |
| `percent` | POSITIVE INTEGER | 1-90% |
| `starts`, `ends` | DATETIME | REQUIRED |
| `active` | BOOLEAN | DEFAULT TRUE |
| `products` | M2M(Product) | BLANK |
| UNIQUE CONSTRAINT | `(starts, ends)` | No overlapping sales per product |

**Validation:** `clean()` method ensures `ends > starts`.

**Assessment:** Good flash sale model with validation. **Good.**

### Category (store)

| Field | Type | Constraints |
|-------|------|-------------|
| `title` | VARCHAR(100) | REQUIRED |
| `parent` | FK(Category) | NULLABLE, self-referential |
| `image` | FILE | NULLABLE |
| `active` | BOOLEAN | DEFAULT TRUE |
| `slug` | VARCHAR(500) | UNIQUE, auto-generated |

**Validation:** `clean()` prevents circular parentage and limits depth to 3 levels.

**Assessment:** Excellent category model with recursive validation. **Good.**

---

## Indexes

### Explicit Indexes
- `Cart.cart_id` — for guest cart lookup
- `CartOrder.cart_id` — for order recovery
- `CartOrder.oid` — for guest order access
- `Product.on_sale()` — includes `status=published AND vendor__active=True`

### Missing Indexes (Potential)
- No explicit index on `CartOrder.buyer` — order lookups by user
- No explicit index on `CartOrderItem.vendor` — vendor order queries
- No index on `Review.product` — review lookups

**Assessment:** Most critical paths are indexed. **Good.**

---

## Constraints

| Constraint | Type | Tables |
|-------------|------|--------|
| UNIQUE | email | User |
| UNIQUE | username | User |
| UNIQUE | pid | Profile, Product, CartOrderItem |
| UNIQUE | slug | Category, Product, Vendor |
| UNIQUE | code | Vendor |
| UNIQUE | oid | CartOrder |
| UNIQUE | cart_id, product | Cart (one line per product) |
| UNIQUE | user, product | Wishlist |
| UNIQUE | vendor, code | Coupon |
| UNIQUE | order (WHERE status='requested') | RefundRequest |
| FK PROTECT | product | CartOrderItem, Review, Cart, Wishlist |
| FK PROTECT | vendor | CartOrderItem, Payout |
| FK CASCADE | user | Profile, Cart, Wishlist, Notification |
| FK SET_NULL | user | Review, Notification, Cart (nullable) |

**Assessment:** Comprehensive constraints maintain referential integrity. **Good.**

---

## Money Fields

All money fields use:
```python
DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
```

This allows amounts up to 999,999,999.99 — sufficient for any e-commerce scenario.

**Validation:** `MinValueValidator(Decimal('0.00'))` prevents negative values.

**Assessment:** Appropriate precision for Kenyan shilling prices. **Good.**

---

## Migration History

| Migration | Description |
|-----------|-------------|
| 0001_initial | Category, Product, Gallery, Specification, Size, Color |
| 0002 | Cart, CartOrder, CartOrderItem |
| 0003 | ProductFaq, Review, Wishlist, Notification, Coupon, Tax |
| 0004 | Product rating signal, notification FK changes |
| 0005 | Cart unique constraint (one line per product) |
| 0006 | Tax model |
| 0007 | CartOrder.cart_id field, new oid |
| 0008 | CartOrderItem coupon M2M |
| 0009 | CartOrder stripe_session_id |
| 0010 | CartOrder mpesa_request_id |
| 0011 | CartOrderItem delivery_status, courier, tracking |
| 0012 | CartOrder payment_method field |
| 0013 | CartOrderItem payout FK, recovered_in FK |
| 0014 | FlashSale model |
| 0015 | Coupon expires, max_uses |
| 0016 | Category parent (hierarchical) |

**Assessment:** Incremental migrations with clear purpose. No destructive operations. **Good.**

---

## Query Efficiency

### N+1 Prevention
```python
public_products().select_related('category', 'vendor').prefetch_related(
    'gallery', 'specifications', 'sizes', 'colors', 'reviews'
)
```
**Assessment:** Proper use of select_related/prefetch_related. **Good.**

### Aggregation Queries
```python
Category.objects.filter(active=True).annotate(product_count=Count('product', filter=on_sale))
```
**Assessment:** Efficient annotation for category product counts. **Good.**

### Avoided N+1
- Order details use `with_order_details()` which prefetches all relations
- Product lists use proper pagination (12 per page)

**Assessment:** No obvious N+1 issues in common queries. **Good.**

---

## Data Integrity Concerns

### 1. Cart Line with qty=0
Cart lines can exist with `qty=0` which is confusing. However, `price_line()` recalculates on every access, so this may not cause actual issues.

**Severity:** LOW

### 2. Guest Order Access via Unguessable OID
Guest orders use ShortUUID (22 chars, alphabet='abcdefg12345'). This is sufficiently unguessable.

**Severity:** LOW

### 3. No Unique Constraint on Product Title
Products don't require unique titles, only unique slugs. Multiple products could have "Blue Shirt" titles.

**Severity:** INFORMATIONAL (slug uniqueness is what matters for URLs)

### 4. Phone Number Length
`verified_phone` is VARCHAR(12) but Kenyan numbers with +254 prefix are 13 chars including the +.

**Severity:** LOW (can store without + prefix)

### 5. Category Hierarchy Depth
Max depth of 3 is validated, but the `depth()` method is recursive and could be slow for deep hierarchies.

**Severity:** LOW (max 3 levels enforced)

---

## Summary

| Aspect | Score | Notes |
|--------|-------|-------|
| Schema Design | 82/100 | Comprehensive, proper constraints |
| Data Types | 80/100 | Appropriate precision, money handling |
| Indexes | 78/100 | Most critical paths covered |
| Constraints | 85/100 | Excellent referential integrity |
| Migrations | 85/100 | Clean, incremental, non-destructive |
| Query Efficiency | 80/100 | Good use of select_related/prefetch |
| Integrity Concerns | 75/100 | Minor issues only |
| **Overall Database** | **80/100** | Well-designed for the application |

---

## Database Findings Summary

| Severity | Finding | Table | Issue |
|----------|---------|-------|-------|
| LOW | Cart lines can have qty=0 | Cart | Confusing but not breaking |
| INFORMATIONAL | No unique constraint on product title | Product | Slug uniqueness is sufficient |
| INFORMATIONAL | verified_phone length may be short | Vendor | +254 prefix not stored |
| INFORMATIONAL | Category depth recursion | Category | Max 3 levels, acceptable |
