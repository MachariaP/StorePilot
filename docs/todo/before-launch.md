# Before launch

Work to finish before real customers or a buyer use StorePilot.

**Status:** `[ ]` not started, `[x]` implemented. When an item is done, tick it and add
`Implemented: <date>, <branch or commit>` under it.

## Security

- [ ] **Protect login tokens.** They sit in cookies that page scripts can read. Have the server set them as `HttpOnly`, `Secure` cookies and add CSRF protection.
- [ ] **Rate-limit login and registration,** so passwords cannot be guessed without limit.
- [x] **Rate-limit password reset requests.**
  Implemented: 2026-12-02, `feat/password-reset-request`
- [ ] **Share rate-limit counters between server processes** (a shared cache such as Redis) once hosted.
- [ ] **Server-side logout.** Logging out only deletes cookies; blacklist the refresh token too.
- [ ] **Shorten the refresh token lifetime** from 50 days.
- [ ] **Restrict or remove the public API docs** at the site root.
- [ ] **Turn `DEBUG` off** and set `ALLOWED_HOSTS` from the environment.
- [ ] **Set a permanent `DJANGO_SECRET_KEY`** on the server; without one every restart logs everyone out.
- [ ] **Set `CORS_ALLOWED_ORIGINS`** and `VITE_API_URL` to the live addresses, over HTTPS.

## Hosting

- [ ] **Use a production database** (for example PostgreSQL) instead of SQLite, with backups.
- [ ] **Serve static and uploaded files** through a web server or storage service.
- [ ] **Run under a production server,** not `runserver`.
- [ ] **Upgrade Node.js** to a supported LTS release (the development machine has Node 20).

## Product

- [ ] **Choose the shop's currency;** prices are shown with `$`.
- [ ] **Decide whether products of inactive vendors are shown.** New vendors start inactive, and their published products are currently public.
- [ ] **Paginate the product list** before the catalogue grows large.
- [ ] **Add default pictures** `vendor.jpg`, `category.jpg` and `product.jpg` under `backend/media/`.
- [ ] **Restrict uploaded file types and sizes** before vendors can upload; the models accept any file.
- [ ] **Design the brand:** a logo, colours and real footer content. The current layout is plain Bootstrap.
- [ ] **Connect a real email service** so reset links reach users, and set `FRONTEND_URL`. Today they are only printed in the server terminal.
- [x] **Check the forgot password page against lecture 32,** whose video would not load at first.
  Implemented: 2026-12-02, `docs/lecture-32-checked`
- [ ] **Add the default profile picture** at `backend/media/default/default-user.jpg`, and make sure deployment includes it.
- [ ] **Confirm resale rights** with the course instructor in writing, and check the licenses of any templates and libraries.
- [ ] **Write your own terms of service and privacy policy.**
- [ ] **Confirm payment options for your market.** The course covers Stripe and PayPal; M-Pesa is not in its outline.
