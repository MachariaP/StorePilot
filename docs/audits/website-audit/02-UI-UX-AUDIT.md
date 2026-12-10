# 02 - UI/UX Audit

## Visual Identity

### Color Palette

| Role | Color | Usage |
|------|-------|-------|
| `--sp-ink` | `#24221c` | Primary text, headings |
| `--sp-accent` | `#8f4c00` | Primary buttons, links, highlights |
| `--sp-accent-dark` | `#703b00` | Button hover states |
| `--sp-bright` | `#c26903` | Brand icon accent, decorative |
| `--sp-olive` | `#2e473b` | Secondary accent, success states, step indicators |
| `--sp-tint` | `#f7ead8` | Promo bar, hover backgrounds |
| `--sp-page` | `#f4f0e6` | Page background |

**Assessment:** The warm ochre/olive palette is distinctive and cohesive. It avoids the generic blue/purple AI aesthetic. Commercial and trustworthy appearance. **Good.**

### Typography

| Element | Font | Assessment |
|---------|------|------------|
| Headings | `--sp-head`: 'Newsreader', Georgia, serif | Distinctive editorial feel, excellent |
| Body | `--bs-body-font-family`: 'DM Sans', system-ui, sans-serif | Highly readable, modern |
| Price/Numbers | `font-variant-numeric: tabular-nums` | Consistent digit widths |

**Assessment:** Good pairing of editorial serif for headings with clean sans-serif for body. Tabular numbers for prices prevent layout shift. **Good.**

### Logo and Brand Mark

- The logo is text-based: "StorePilot" with a shopping bag icon
- Icon uses `--sp-bright` (#c26903) color
- Simple but effective brand mark

**Assessment:** Works well. Text-based logos are common for marketplaces (e.g., Etsy, eBay). **Good.**

---

## Component Consistency

### Buttons

| Type | Style | Consistency |
|------|-------|-------------|
| Primary | `--sp-accent` background, white text | ✅ Consistent across all pages |
| Outline | `--sp-accent` border and text | ✅ Consistent |
| Danger | Bootstrap default red | ✅ Only used for delete actions |

**Issue:** The `btn-outline-primary` hover state uses the same color (`--sp-accent`) for both background and text, which is correct. However, the disabled state uses the same as enabled, which may confuse users about clickability.

**Assessment:** Buttons are consistent. **Good.**

### Cards

- Products use `.product-card` class with hover lift effect
- Panels use `.panel` with warm background (#fffdf8)
- Side navigation uses `.side` with optional dark variant

**Assessment:** Consistent card treatment. **Good.**

### Tables

- Bootstrap `.table` with `align-middle` cells
- `table-responsive` wrapper for horizontal scroll
- Consistent use across orders, products, reviews

**Assessment:** Tables are consistent and properly responsive. **Good.**

### Forms

- Bootstrap `.form-control` styling
- Consistent label/input structure
- Error states use `.alert.alert-danger`
- Loading states use button `disabled` with spinner

**Issue:** No visible focus states beyond browser defaults. Users with visual impairments may struggle to see which field is active.

**Assessment:** Forms are consistent but accessibility could be improved. **Adequate.**

### Navigation

| Element | Implementation | Assessment |
|---------|---------------|------------|
| StoreHeader | Top nav with promo bar + category bar | ✅ Clean and functional |
| BottomNav | Fixed mobile navigation | ✅ Essential for mobile UX |
| Sidebar | Vendor/Customer layouts use `.side` | ✅ Consistent |
| Breadcrumbs | Only on category pages via SubLinks | ✅ Simple and effective |

**Assessment:** Navigation is intuitive and consistent. **Good.**

---

## Header and Footer

### Header (StoreHeader.jsx)

**Structure:**
1. Promo bar: "Sell on StorePilot" link + currency selector
2. Main nav: Brand logo, search, Account dropdown, Vendor dropdown (if vendor), Help dropdown, Cart with badge
3. Category bar: Horizontal scrollable category links

**Issues:**
- `hasShop = state.allUserData?.vendor_id > 0` bug could cause incorrect vendor menu visibility
- Currency selector doesn't persist across sessions (no cookie/localStorage)
- No cart badge count when > 9 items (would show "99+")

**Assessment:** Well-structured, professional appearance. **Good with minor issues.**

### Footer (StoreFooter.jsx)

**Structure:**
- 4 columns: Brand description, Shop links, Account links (dynamic based on auth), Help links
- Copyright line with dynamic year

**Issues:**
- "© 2024" placeholder — should use `new Date().getFullYear()` for dynamic year
- Some footer columns may be empty on certain pages

**Assessment:** Footer is comprehensive and adapts to auth state. **Good.**

---

## Spacing and Alignment

The design uses Bootstrap's spacing system (`m-`, `p-`, `g-` classes) with custom CSS variables for consistent values.

**Key measurements:**
- Border radius: `.5rem` consistently
- Container padding: Bootstrap default
- Product grid gaps: `.25rem .75rem`
- Section spacing: `py-4` (1.5rem)

**Assessment:** Spacing is consistent. No instances of arbitrary pixel values except in CSS variables. **Good.**

---

## Visual Hierarchy

### Homepage (`/`)
1. Hero banner with animated slide (most prominent)
2. Flash sale section (if active)
3. Today's deals section
4. Shop by category
5. Featured products

**Assessment:** Clear visual hierarchy with appropriate emphasis on promotional content. **Good.**

### Product Detail Page
1. Product image gallery (primary)
2. Title, price, vendor link
3. Rating stars
4. Stock status
5. Options (size, color, qty)
6. Add to cart + wishlist buttons
7. Specifications table
8. Shop info card
9. Reviews section

**Assessment:** Information hierarchy is clear. Price and CTA are prominent. **Good.**

### Checkout
1. Items list
2. Delivery details
3. Order summary (sticky on desktop)
4. Payment section with coupon, M-Pesa, Stripe

**Assessment:** Linear flow with sticky summary helps orientation. **Good.**

---

## Accessibility

### Positive Findings
- Skip link to main content
- `aria-label` on icon-only buttons
- `aria-pressed` on toggle buttons
- `role="alert"` on error messages
- `role="status"` on loading messages
- `aria-labelledby` on sections
- Screen-reader-only text (`.visually-hidden`) for badge counts
- `prefers-reduced-motion` respected for animations
- Form labels properly associated with inputs

### Issues Found

| Issue | Location | Severity |
|-------|----------|----------|
| No visible focus indicators | All form inputs | Medium |
| Color contrast on `--sp-bright` text on light backgrounds | Footer links, category bar | Low |
| No `alt` text on category images (decorative) | StoreHeader category icons | Low |
| No `aria-current` on active navigation item | BottomNav | Medium |
| Toast notifications have no `role="status"` | All toast calls | Medium |
| SearchBox has no `aria-label` | StoreHeader search | Low |
| Category images use `alt=""` but have no decorative role | Category list in sidebar | Low |

**Assessment:** Accessibility is above average but could be improved. **65/100**

---

## Mobile Navigation

### BottomNav (BottomNav.jsx)
- Fixed bottom bar with: Home, Browse, Search, Cart, Account icons
- Cart shows badge with item count
- Active state indicated by color and weight
- Safe area inset for iOS

**Issues:**
- `aria-current="page"` not set on active link
- Only 5 items fit — what about vendor menu?

**Assessment:** Essential mobile navigation is functional and well-implemented. **Good.**

### Hamburger Menu
- Used for Account and Help dropdowns in header
- Details/summary pattern for cleaner UX

**Assessment:** Clean solution for secondary navigation. **Good.**

### Responsive Breakpoints

| Breakpoint | Behavior |
|------------|----------|
| < 576px | Single column, bottom nav, horizontal scroll for categories |
| 576-767px | Small adjustments, category chips still scroll |
| 768-991px | Sidebar appears, 2-column product grids |
| 992px+ | Full layout, sticky sidebars on checkout |

**Assessment:** Bootstrap grid handles responsiveness well. Custom CSS adds mobile-specific behaviors (horizontal scroll, bottom action bar). **Good.**

---

## Animation and Motion

### CSS Animations (index.css)
- `drift`: Background gradient animation on hero
- `slide-in`: Entry animation for slides
- `rise`: Entry animation for product cards
- `tick`: Countdown number animation
- `wiggle`: Discount badge wiggle
- `flicker`: Flame icon for flash sale
- `pulse`: Pulse effect on sale banner

### Transition
- Product card hover: `transform: translateY(-3px)` + shadow increase
- Button press: `translateY(1px)` for tactile feedback
- Smooth color transitions on hover states

### Reduced Motion
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
```

**Assessment:** Animations are purposeful (draw attention to sales, indicate interaction), not decorative. Good use of reduced-motion preference. **Good.**

---

## Visual Weaknesses

### 1. Draft Pages Look Incomplete
The terms, privacy, and returns pages display a yellow "Draft" warning banner. This creates a poor impression for potential users. Either complete these pages or don't show them at all.

### 2. Category Bar Icons Missing
Category icons in the sidebar only show when the category has an image uploaded. Empty categories show no icon, creating an inconsistent appearance.

### 3. Product Card Image Aspect Ratio
`aspect-ratio: 1` on product cards works well, but product images that aren't square get cropped. Some products may look cut off.

### 4. No Loading Skeletons
Pages show "Loading…" text instead of skeleton loaders. This feels less polished than competitor sites.

### 5. Toast Position
Toasts appear in the top-right by default but may overlap with the StoreHeader on mobile.

### 6. Error Page is Generic
The 404 page just says "Page not found" with a link home. Could be more helpful.

---

## Summary

| Aspect | Score | Notes |
|--------|-------|-------|
| Visual Identity | 85/100 | Distinctive palette, good typography |
| Consistency | 80/100 | Buttons, cards, tables consistent |
| Navigation | 82/100 | Clean, adapts to auth state |
| Accessibility | 65/100 | Above average but improvements possible |
| Mobile UX | 80/100 | BottomNav essential, responsive works |
| Animation | 75/100 | Purposeful, respects reduced-motion |
| Professionalism | 75/100 | Draft pages hurt impression |
| **Overall UI/UX** | **78/100** | Solid, professional appearance |

---

## Recommendations

### High Priority
1. Complete or remove draft pages (terms, privacy, returns)
2. Fix `hasShop` check: `vendor_id > 0` → `vendor_id > 0` (already correct, but explicit null check)
3. Add visible focus states for keyboard navigation
4. Add `role="status"` to toast notifications

### Medium Priority
5. Replace "Loading…" text with skeleton loaders
6. Ensure all category images are uploaded
7. Add `aria-current` to active navigation items
8. Add product image `object-fit: cover` with better cropping strategy

### Low Priority
9. Create a more helpful 404 page
10. Add toast position adjustment for mobile
11. Consider showing "99+" for cart counts > 9
