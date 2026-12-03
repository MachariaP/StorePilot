# Changes from the course

Each entry: what the video does, what this repo does, and why.

## Lecture 7: Django Project Setup

| Video | StorePilot | Why |
|---|---|---|
| Django 4.2, DRF 3.14 | Django 5.2 LTS, current DRF (see `backend/requirements.txt`) | Django 4.2 no longer gets security updates |
| `SECRET_KEY` written in `settings.py` | Read from `DJANGO_SECRET_KEY`, random if unset | Keeps the key out of Git. Set it before deploying |
| Project created one folder too deep, then moved | `startproject backend .` | Same final layout |

## Lecture 8: Custom Django Admin (Jazzmin)

| Video | StorePilot | Why |
|---|---|---|
| Jazzmin 2.6.0 | Jazzmin 3.0.5 | Current release, installed for Django 5.2 |
| `dark_mode_theme` UI tweak | `default_theme_mode: 'dark'` | The old key is deprecated in Jazzmin 3 |
| Instructor's brand name and copyright | "StorePilot" | Own branding |
| Theme picked with the UI builder, builder left on | Values written in `settings.py`, builder off | Colours were read from video frames, so shades may differ slightly |
| Superuser with a sample password | Create your own: `python manage.py createsuperuser` | No shared password in the project |
| No test | `backend/api/tests.py` checks the themed admin loads | Catches breakage |

## Lecture 9: Static and Media Files

| Video | StorePilot | Why |
|---|---|---|
| `media/` folder created in the project | Same, but ignored by Git | User uploads do not belong in the repository |
| Collected-static folder name | `backend/staticfiles/` (ignored by Git) | The transcript is unclear on the exact name |
| `urls.py` serves media and static | Same | Works only with `DEBUG` on; handle before deployment |

## Local setup: `.env` file (not in the course so far)

`backend/.env` holds `DJANGO_SECRET_KEY`, loaded with python-dotenv and ignored by Git. `backend/.env.example` lists the variables.

## Lecture 10: What is React?

Theory only; no code changes.

## Lecture 11: React Project Setup

| Video | StorePilot | Why |
|---|---|---|
| Vite React template of the recording date | Current Vite template with React 19 | Current release; some later code may need small changes |
| `npm install --global yarn` | Yarn 1 run with `npx yarn@1` | No global install needed |
| React Router DOM pinned to an early 6.x release | Latest 6.x | Same API line, with fixes |
| Date library, `jwt-decode`, `js-cookie`, `axios`, `zustand` | `dayjs` and current releases of the rest | `jwt-decode` 4 uses `import { jwtDecode }` |

## Lecture 12: Custom User and Profile Model

No transcript appeared for this lecture, so the models were copied from video frames.

| Video | StorePilot | Why |
|---|---|---|
| Username copied from the part of the email before `@` | Same, with a number added if taken | Otherwise `jane@a.com` and `jane@b.com` crash on the second signup |
| `Profile.user` is a `ForeignKey` | `OneToOneField` | A user has exactly one profile |
| Short ID with a custom alphabet | Default `shortuuid` alphabet | The setting was only partly visible in the video |

`default/default-user.jpg` still has to be added under `backend/media/`.
**Existing local database:** delete `backend/db.sqlite3`, run `migrate`, then `createsuperuser` again.

## Lecture 13: Signals

| Video | StorePilot | Why |
|---|---|---|
| Two signal handlers: create the profile, then save it | One handler using `get_or_create` | Saving a user without a profile cannot crash |
| `user` changed to a `OneToOneField` after an error | Already one-to-one since lecture 12 | |

## Lecture 14: Configure Django Admin

| Video | StorePilot | Why |
|---|---|---|
| User admin built on `ModelAdmin` | Built on Django's `UserAdmin` | `ModelAdmin` would store passwords typed in the admin as plain text |
| Search and date filter | Search by name or email, filter by join date and status | |

## Lecture 15: User and Profile Serializers

| Video | StorePilot | Why |
|---|---|---|
| User serializer returns all fields | Only id, email, username, full name and phone | All fields would expose password hashes and permission flags |
| `to_representation` override to nest the user | Read-only nested `UserSerializer` | Same output, less code |

## Lecture 16: What is JWT?

Treated as theory from its title; no code changes.

## Lecture 17: Login Serializer

| Video | StorePilot | Why |
|---|---|---|
| `try`/`except` around the vendor ID | `getattr` with a default of 0 | Same result without hiding other errors |

## Lecture 18: Registration Serializer

| Video | StorePilot | Why |
|---|---|---|
| `create` splits the email into a username again | Left to the `User` model | One place, and it avoids duplicate usernames |

## Lecture 19: Login View

| Video | StorePilot | Why |
|---|---|---|
| JWT settings pasted from a snippet | Same values stated in the lecture: 5-minute access, 50-day refresh, rotation and blacklist | The rest are library defaults |
| Refresh endpoint mentioned for later | `api/v1/user/token/refresh/` added now | The frontend needs it to use rotation |

Before going live, add rate limiting to the login endpoint.

## Lecture 20: Register View

| Video | StorePilot | Why |
|---|---|---|
| Fixes username and password bugs in the serializer on camera | Not needed; handled since lecture 18 | |
| Logout handled by deleting tokens in the frontend | Same for now | A server-side logout that blacklists the refresh token is worth adding before launch |

## Lecture 21: API Documentation (drf-yasg)

| Video | StorePilot | Why |
|---|---|---|
| Placeholder terms URL, instructor's email and a BSD license in the API info | Left out | They would be false for this product; add your own |
| Docs open to everyone at the home page | Same | Restrict or remove before production |

## Lecture 22: Auth Store (Zustand)

| Video | StorePilot | Why |
|---|---|---|
| `simple-zustand-devtools` package | Zustand's built-in `devtools` middleware, development only | One less dependency |
| No frontend tests | Vitest added (`yarn test`) | Checks the logic before any screen exists |

## Lecture 23: Axios Client

| Video | StorePilot | Why |
|---|---|---|
| Backend address written in the file | `VITE_API_URL`, defaulting to the local server | Deploying needs no code change |

## Lecture 24: Authentication Functions

| Video | StorePilot | Why |
|---|---|---|
| Each caller refreshes tokens itself | Simultaneous callers share one refresh | Refresh tokens work once; parallel requests would fail |
| Restoring a session needs both cookies | A valid refresh cookie is enough | The access cookie expires sooner |
| Cookies marked secure | Also `SameSite=Strict` | Limits cross-site use |
| Refresh endpoint added here | Added in lecture 19 | |

Tokens are in cookies readable by JavaScript, as in the course. HttpOnly cookies set by the server would be safer before launch.
Success and error pop-ups come later in the course.

## Lecture 25: Authenticated Axios Client

| Video | StorePilot | Why |
|---|---|---|
| Tokens read once when the client is created | Read before every request | Avoids sending a stale token |
| New token read from `response.data.access` | `access` from the refreshed data | The video's path is empty at that point |

## Lecture 26: App Wrapper

| Video | StorePilot | Why |
|---|---|---|
| Blank screen while loading | A short "Loading…" message | Visible and read by screen readers |
| A failed restore leaves the app loading | The app opens logged out | An unreachable server must not freeze the page |

## Lecture 27: Private Routes

| Video | StorePilot | Why |
|---|---|---|
| Selects the `isLoggedIn` function itself | Calls it | A function is always truthy, so private pages would be open to everyone |

The wrapper and private route are connected to pages in Section 9.

## Section 8 follow-up: CORS

| Video | StorePilot | Why |
|---|---|---|
| Not covered in Section 8 | `django-cors-headers`, limited to the frontend addresses | Without it the browser blocks every call from React |

## Lecture 28: Login Page

| Video | StorePilot | Why |
|---|---|---|
| Errors shown in a browser alert | Shown on the page, announced to screen readers | Clearer and accessible |
| Inputs without labels | Labelled, required, with autofill hints | Accessibility |
| Redirect in a `useEffect` | `<Navigate>` when already logged in | Same result, less code |
| CORS opened to every website | Only the frontend addresses (already set up) | Safer |
| Older `package.json` pasted in, `simple-zustand-devtools` added | Current packages kept | They work together |
| Vite starter styles commented out | Starter files removed, minimal styles | Templates come in Section 11 |

## Lecture 29: Register Page

| Video | StorePilot | Why |
|---|---|---|
| A separate state value per field | One form object | Less repetition |
| Raw error data shown in an alert | Readable messages on the page | |
| Number input for the mobile number | Telephone input | Keeps leading zeros and `+` |

## Lecture 30: Logout and Landing Page

| Video | StorePilot | Why |
|---|---|---|
| Fixes a naming bug in `logout` on camera | Not present | |
| Placeholder page says "Home page" or "Dashboard" | Shows the StorePilot name, or the signed-in username | |

## Lecture 31: Password Reset Request

| Video | StorePilot | Why |
|---|---|---|
| `GET` with the email in the address, returning the user | `POST`, returning only a message | Keeps emails out of logs and exposes no account data |
| Says when an email does not exist | Same answer for every email | Stops people discovering who has an account |
| Six-character code stored in a new `otp` field, no expiry | Django's signed reset token: one hour, single use, nothing stored | A short code can be guessed |
| Link printed with `print` | Sent through Django email, printed in the terminal for now | A real email service only needs settings |
| No limit | 5 requests per hour per visitor | Prevents email flooding |

## Lecture 32: Forgot Password Page

The page was first built while the video would not load, then checked against it: no changes needed.

| Video | StorePilot | Why |
|---|---|---|
| Logs the response or error in the browser console (alerts added in lecture 34) | One on-page message for every email | Visible to users and reveals no accounts |
| Button with a click handler, email in a `GET` address | Form submission with `POST` | Works with the Enter key and matches the safer API |

## Lecture 33: Password Change API

| Video | StorePilot | Why |
|---|---|---|
| Checks the user ID and short code | Checks the signed token | Expires and works once |
| No password rules | Django's password rules | |
| Missing user answers with a server error (500) | Clear "invalid or expired" answer (400) | |
| Existing sessions stay signed in | All refresh tokens revoked | Locks out anyone using the old password |

## Lecture 34: New Password Page

| Video | StorePilot | Why |
|---|---|---|
| Form data with `otp` and `uidb64` | JSON with `uidb64` and `token` | Matches the safer API |
| Alerts | Messages on the page, and a note on the login page after success | |

## Lecture 35: Frontend Template

| Video | StorePilot | Why |
|---|---|---|
| Instructor's template files copied in | Own header and footer built with Bootstrap | The template files are not in this project, and their resale rights are unknown |
| Bootstrap and Font Awesome from CDN links | Installed as packages | Versioned, works offline, no third-party requests |
| Bootstrap scripts for the menu | A small React toggle | No second library controlling the page |
| Menu items from the template | Only links to pages that exist | No dead links |

## Lecture 36: Restyled Account Pages

| Video | StorePilot | Why |
|---|---|---|
| Page markup pasted from the template, per page | One shared card and submit button | Same look with less repetition |
| Alerts for errors and success | Bootstrap messages on the page | |
| Spinner icon that did not spin | Bootstrap spinner | |
| Mobile field as a number | Telephone input | |

## Lecture 37: Category, Product and Vendor Models

| Video | StorePilot | Why |
|---|---|---|
| Slug copied from the name, or typed by hand | Generated, with a number added when taken | Two products with one name would crash |
| `in_stock` set by hand for now | Follows `stock_qty` automatically | Cannot disagree with the quantity |
| Prices accept any number | Negative prices rejected | Protects orders later |
| Deleting a category (cascade mentioned, then null) | Product keeps existing with no category | Matches the stated intent |
| Plain admin registration | List columns, search and filters | Easier to manage |

Default pictures `vendor.jpg`, `category.jpg` and `product.jpg` still have to be added under `backend/media/`.

## Lecture 38: Gallery, Specification, Size and Colour Models

| Video | StorePilot | Why |
|---|---|---|
| Gallery ID must be changed by hand for each image | Generated and hidden | Nobody should have to type unique IDs |
| Four copied inline classes | One helper that builds them | Less repetition |

## Lecture 39: Cart, Order and Order Item Models

| Video | StorePilot | Why |
|---|---|---|
| Money fields repeated on each model | Shared `Amounts` base class | One definition |
| Order items deleted with their product or vendor | Deletion blocked while sales refer to them (disable instead) | Sales history must not vanish |
| Only the order's buyer kept when a user is deleted (stated) | Buyer cleared, order kept | Matches the stated intent |
| Extra admin setup left as an exercise | Columns, search, filters and order lines | |

## Lecture 40: FAQs, Reviews, Wishlists, Notifications and Coupons

| Video | StorePilot | Why |
|---|---|---|
| Product rating stored as a whole number | Two decimals | An average of 4 and 5 stays 4.5 |
| Rating recalculated when a review is saved | Also on delete, counting approved reviews only | Removed or unapproved reviews must not count |
| Reviews' default approval not clear in the lecture | Hidden until approved, like FAQs | Prevents spam appearing at once |
| Star value optional | Required, 1 to 5 | A review without a rating would skew the average |
| No limits on wishlists or coupons | One wish per product, one code per shop, discount 1–100% | |
| Address and cancelled-order models named in the intro | Not added | The lecture never builds them |
| Admin setup left as an exercise | All registered with columns and filters | |

## Lecture 41: Store Serializers

| Video | StorePilot | Why |
|---|---|---|
| `fields = "__all__"` with `depth = 3` | Every field listed, nesting written out | Depth follows vendors and orders into user accounts, exposing password hashes and emails |
| Depth switched by request method | No depth | Not needed |
| `gallery`, `color`, `specification`, `size` filled by model methods | Same names, read from the related records | Same output for the frontend, less code |
| Writable by default | Read-only for now | Prevents clients setting prices or statuses; input is added with each API |
| FAQ, review and coupon data in full | Asker emails, reviewer accounts and coupon users left out | Privacy |

Order data includes contact details: the views must only return it to the buyer or the vendors involved.

## Lecture 42: Category and Product Lists

| Video | StorePilot | Why |
|---|---|---|
| Lists every category and product | Only active categories and published products | Drafts must stay private |
| One database query per related item | Related data loaded together | The list stays fast as the shop grows |
| Explains `depth` | Nesting is explicit (lecture 41) | |

## Lecture 43: Product Detail

| Video | StorePilot | Why |
|---|---|---|
| `get_object` override with `Product.objects.get(slug=...)` | `lookup_field = 'slug'` | A missing slug gives "not found" instead of a server error |
| Any product can be opened | Published products only | Drafts must stay private |

## Lecture 44: Product List

| Video | StorePilot | Why |
|---|---|---|
| Instructor's template markup | Bootstrap cards | Templates are not in the project |
| Responses set straight into state | Loading, error and empty messages | Visitors see what is happening |
| Old price always struck through | Only when higher than the price | No false discounts |
| Category loop left as homework | Done, shown below the products | |
| Rating field made nullable to fix a crash | Not needed | The rating has a default and is calculated |
| Dashboard placeholder kept as a file | Removed; products are the home page | |
| Add-to-cart controls in the template | Added with the cart lectures | No buttons that do nothing |

## Lecture 45: Product Detail Page

| Video | StorePilot | Why |
|---|---|---|
| Separate state copies for gallery, specifications, sizes and colours | Read from the product | Nothing to keep in step |
| Specifications list and sizes left as homework | Done | |
| Size and colour buttons that do nothing yet | Shown as information until the cart lectures | |
| No handling for a missing product | "This product is not available" | |

## Currency choice (not in the course)

| Course | StorePilot | Why |
|---|---|---|
| US dollars only | Shillings by default; shoppers can switch to a dollar estimate. Prices are entered in KES | The shop is mainly for Kenya |

## Lecture 46: Cart API (part 1)

| Video | StorePilot | Why |
|---|---|---|
| Price and shipping sent by the browser | Taken from the product (or chosen size) on the server | Otherwise a buyer can set any price |
| User ID sent by the browser | Taken from the login token | Prevents acting as someone else |
| `GET` lists every cart | Only the cart named by `cart_id`, hiding other accounts' lines | Carts are private |
| No checks | Published product, enough stock, real size and colour | |

## Lecture 47: Tax and Cart Completion

| Video | StorePilot | Why |
|---|---|---|
| Tax = quantity × rate (0.16 per item, whatever the price) | Rate applied to the line's subtotal | The video's formula charges almost no tax |
| Service fee percentage written in the view | `SERVICE_FEE_PERCENT` setting, default 10 | A business decision, changeable without code |
| Two copies of the code, for new and existing lines | One path, and a database rule of one line per product per cart | No duplicates |
| Tax rate as any number | 0–100%, one per country | |

## Lecture 48: Size, Colour and Quantity

| Video | StorePilot | Why |
|---|---|---|
| Hidden inputs read with DOM queries on click | Radio buttons held in React state | Simpler, and works with keyboard and screen readers |
| "No size" / "no color" placeholders | Nothing selected until chosen | |
| Quantity unlimited | Limited to the stock; disabled when out of stock | |
| Price unchanged by size | Shows the size's own price | Matches what the cart charges |
| Add to cart button that logs to the console | Added with the cart request in Section 18 | No button that does nothing |

## Lecture 49: Shopper's Country

| Video | StorePilot | Why |
|---|---|---|
| Asks for location as soon as the page loads | Kenya by default, editable; location only on "Use my location" | No surprise permission prompts |
| Exact coordinates sent to OpenStreetMap | Rounded to about 10 km | Only the country is needed |
| Undefined country if refused | Message, and the shopper types it | |

## Lecture 50: Current User

No new code: the video decodes the refresh token to get the user ID. StorePilot already keeps the signed-in user in the auth store (`useAuthStore().user()`), and the cart API takes the account from the login token, so the browser never sends a user ID.

## Lecture 51: Cart ID

| Video | StorePilot | Why |
|---|---|---|
| 30 letters from `Math.random` | 40 characters from the browser's secure random generator | The ID is the key to a guest cart |
| Kept after logout | Replaced on logout | Shared devices do not keep someone else's cart |

## Lecture 52: Add to Cart

| Video | StorePilot | Why |
|---|---|---|
| Sends price, shipping and user ID | Sends only the product, choices, quantity, country and cart ID | The server decides prices and identity |
| Result logged to the console | Success or reason shown under the button | |
| A product with sizes or colours can be added without choosing | A choice is required, checked on the server | Orders need to say what to ship |
| Crashes fixed on camera (decimals, empty user) | Not present | |

## Lecture 53: Options on the Product List

| Video | StorePilot | Why |
|---|---|---|
| Shared page state keyed by product ID | Each card keeps its own choices | No mix-ups between products, much less code |
| Options always expanded | Folded under "Choose options" | Cards stay tidy |

## Lecture 54: Add to Cart from the List

| Video | StorePilot | Why |
|---|---|---|
| The add function copied into the list page | The same button component on both pages | One place to fix |
| Location looked up again | The saved delivery country | |

## Lecture 55: Alerts (SweetAlert2)

| Video | StorePilot | Why |
|---|---|---|
| Toast for 1.5 seconds | 2.5 seconds | Long enough to read |
| Alerts for success and errors | Toasts for success; errors stay next to the form or button | Errors should not vanish |
| Logout alert inside the logout function | Shown by the logout page | The function also runs when a session expires |

SweetAlert2 deliberately misbehaves for Russian-language visitors on Russian and Belarusian domains. Replace it if you or a buyer will target those markets.

## Lecture 56: Header Links by Login State

| Video | StorePilot | Why |
|---|---|---|
| Show links depending on login | Already done since lecture 35 | |
| Dashboard link to a page that does not exist | A small private dashboard page | No dead link; this is the first use of the private route |

## Lecture 57: Cart Page

| Video | StorePilot | Why |
|---|---|---|
| Template page with contact, shipping, coupon and checkout fields | Page and header link only; each part is added when it works | No fields or buttons that do nothing |

## Lecture 58: Cart List API

| Video | StorePilot | Why |
|---|---|---|
| New `cart-list/<cart_id>/<user_id>/` addresses | The existing `GET /api/v1/cart/?cart_id=` (lecture 46) | The user comes from the login token; a user ID in the address would let anyone read others' carts |

## Lecture 59: Cart Items

| Video | StorePilot | Why |
|---|---|---|
| Hides "No size" and "no color" placeholders | Size and colour shown only when set | |
| Blank page while loading or on failure | Loading, error and empty messages | |

## Lecture 60: Cart Totals API

| Video | StorePilot | Why |
|---|---|---|
| Loop with floating-point addition | The database sums exact decimals | No rounding errors with money |
| User ID in the address | From the login token | Carts stay private |

## Lecture 61: Cart Summary

| Video | StorePilot | Why |
|---|---|---|
| Totals fetched in a second state | Lines and totals fetched together | They cannot disagree on screen |

## Lecture 62: Editing Quantities

| Video | StorePilot | Why |
|---|---|---|
| One page-wide map of quantities, synced with an effect (caused an endless loop on camera) | Each line keeps its own quantity | Simpler, no loop |

## Lecture 63: Updating the Cart

| Video | StorePilot | Why |
|---|---|---|
| Price and shipping sent again from the page | Only choices and quantity sent | The server prices the line |
| Page needed a reload, then refetch added | Lines and totals refresh after saving | |

## Lecture 64: Delete Cart Item API

| Video | StorePilot | Why |
|---|---|---|
| Cart ID, line ID and user ID in the address | Line ID in the address, cart ID as a parameter, user from the token | A guessed user ID cannot delete someone's items |
| Missing items raise server errors | "Not found" | |

## Lecture 65: Removing Items in React

| Video | StorePilot | Why |
|---|---|---|
| Remove link with `#` | A button | It performs an action, not navigation |
| Failures only logged | Message on the line | |

## Lecture 66: Shipping Details

| Video | StorePilot | Why |
|---|---|---|
| Seven separate states and a `switch` | One object updated by field name | Much less code |
| "Proceed to checkout" logs to the console | Button disabled and labelled "coming soon" | Orders are built in the next section |
| Coupon box on the page | Added with the coupon section | |

## Lecture 67: Create Order API

| Video | StorePilot | Why |
|---|---|---|
| Totals copied from the cart | Every line priced again, with tax for the delivery country | Prices and stock may have changed |
| User ID in the request (`0` for guests) | From the login token | Nobody can order as someone else |
| A new order on every submit | The cart's unpaid order is updated | No pile of duplicates |
| Short order ID | 22 random characters | It will let a guest open their order |
| No checks | Empty cart, stock, availability and options checked | |
| Buyer missing at first (fixed on camera) | Set | |

## Lecture 68: Create Order in React

| Video | StorePilot | Why |
|---|---|---|
| Pop-up when a field is empty | The browser marks the missing or invalid field | Accessible, also checks the email |
| Response logged to the console | Order ID or the reason shown on the page | |

## Lecture 69: Checkout API

| Video | StorePilot | Why |
|---|---|---|
| Any order returned to anyone with its ID | A member's order only to that member | Orders hold names, phones and addresses |
| Unknown ID raises a server error | "Not found" | |

## Lecture 70: Checkout Page

| Video | StorePilot | Why |
|---|---|---|
| Instructor's checkout template, with coupon and payment buttons | Own page; coupon and payment arrive with their sections | No buttons that do nothing |
| Navigates to the checkout after ordering | Same | |

## Lecture 71: Order Details at Checkout

| Video | StorePilot | Why |
|---|---|---|
| Read-only input boxes | Plain text | Clearly not editable |
| Order lines added with a model method | Already in the order serializer | |
| Coupon box moved here | Added in the coupon section | |

## Lecture 72: Coupon API

| Video | StorePilot | Why |
|---|---|---|
| Any order changed by anyone with its ID, paid or not | Same access rule as checkout; unpaid orders only | A paid amount must not change |
| Percentage taken off the line total, then off both subtotal and total | Taken off the goods' subtotal; only the total drops, the amount is kept as "saved" | Shipping and fees are not discounted, and the rows still add up |
| Different coupons from one vendor stack | One coupon per order line | Codes cannot be combined into a near-free order |
| First coupon with the code | Each vendor's own coupon applies to its goods | Two vendors may use the same code |
| Inactive coupons accepted | Refused | |
| Unknown code or order crashes (changed to a message in lecture 73) | 400 with a message, or "not found" | |
| Unlimited attempts | 30 an hour per visitor | Codes cannot be guessed by trying many |

## Lecture 73: Applying a Coupon

| Video | StorePilot | Why |
|---|---|---|
| Form data posted from the page | Same two values as JSON, from a form | Enter applies the code too |
| Pop-up for every answer, errors included | Pop-up for applied or already applied; refusals stay beside the field | Matches the other forms, and the reason stays readable |
| Discount row hidden by comparing with `"0.00"` | Shown when the saving is above zero | |
| A second order fetch function | The page's existing fetch reloads | |
| Pressing "Proceed to checkout" again keeps old discounts apart from the new totals | The order is priced afresh and the coupon is entered again | Prices and lines may have changed |

## Lecture 74: Stripe Checkout API

| Video | StorePilot | Why |
|---|---|---|
| Secret key typed into the code (moved to the environment in lecture 75) | Read from `STRIPE_SECRET_KEY` from the start | A key must never be committed |
| Charged in US dollars | Charged in Kenyan shillings | The shop's currency; the dollar figure is only an estimate |
| `int(total) * 100` | `int(total * 100)` | The first drops the cents |
| Product named after the buyer | Named after the order | |
| Any order, paid or not | Same access rule as checkout; unpaid orders only | Nobody pays twice |
| Redirect to Stripe from the API | The API returns the address and React goes there | A form post cannot send the member's login token |
| Stripe's error text sent to the browser | Logged on the server; short message to the shopper | |
| Cancelling goes to a page that does not exist | Back to the order's checkout page | |
| Old payment pages stay payable | Closed before a new one, or before the order or coupons change | Nobody can pay an old, lower amount |

## Lecture 75: Environment Variables

| Video | StorePilot | Why |
|---|---|---|
| Adds the `environs` package | Keeps `python-dotenv`, already in use since setup | Same result, no second package |
| Publishable and secret keys | Secret key only | Stripe hosts the payment page, so the site never needs the publishable key |

## Lecture 76: Paying with Stripe in React

| Video | StorePilot | Why |
|---|---|---|
| A form posted straight to the API | A button that asks the API for the payment page, then goes there | Members stay recognised |
| Server address added as a second constant | The existing API client | |
| Pay button on every order | Only on unpaid orders; paid orders also lose the change link | |

## Lecture 77: Payment Verification API

| Video | StorePilot | Why |
|---|---|---|
| Any paid Stripe session marks any order paid | The session must be the order's latest, with its ID, amount and currency | A cheap payment cannot settle another or a larger order |
| Order looked up with no checks | Same access rule as checkout | |
| Checks for "processing", changed to "pending" on video in lecture 79 | Pending, from the start | New orders are pending |
| Message text compared by the page | A short status code plus a message | Rewording cannot break the page |
| Notifications and emails noted for later | Added with Section 26 | |

## Lecture 78: Payment Success Page

| Video | StorePilot | Why |
|---|---|---|
| Instructor's success template with a pop-up order summary | The checkout page's order view, shown on the page | One layout to maintain, nothing hidden |
| Thanks shown to anyone who opens the address | The heading follows the order's real status | |
| "We have sent the order details to your email" | Left out | No email is sent yet |
| View order, download invoice and go home buttons | Go home; invoices are not built yet | No buttons that do nothing |

## Lecture 79: Verifying the Payment in React

| Video | StorePilot | Why |
|---|---|---|
| Form data | JSON | |
| Order ID read before the order had loaded (fixed on camera) | Taken from the address | |
| A separate screen for each message | Paid shows the order; anything else shows the reason, "Check again" and a way back | The shopper is never stuck |
| "Already paid" shown differently from success | Both show the paid order | A reload should not look like a problem |

## Lecture 80: Notifications

| Video | StorePilot | Why |
|---|---|---|
| Notification function inside the views file | Its own module, called when an order is first marked paid | Reusable, and sent only once |
| Database error on a missing vendor, fixed on camera with a migration | The model already allows an empty user or vendor | |
| Notification model registered in the admin | Registered earlier | |

## Lecture 81: Order Emails

| Video | StorePilot | Why |
|---|---|---|
| `django-anymail` with Mailgun keys | Django's own email with SMTP settings in `.env` | Works with any provider, no new package |
| Message built but not sent at first (fixed on camera) | Sent | |
| Sent inside the payment request; a failure breaks it | Sent after the payment is saved; failures are logged | A mail problem cannot lose a payment |
| One vendor email per line, with the whole order | One per vendor, with only their items and the delivery details | Vendors do not see each other's sales |
| Instructor's email template | Own short HTML and text templates | |
| New email field on vendors considered | The vendor's account email | Which the video also settles on |
| Orders reset to pending in the admin to resend | Covered by tests | |

## Section 27: M-Pesa instead of PayPal (lectures 82 to 84)

| Video | StorePilot | Why |
|---|---|---|
| PayPal buttons, access token and verification | M-Pesa prompt to the buyer's phone (Safaricom Daraja STK push) | Chosen for the Kenyan market; PayPal is not built |
| | The server asks Safaricom for the result; its callback is ignored | Callbacks are unsigned, and no public server is needed to confirm |
| | Whole shillings, rounded up | M-Pesa takes no cents |
| | The order cannot change, and no second prompt or card page starts, while a prompt is waiting | Nobody pays twice or pays an old amount |
| | 10 prompts an hour per visitor | A phone cannot be flooded |
| | PayBill only | A Till number needs a different request type |

## Lecture 85: Review List API

| Video | StorePilot | Why |
|---|---|---|
| Every review of the product | Approved reviews only | Reviews are moderated in the admin before they count |
| Unknown product raises a server error | "Not found", also for unpublished products | |

## Lecture 86: Create Review API

| Video | StorePilot | Why |
|---|---|---|
| User ID sent by the page | Taken from the login token | Nobody can review in someone else's name |
| Guests can post | Signed-in users only | |
| Any rating or empty text | 1 to 5, text required | |
| Unlimited reviews per person | One per person per product | |
| Review live at once (filtering suggested as optional) | Waits for approval in the admin | Spam and abuse never appear unchecked |

## Lecture 87: Reviews on the Product Page

| Video | StorePilot | Why |
|---|---|---|
| `moment` for dates | `dayjs`, already installed | |
| Reviews requested before the product had loaded (fixed on camera) | The review list is shown only once the product is there | |
| Five separate conditions for the stars | Stars repeated by the rating, with a text label | |
| Profile serializer added on camera after an error | Name and picture only, in place since the serializers | |
| A default picture file added | A missing picture is hidden | The default file is still on the launch list |

## Lecture 88: Writing a Review in React

| Video | StorePilot | Why |
|---|---|---|
| Form shown to guests; sending fails | Guests see a link to log in | |
| Form data with the user ID | Rating and text only | The server knows who is signed in |
| Response logged; the list reloads at once | A thank-you saying it awaits approval, or the reason it was refused | Unapproved reviews are not listed |

## Lecture 89: Product Search API

| Video | StorePilot | Why |
|---|---|---|
| No search word raises a server error | An empty list | |
| Class named for creating too | Read-only | Searching changes nothing |

## Lecture 90: Search in React

| Video | StorePilot | Why |
|---|---|---|
| Value kept in state with change and click handlers | One small form read on submit | Less code, and Enter works |
| Search text pasted into the address | Encoded | `&` or `#` would cut the search short |
| Product list page copied and trimmed | Both pages share one product grid | No duplicated code |
| New results only after a reload (fixed on camera) | Results follow the address | |

## Lecture 91: Cart Count in the Header

| Video | StorePilot | Why |
|---|---|---|
| React context with a provider around the app | A small Zustand store, as the app already uses | No provider or prop wiring |
| The same fetch copied into each page | Refreshed after adding to the cart and whenever the cart page loads | One place covers every add button |
| Separate address when signed in, with the user ID | One request; the token says who is asking | |
| Not refreshed on log in or out | Refreshed | The number follows the account |

## Lecture 92: Customer Order APIs

| Video | StorePilot | Why |
|---|---|---|
| User ID in the address, open to anyone (to be locked "before going live") | Signed-in only; the user comes from the token | Anyone could read anyone's orders |

## Lecture 93: Account Area

| Video | StorePilot | Why |
|---|---|---|
| Instructor's template, sidebar copied into each page | One Bootstrap layout with a menu, shared by the account pages | One place to change |
| Each page wrapped separately for login | The whole `/customer` area requires login | A new page cannot be left open by mistake |
| Placeholder dashboard at `/dashboard` | Replaced by `/customer/account` | |

## Lecture 94: Profile API

| Video | StorePilot | Why |
|---|---|---|
| Any profile by user ID | Only your own, from the token | Profiles hold addresses and email |

## Lecture 95: Profile on the Account Page

| Video | StorePilot | Why |
|---|---|---|
| Profile fetched again in the sidebar and the page | Fetched once by the layout | |
| Login kept being lost; the app wrapper added on camera | Already wraps the app | |

## Lecture 96: Order List

| Video | StorePilot | Why |
|---|---|---|
| `moment` | `dayjs`, already installed | |
| Template table | Bootstrap table with an empty-list message | |

## Lecture 97: Order Statistics

| Video | StorePilot | Why |
|---|---|---|
| `reduce` into a count object | A filter per status, showing 0 when there are none | |

## Lecture 98: Order Detail

| Video | StorePilot | Why |
|---|---|---|
| New template with items, amounts and statuses | The checkout order view, plus the delivery status | One layout to maintain |

## Lecture 99: Wishlist API

| Video | StorePilot | Why |
|---|---|---|
| User ID in the address and body | From the token | |
| Unpublished products accepted | Published only | |
| Missing arguments error, fixed on camera | Not applicable | |

## Lecture 100: Wishlist Page

| Video | StorePilot | Why |
|---|---|---|
| Product card markup copied from the home page | The shared product grid | No duplicate code |

## Lecture 101: Adding to the Wishlist

| Video | StorePilot | Why |
|---|---|---|
| Form data with the user ID | Product ID only | |
| Heart button for everyone | Shown to signed-in shoppers | A guest has no wishlist |
| Add function copied into the wishlist page | One button component; the page reloads its list | |

## Lecture 102: Notification API

| Video | StorePilot | Why |
|---|---|---|
| User ID in the address | From the token; only your own | |
| Marking as read with a GET request | A POST | Merely loading a link should change nothing |
| Read ones listed at first (filtered in lecture 103) | Unread only | |

## Lecture 103: Notifications Page

| Video | StorePilot | Why |
|---|---|---|
| Pop-up after marking as read | The item leaves the list | |
| List crashed while loading, fixed on camera | Shown only once loaded | |

## Lecture 104: Profile Settings

| Video | StorePilot | Why |
|---|---|---|
| Any file accepted | Only real pictures under 2 MB (adds `Pillow`) | An uploaded script or huge file must not be served |
| The stored picture compared to decide whether to send it | Sent only when a new file is chosen | |
| Page reloaded after saving | The profile refreshes in place | |
| Email shown in a read-only box | Email and mobile shown as text | Neither is changed here |

## Lecture 105: Invoices

| Video | StorePilot | Why |
|---|---|---|
| Instructor's invoice template and stylesheet | A plain Bootstrap invoice that prints without the site menus | |
| No way to download | "Print or save as PDF" from the browser | No PDF library needed |

## Lecture 106: Vendor Dashboard

| Video | StorePilot | Why |
|---|---|---|
| Instructor's vendor template and routes added one by one | A login-only `/vendor` area with a shared menu; "My shop" in the header for shop owners | Sign-in also checked by every vendor API |

## Lecture 107: Vendor Statistics API

| Video | StorePilot | Why |
|---|---|---|
| Vendor ID in the address, open to anyone | The shop comes from the login; others are refused | Sales figures are private |
| Revenue is subtotal plus shipping | The same, less the vendor's own coupon discounts | Discounted money was never received |
| Orders counted through the order's vendor list | Counted through the shop's paid lines | |

## Lecture 108: Dashboard Figures

| Video | StorePilot | Why |
|---|---|---|
| Each figure fetched into its own state | One request, shared loading and error handling | |

## Lecture 109: Chart APIs

| Video | StorePilot | Why |
|---|---|---|
| Two function views with the vendor ID | One request for both series | |
| Grouped by month number | Grouped by year and month | Different years would be added together |
| All orders counted | Paid sales only | |

## Lecture 110: Charts

| Video | StorePilot | Why |
|---|---|---|
| Chart.js and its React wrapper | Plain HTML bars | No two new packages for two simple charts |

## Lecture 111: Vendor Products, Orders and Revenue APIs

| Video | StorePilot | Why |
|---|---|---|
| The whole order returned, including other shops' lines and the buyer's total | Only the shop's own lines and amounts, with delivery details | Vendors must not see each other's sales |
| Order found by database number | By order ID, among the shop's paid orders | |

## Lecture 112: Earnings, Product Filter and Review APIs

| Video | StorePilot | Why |
|---|---|---|
| A separate product filter endpoint | `?status=` on the product list | |
| "Monthly" revenue from one month ago | The last 30 days | Says what it counts |
| A review can be updated in full | Only the reply can be written | A shop must not change its own ratings or approve reviews |

## Lecture 113: Coupon APIs

| Video | StorePilot | Why |
|---|---|---|
| Vendor ID sent by the page | From the login; only your own coupons | Anyone could create or delete coupons for any shop |
| No checks on a new coupon | 1 to 100 percent, and no repeated code in a shop | |
| Separate statistics endpoint | The page counts the list it already has | Less code |

## Lecture 114: Vendor Notification APIs

| Video | StorePilot | Why |
|---|---|---|
| Separate unread, read and summary endpoints | One answer with the counts and the unread list | Less code |
| Marked as read with a GET request, any shop's | A POST, only your own | |

## Lecture 115: Shop APIs

| Video | StorePilot | Why |
|---|---|---|
| Any profile or shop updated by its database number | Only your own shop; the profile uses the account endpoint | Anyone could edit any shop |
| Every field writable | Approval status and address name are read-only; pictures are checked | A shop must not approve itself |

## Lecture 116: Vendor Products

| Video | StorePilot | Why |
|---|---|---|
| Filter buttons changing the address | A status menu | |
| Add, edit and delete buttons | Arrive with Section 33 | No buttons that do nothing |
| A new field added to order items on camera | Not needed | |

## Lecture 117: Vendor Orders

| Video | StorePilot | Why |
|---|---|---|
| Buyer's totals, tax and fee shown to the vendor | The shop's goods, shipping, discount and earnings | That is what concerns the shop |

## Lecture 118: Earnings Page

| Video | StorePilot | Why |
|---|---|---|
| Chart.js line chart | The same plain bars and a table | |

## Lecture 119: Vendor Reviews

| Video | StorePilot | Why |
|---|---|---|
| A separate page to reply to each review | Reply boxes in the list | Fewer clicks, less code |
| Replies not shown to shoppers yet | Shown under the review on the product page | |

## Lecture 120: Coupon Page

| Video | StorePilot | Why |
|---|---|---|
| Counts from the statistics endpoint | Counted from the list | |

## Lecture 121: Deleting Coupons

| Video | StorePilot | Why |
|---|---|---|
| Deleted on one click | Asks first | A slip cannot remove a coupon |

## Lecture 122: Creating Coupons

| Video | StorePilot | Why |
|---|---|---|
| A pop-up window with the form | The form above the list | |

## Lecture 123: Editing Coupons

| Video | StorePilot | Why |
|---|---|---|
| A second copy of the form | The same form for new and existing coupons | |

## Lecture 124: Vendor Notifications

| Video | StorePilot | Why |
|---|---|---|
| Order item fields read from the first array entry | The API sends the item name and quantity directly | |

## Lecture 125: Vendor Profile

| Video | StorePilot | Why |
|---|---|---|
| A second profile form with its own functions | The customer settings form | One form to maintain |

## Lecture 126: Shop Settings

| Video | StorePilot | Why |
|---|---|---|
| Second copy of the upload logic | A shared form-data helper | |

## Lecture 127: Public Shop Page

| Video | StorePilot | Why |
|---|---|---|
| Reached from a button in settings | Also linked from each product ("Sold by") | |

## Lecture 128: Product Form

| Video | StorePilot | Why |
|---|---|---|
| Dozens of separate handlers and states | One object for the fields, one change handler | Less code |
| Instructor's tabbed template | One plain form | |

## Lecture 129: Specifications, Colours, Sizes and Pictures

| Video | StorePilot | Why |
|---|---|---|
| Add and remove functions written for each list | One row component used three times | |
| Colour typed as text | A colour picker | |

## Lecture 130: Product Create API

| Video | StorePilot | Why |
|---|---|---|
| Field names like `specifications[0][title]` picked apart by hand | The lists arrive as JSON and are validated | Less code, and bad values are refused |
| Vendor ID in the request | The shop from the login | Nobody can add products to another shop |
| Any file as a picture | Real pictures under 2 MB, at most 8 extra | |
| Any status, for any shop | Publishing needs an approved shop; new products default to draft | Unchecked shops cannot put goods on sale |

## Lecture 131: Saving a New Product

| Video | StorePilot | Why |
|---|---|---|
| Every field appended by hand | One helper builds the form | |
| Errors logged in the console | The reason shown under the form | |

## Lecture 132: Editing Products

| Video | StorePilot | Why |
|---|---|---|
| A copy of the whole create page and view | The same form and serializer | One place to change |
| All lists and pictures deleted and added again on every edit | Lists replaced only when sent; pictures stay unless ticked for removal | Editing the title cannot lose the pictures |
| Product found by ID, with the vendor ID in the address | Only among your own products | |

## Lecture 133: Deleting Products

| Video | StorePilot | Why |
|---|---|---|
| Deleted on one click | Asks first | |
| Sold products deleted too | Refused, with the advice to disable them | Order records must survive |

## Lecture 134: Pushing to GitHub

| Video | StorePilot | Why |
|---|---|---|
| First push made in this lecture, static files removed later | The code has been on GitHub from the start, with ignored files kept out | |

## Lecture 135: Files on Amazon S3

| Video | StorePilot | Why |
|---|---|---|
| `boto3` with old storage settings | `django-storages`, switched on only when a bucket is named | Local development needs no AWS account |
| Public access unblocked completely; a user with full S3 access | A read-only public policy and a user limited to the one bucket | A leaked key cannot touch anything else |
| Static files on S3 too | Static files served by the app (lecture 136); S3 holds uploads | The video notes the website's own files are hosted elsewhere |

## Lecture 136: Hosting the API on Railway

| Video | StorePilot | Why |
|---|---|---|
| `ALLOWED_HOSTS` edited in code, `*` suggested | From the environment; Railway's domain added | |
| Debug and the API pages stay on | Off when hosted, and the app refuses to start without a secret key | Debug pages reveal code and settings |
| Static files deleted from Git and served from S3 | Served by WhiteNoise | |
| Gunicorn added after a failed deploy | Included, with migrations in the start command | |

## Lecture 137: Postgres

| Video | StorePilot | Why |
|---|---|---|
| Local server pointed at the hosted database | SQLite locally; `DATABASE_URL` only on the server | Experiments cannot damage live data |
| `psycopg2` | `psycopg` 3 | The current driver |

## Lecture 138: Hosting the Website on Netlify

| Video | StorePilot | Why |
|---|---|---|
| `dist` folder dragged into Netlify by hand | Built by Netlify from the repository | Every push can be published the same way |
| No redirect rule | All addresses served by the app | Reloading a page would show "not found" |
| Server address written into the code | `VITE_API_URL` set in Netlify | |

## Beyond the course: launch phase 1

| Change | Why |
|---|---|
| Payment reduces stock and removes the bought items from the cart; no payment starts for sold-out goods | Items could be sold twice |
| Stripe webhook, M-Pesa callback and a scheduled `reconcile_payments` check | A buyer who closes the page is still recorded as paid |
| Vendors mark their lines shipped or delivered with courier and tracking number; buyers see it and get an email | Orders stayed "pending" forever |
| Sign-in limited to 10 a minute and registration to 10 an hour per visitor | Passwords could be guessed without limit |
| Logging out cancels the refresh token on the server | A copied token stayed usable. An access token still lasts up to 5 minutes |
| A "page not found" page | Unknown addresses showed an empty page |

## Beyond the course: launch phase 2 (design)

StorePilot's own design with the same layout as the course demo, on Bootstrap, without the instructor's templates or new packages.

| Change | Why |
|---|---|
| One accent colour; header with Account and Vendor menus, Log in and Register buttons and a cart button; footer with columns that link only to real pages; own favicon | The site looked unfinished |
| Home page with a heading, clickable categories and featured products first; cards show shop, rating, percent off, a heart beside the cart button, which confirms "Added to cart" | Closer to the demo and easier to browse |
| Product page: pictures switch in place, rating and discount beside the title, details, seller and reviews in tabs | Closer to the demo |
| Dashboards: profile card with menu counts; dark vendor menu, coloured figures, line charts drawn in SVG, products/orders quick view, order counts, view buttons and sorting; picture previews | Closer to the demo, still without a chart library |

## Beyond the course: launch phase 3 (shop essentials)

| Change | Why |
|---|---|
| Category and all-products pages with sorting, price and stock filters, 12 a page; search also reads descriptions and categories | Shoppers could not narrow anything down |
| Only approved shops are shown and can sell; approve them from the admin list | Anyone allowed to open a shop must not sell before review |
| "Sell on StorePilot": signed-in users ask for a shop, which waits for approval | Only the admin could create shops |
| Password change in account settings; other devices are signed out | Only the forgotten-password link existed |
| About, Help, Contact, Terms, Privacy and Returns pages; policies shown as drafts with gaps for the owner | A shop needs them, but their wording must be yours |
| Page titles and descriptions, `robots.txt` and a sitemap | Search engines saw one untitled page |

## Beyond the course: launch phase 4 (getting ready to go live)

| Change | Why |
|---|---|
| `react-router-dom` upgraded from 6 to 7 | Closes four security advisories, one high |
| Tests, build, migration and security checks run on GitHub for every change to `main` and every pull request | Nothing ran automatically |
| A health address, logging, error emails to `ERROR_EMAIL`, and a crash screen on the website | Failures went unnoticed and could leave a blank page |
| Rate limits stored in the database when hosted; a backup script | Each process counted separately, and there was no way to copy the data |
| The API docs page no longer errors on private views, and test runs print only results | Real failures were buried in noise |
| `check_services` command | Shows whether payment, storage and email settings are accepted, before trying them as a shopper |

## Beyond the course: launch phase 5 (money operations)

| Change | Why |
|---|---|
| Refunds in the admin: back to the card through Stripe, or recorded when sent by hand; unshipped goods are restocked and everyone is emailed | Disputes had no process or record |
| Buyers ask to cancel or return a paid order from its page and see the outcome; refunded orders stay in their history | There was no way to ask |
| Payouts: delivered sales are totalled per shop in the admin, sent by hand and recorded; money for later refunds is taken back from the next payout | Vendors’ money had no way out and no record |
| A Payouts page for shops | They could not see what they were owed |
| A checklist for tax, live payment approval and daily money tasks | Those need the owner |
| Marketplace layout in the style of large Kenyan shops: orange accent, wide search, category bar, banner, deals strip and compact cards; sizes and colours are chosen on the product page | Asked for after phase 5; StorePilot keeps its own name and mark |
| `seed_catalogue`: 100 test products with small pictures linked from StockSnap (CC0), removable in one command | Asked for, to try the shop with a full catalogue |
| Flash sales set in the admin: prices drop while the sale runs, are what the cart charges, and return when it ends | A countdown must describe a real offer |
| Animated offers banner (sale, best discounts, the shop), a flash sale strip with a live countdown, "Hot" and "Only N left" labels from real figures, and entrance animations that stop for reduced-motion settings | A livelier shop front, without invented urgency |

## Furniture, office and home equipment categories

| Video | StorePilot | Why |
|---|---|---|
| Not in the course: Furniture (with four Diplomat safes), Office Equipment and Home Equipment test categories, 10 products each | Asked for |
| Safe pictures are drawn by `seed_catalogue`; the other new pictures are CC0 StockSnap photos and some are only loose stand-ins | No usable free photo of a safe was found |
| `seed_catalogue` adds only the categories not yet loaded | New categories reach an existing catalogue without reloading it |

## Separate seller registration with a verified phone and Shop ID

| Video | StorePilot | Why |
|---|---|---|
| Not in the course: sellers register at `/sell`, separately from buyers at `/register`. A 6 digit code is texted to their phone, then they create the account and the shop in one form | Asked for |
| Each shop gets a permanent random Shop ID (`SP-XXXXXX`), shown on its page and searchable in the admin; shop names must be unique | To trace shops in case of fraud and stop look-alike names |
| One shop per verified number. Vendors can edit their shop later but not the ID or verified number (staff can change the number) | Keeps the trail intact |
| Texts go through Africa’s Talking; without keys a development server prints the code in its terminal. Codes last 10 minutes, allow 5 tries, and are limited to 5 a day per number | Costs and guessing |

## Audit fixes: stale orders, admin sign-in, coupon limits, paged lists

| Video | StorePilot | Why |
|---|---|---|
| Starting a payment is refused if the shop, product, options, price, shipping, stock or coupon changed since the order was placed; a Stripe page expires after 31 minutes | An old order could be paid at an old price from a suspended shop |
| Admin sign-in is limited to 10 tries an hour; a staff account with an authenticator app must give its code, and a hosted site requires one (`manage.py admin_2fa <email>`) | The admin controls money and approvals |
| Coupons have an optional last day and use limit, and each buyer (account or email) can use one once | Codes never ran out |
| Product, search and shop lists always come 12 at a time, with page buttons | Lists grew without end |

## Design from Stitch and a Jumia-style menu

| Video | StorePilot | Why |
|---|---|---|
| Ochre and olive colours on cream, Newsreader headings and DM Sans text, loaded from Google Fonts | Chosen from the Stitch project. Buttons use a darker ochre than the design so white text stays readable |
| Header like Jumia’s: thin top bar, wide rounded search, Account, Vendor and Help menus, cart; category row with icons | Asked for; StorePilot keeps its own name and colours |
| Phones get a bottom bar (home, shop, search, cart, account), and a fixed price bar on product, cart and checkout pages | Chosen from Stitch |
| Product page: pictures with a thumbnail row, specification table, seller box and reviews in place of tabs | Chosen from Stitch |
| Cart and checkout are numbered steps with the total kept on screen; M-Pesa shows a waiting screen with a countdown, then check again or change number | Chosen from Stitch, without its drawing of a PIN box |
| Categories with their pictures and product counts on the home and category pages | Counts chosen from Stitch; text-only chips were replaced because the pictures looked better |

## Sub-categories and a hover menu, as on Jumia

| Video | StorePilot | Why |
|---|---|---|
| Not in the course: categories can hold sub-categories (three levels); a category shows everything inside it, and shops can file products at any level | Needed for the menu |
| Pointing at a category in the top row opens a panel of headings and links; the row is roomier, with arrows instead of a scrollbar. From the keyboard, press Down to enter the panel | Asked for, modelled on Jumia |
| `seed_catalogue` makes test sub-categories and files the test products into them | So the menu can be tried |

## Prepared for bizpo.co.ke

| Video | StorePilot | Why |
|---|---|---|
| The website builds for `https://api.bizpo.co.ke`, to be served at `shop.bizpo.co.ke` on Cloudflare Pages instead of Netlify | The owner's domain; its DNS is already at Cloudflare |
| Security headers, including a content security policy, are sent with every page | The audit found none |

## Cloudflare R2 for uploaded files

| Video | StorePilot | Why |
|---|---|---|
| Uploaded files go to Amazon S3 | Cloudflare R2, served from `media.bizpo.co.ke`; S3 still works | Asked for: keeps files with the domain |
