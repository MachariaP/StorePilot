# Before launch

Work to finish before real customers or a buyer use StorePilot.

**Status:** `[ ]` not started, `[x]` implemented. When an item is done, tick it and add
`Implemented: <date>, <branch or commit>` under it.

## Security

- [ ] **Protect login tokens.** They sit in cookies that page scripts can read. Have the server set them as `HttpOnly`, `Secure` cookies and add CSRF protection.
- [x] **Rate-limit login and registration,** so passwords cannot be guessed without limit.
  Implemented: 2026-12-02, `fix/login-limits`
- [x] **Rate-limit password reset requests.**
  Implemented: 2026-12-02, `feat/password-reset-request`
- [ ] **Limit admin sign-in attempts** and consider a second factor; `/admin/` is not rate-limited.
- [x] **Share rate-limit counters between server processes** (a shared cache such as Redis) once hosted.
  Implemented: 2026-12-02, `feat/shared-limits-and-backups`
- [x] **Server-side logout.** Logging out only deletes cookies; blacklist the refresh token too.
  Implemented: 2026-12-02, `fix/server-logout`
- [ ] **Shorten the refresh token lifetime** from 50 days.
- [x] **Restrict or remove the public API docs** at the site root: off when hosted.
  Implemented: 2026-12-02, `feat/production-settings`
- [x] **Turn `DEBUG` off** and set `ALLOWED_HOSTS` from the environment.
  Implemented: 2026-12-02, `feat/production-settings`
- [ ] **Set a permanent `DJANGO_SECRET_KEY`** on the server; without one every restart logs everyone out.
- [ ] **Set `CORS_ALLOWED_ORIGINS`** and `VITE_API_URL` to the live addresses, over HTTPS.

## Hosting

- [x] **Use a production database:** PostgreSQL through `DATABASE_URL`.
  Implemented: 2026-12-02, `feat/postgres`
- [ ] **Turn on database backups** and practise a restore on the host (tests already run on PostgreSQL).
- [ ] **Check that the first GitHub test run is green** (Actions tab of the repository).
- [x] **Serve static and uploaded files:** WhiteNoise for static files, Amazon S3 for uploads once a bucket is set.
  Implemented: 2026-12-02, `feat/s3-media` and `feat/production-settings`
- [x] **Run under a production server** (Gunicorn), not `runserver`.
  Implemented: 2026-12-02, `feat/production-settings`
- [ ] **Upgrade Node.js** on the development machine to a supported LTS release (it has Node 20; Netlify is set to 22).

## Product

- [x] **Reduce stock when an order is paid;** nothing does yet, so the last item can be sold twice.
  Implemented: 2026-12-02, `fix/stock-and-cart`
- [ ] **Confirm how coupons affect tax.** Tax and the service fee are charged on the price before the discount; check with an accountant.
- [ ] **Decide who may review.** Any signed-in user can; limiting it to buyers of the product would cut fake reviews.
- [x] **Pay vendors.** Earnings are shown (goods and shipping less their coupons) but nothing pays them out; decide how, and who remits tax.
  Implemented: 2026-12-02, `feat/vendor-payouts`
- [x] **Let vendors mark orders as fulfilled;** only the admin can today.
  Implemented: 2026-12-02, `feat/delivery-status`
- [ ] **Never load demo data on the live site;** `seed_demo` and `seed_catalogue` refuse while debug is off.
- [ ] **Remove the test catalogue** (`python manage.py seed_catalogue --remove`) before real shoppers arrive; its
  pictures are loaded from another website.
- [ ] **Delete abandoned unpaid orders** after a while; they hold names, phone numbers and addresses.
- [x] **Add a Stripe webhook,** so a payment is recorded even if the buyer never returns to the site.
  Implemented: 2026-12-02, `feat/payment-reconciliation`
- [x] **Empty the cart after payment.**
  Implemented: 2026-12-02, `fix/stock-and-cart`
- [ ] **Confirm Stripe is available to your business** and charges in shillings; cards only for now.
- [ ] **Finish checkout.** Card payment through Stripe is built but untested against Stripe itself: add a test key, pay with card 4242 4242 4242 4242 and confirm the order shows as paid. PayPal was replaced by M-Pesa.
- [ ] **Choose a location service for production,** or drop the button: the free OpenStreetMap lookup has strict usage limits. Mention it in the privacy policy.
- [ ] **Decide the service fee** (default 10% of the subtotal, `SERVICE_FEE_PERCENT`) and tell buyers about it.
- [ ] **Enter correct tax rates** (for example Kenyan VAT; confirm the rate with an accountant). Countries without a rate pay no tax.
- [x] **Recalculate tax from the delivery address at checkout.**
  Implemented: 2026-12-02, `feat/create-order-api`
- [ ] **Limit how fast carts can be created,** and clear out abandoned ones.
- [x] **Choose the shop's currency:** Kenyan shillings, with a US dollar option.
  Implemented: 2026-12-02, `feat/currency-choice`
- [ ] **Keep the dollar rate current.** It is a fixed placeholder (129 KES per USD, `VITE_KES_PER_USD`); use a live rate before charging in dollars.
- [x] **Add M-Pesa payments** (instead of PayPal).
  Implemented: 2026-12-02, `feat/mpesa`
- [ ] **Test M-Pesa against Safaricom:** add sandbox keys to `.env` and pay once; then apply for live (Go Live) credentials.
- [x] **Record M-Pesa payments when the buyer leaves the page;** today they are confirmed only while checkout is open or when Pay is pressed again.
  Implemented: 2026-12-02, `feat/payment-reconciliation`
- [x] **Decide whether products of inactive vendors are shown.** New vendors start inactive, and their published products are currently public.
  Implemented: 2026-12-02, `feat/approved-shops-only`
- [x] **Paginate the product list** before the catalogue grows large.
  Implemented: 2026-12-02, `feat/browse-and-filters`
- [ ] **Add default pictures** `vendor.jpg`, `category.jpg` and `product.jpg` under `backend/media/`.
- [x] **Restrict uploaded file types and sizes** for vendor, shop and profile pictures.
  Implemented: 2026-12-02, `feat/product-create-api`
- [ ] **Delete picture files** when a product or picture is removed; the files stay on disk.
- [ ] **Limit request size at the web server** and delete replaced profile pictures.
- [ ] **Finish the brand:** a real logo, product and category photographs you have the right to use, and
  footer links to policy and contact pages. The layout and colours were redesigned on 2026-12-02.
- [ ] **Connect a real email service** so reset links and order emails reach people: set the SMTP settings in `.env`, `DEFAULT_FROM_EMAIL` and `FRONTEND_URL`. Today they are only printed in the server terminal.
- [ ] **Send email in the background and retry failures;** today a failed order email is only logged.
- [x] **Check the forgot password page against lecture 32,** whose video would not load at first.
  Implemented: 2026-12-02, `docs/lecture-32-checked`
- [ ] **Add the default profile picture** at `backend/media/default/default-user.jpg`, and make sure deployment includes it.
- [ ] **Confirm resale rights** with the course instructor in writing, and check the licenses of any templates and libraries.
- [ ] **Finish the terms, privacy and returns pages:** drafts are on the site, marked as not in force. Fill in
  every [bracket] in `frontend/src/views/info/pages.js`, have a lawyer review them, then remove `draft: true`.
- [ ] **Set `CONTACT_EMAIL`** (and real email settings) so the contact page works.
- [ ] **Confirm payment options for your market.** M-Pesa and Stripe cards are built.
- [ ] **Tell shop owners when they are approved,** and tell yourself when a shop is waiting; neither sends email yet.
- [ ] **Partial refunds** (one item or one shop in an order) are not supported; only whole orders.
- [ ] **Agree flash sales with shops;** the discount comes out of their earnings. Sorting and price filters use the
  normal price.

## Seller registration

- [ ] **Set up text messages:** an Africa’s Talking account, `SMS_USERNAME` and `SMS_API_KEY` (and a sender name),
  then send a real code. Without them sellers cannot register on a live site.
- [ ] **Verify existing shops:** shops made before this have no verified number.
- [ ] **Decide what else to check before approving a shop** (national ID, KRA PIN, business permit); a phone number alone
  does not prove who someone is.

## Admin sign-in

- [ ] **Give every staff account an authenticator key** on the server: `python manage.py admin_2fa you@example.com`,
  and add it to an authenticator app. A hosted admin refuses accounts without one.
