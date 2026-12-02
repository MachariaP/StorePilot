# Site audit: what stands between StorePilot and a commercial launch

Audit date: 2026-12-02. Day-to-day tracking stays in [before-launch.md](before-launch.md),
[setup-and-testing.md](setup-and-testing.md) and [../deployment.md](../deployment.md).

## Verdict

**Not ready for real customers.** The course's features work in tests, and access rules are
stricter than the video's. But payments have never run against a real service, selling does not
update stock or the cart, vendors cannot join or fulfil orders, nothing is online, and the design
is plain Bootstrap.

## How this was checked

| Check | Result |
|---|---|
| Backend tests (89), frontend tests (71), website build | Pass |
| Code search for common launch gaps | Findings below |
| `yarn audit` of website dependencies | `react-router` 6: 1 high, 3 moderate advisories; fixed only in 7.18.3 or later (major upgrade) |
| Python dependency vulnerabilities | **Not checked** (no audit tool installed) |
| Browser: home, product page, unknown address, phone width | Viewed. Signed-in pages were checked earlier with temporary accounts |
| Course "Full project demo" | Sampled about ten moments of the video and parts of its transcript, not the whole hour |
| Real Stripe, M-Pesa, email, S3, hosting; load testing; screen reader testing | **Not tested** |

> **Phase 1 done on 2026-12-02:** sections 1.1, 1.2, 1.3 and 1.6, login limits and server logout (2.1, 2.3)
> and the "page not found" page. The webhook and scheduled check still need setting up once hosted, and
> stock is not reserved while a payment is in progress.

## 1. Blockers: money and orders

> **Phase 5 built on 2026-12-02:** cancellation requests, whole-order refunds and vendor payouts (1.5, 1.7).
> Still yours: tax and fees (1.8), the dollar rate (1.9) and live approval, in
> [going-live-payments.md](going-live-payments.md).

| # | Missing | What goes wrong |
|---|---|---|
| 1 | Stock is not reduced after payment | The last item can be sold again and again |
| 2 | Cart is not emptied after payment | Buyers can pay for the same things twice |
| 3 | No Stripe webhook or M-Pesa reconciliation | A buyer pays, closes the page, and the order stays unpaid |
| 4 | Stripe, M-Pesa and email never tried for real | Unknown failures at the first sale |
| 5 | No refunds, cancellations or returns | Disputes must be handled by hand, with no record |
| 6 | Vendors cannot mark orders shipped or delivered; no tracking | Buyers see "pending" forever |
| 7 | No vendor payouts or commission record | You hold vendors' money with no way to settle it |
| 8 | Tax rates, tax on discounts and service fee undecided | Wrong charges; ask an accountant |
| 9 | Dollar prices use a fixed placeholder rate | Misleading estimates |

## 2. Blockers: security and privacy

| # | Missing |
|---|---|
| 1 | Login and registration are not rate-limited, so passwords can be guessed |
| 2 | Login tokens sit in cookies page scripts can read; refresh tokens last 50 days |
| 3 | Logging out does not cancel the token on the server |
| 4 | No email verification; anyone can register with someone else's address |
| 5 | No limit on cart creation; abandoned unpaid orders keep personal details |
| 6 | Rate limits are per server process (needs a shared cache) |
| 7 | `react-router` advisories (see above) |
| 8 | No account deletion or data export; check your duties under Kenya's Data Protection Act, including registration |

## 3. Blockers: legal and business

- Written confirmation that you may sell code built from the course, and licence checks for any course templates.
- Terms of service, privacy policy, returns and delivery policy, vendor agreement, contact details.
- Live payment accounts (M-Pesa Go Live, Stripe availability for your business).
- A domain name and a business email address.

## 4. Blockers: running it

> **Phase 4 code done on 2026-12-02:** automatic tests on GitHub, health check, logging and error emails,
> crash screen, shared rate limits, a backup script (restore tried on a temporary local Postgres),
> `check_services`, and the router advisories closed. Still open, needing your accounts and keys: hosting,
> backups switched on, an uptime monitor, and real payment and email tests. Email retries are not built.

- Not hosted: GitHub is done; S3, Railway, Postgres and Netlify are not.
- No database backups or tested restore.
- No error monitoring, uptime alerts or log configuration.
- No automated tests on each push (no CI).
- Email is sent during the payment request and never retried.

## 5. Why it does not look like the video

> **Phase 2 done on 2026-12-02:** own design with the demo's layout. Still open: real product photography,
> the instructor-style emails, and policy and contact links in the footer (phase 3).

The video uses the instructor's ready-made templates. StorePilot deliberately used plain Bootstrap
pages ("Instructor's template" rows in [../CHANGES.md](../CHANGES.md)).

| Area | Course demo | StorePilot now |
|---|---|---|
| Header | Account and Vendor drop-down menus, button-style Login and Register, red cart button | Plain links; long menus move to side lists |
| Footer | Social icons and columns: About, Useful links, Products, Support | One copyright line |
| Home | Centred "Featured Products" and categories, real photos | "Products" list; categories at the very bottom and not clickable |
| Product card | Vendor name, add-to-cart and heart side by side | Category, "Choose options", add to cart; heart only when signed in |
| Product page | Star rating and review count, percent off, picture thumbnails, tabbed details | No rating or percent off at the top; extra pictures open in a new tab; sections stacked |
| Cart button | Changes to "Added to cart" | Pop-up only |
| Checkout | Two columns with read-only address boxes, coupon beside totals, PayPal and card buttons | Single order view; M-Pesa and Stripe |
| Customer area | Profile card with picture and edit link, menu with count badges | Plain menu, no counts |
| Vendor area | Dark sidebar, large coloured figure cards, line charts | Light list, bordered cards, plain bars |
| Vendor tables | View, edit and delete buttons, order count per product, quick switch between products and orders on the dashboard | Edit and delete; no counts; separate pages |
| Vendor products | Filter button including "latest" | Status filter only |
| Polish | Loading animation, picture preview before upload | "Loading…" text, file name only |
| Emails | Instructor's designed templates | Simple own templates |
| Pictures | Real product photography | Demo data uses coloured squares |

Two ways to close the gap:

1. **Your own design, same layout (recommended).** Safe to sell; takes design work.
2. **The course's template files** (Section 2 download). Closest match and quickest, but get written
   permission and check each template's licence first.

## 6. Expected of a commercial shop, missing in both or only here

> **Phase 3 done on 2026-12-02:** category pages, filters, sorting and paging; vendor sign-up with approval;
> password change; help, contact and draft policy pages; "page not found"; titles, descriptions, `robots.txt`
> and sitemap. Still open: the rest of this table.

| Area | Missing |
|---|---|
| Finding products | Category pages, filters, sorting, pagination; search matches titles only |
| Buying | Guest order lookup by email, saved addresses, delivery options and zones |
| Accounts | Change password while signed in, change email or phone |
| Vendors | Sign-up and approval flow (only the admin can create a shop); unapproved shops' old products still show |
| Trust | Product questions (the data exists, no pages), "verified buyer" reviews, review pagination |
| Support | Contact page, help or FAQ pages |
| Site basics | No "page not found" (unknown addresses show an empty page), no crash screen |
| Search engines and sharing | No description or social preview tags, sitemap or `robots.txt`; pages are built in the browser; every tab is titled "StorePilot" |
| Brand | Logo, colours, favicon of your own |
| Marketing | Analytics (with consent), newsletter |
| Admin | No overview of platform sales and commission; the admin lists records only |
| Housekeeping | Replaced or deleted pictures stay on disk; API docs generation errors on the cart totals view; Node 20 locally |

Different on purpose: PayPal is replaced by M-Pesa.

## 7. Suggested order of work

| Phase | Contents | Size |
|---|---|---|
| 1. Safe selling | Sections 1.1–1.3 and 1.6, login limits, server logout, "page not found" | Medium |
| 2. Look and feel | Header, footer, home, product page and cards, dashboards, real photos | Large |
| 3. Shop essentials | Categories and filters, vendor sign-up, password change, policy and contact pages, search-engine tags | Large |
| 4. Go live on test keys | Hosting, backups, monitoring, CI, real payment and email tests | Medium |
| 5. Money operations | Refunds, payouts, tax confirmation, live payment approval | Large |

Do not take real money before phases 1, 4 and 5 and the legal items are done.
