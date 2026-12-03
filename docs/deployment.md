# Putting StorePilot online at bizpo.co.ke

| Part | Address | Host |
|---|---|---|
| The site already there | `bizpo.co.ke`, `www.bizpo.co.ke` | **Leave as it is** |
| Shop website | `shop.bizpo.co.ke` | Cloudflare Workers, static files (the domain's DNS is already there) |
| API and admin | `api.bizpo.co.ke` | Railway |
| Database | private | Railway PostgreSQL |
| Uploaded pictures | `media.bizpo.co.ke` | Cloudflare R2 |

**Nothing here has been done yet.** Each service needs your own account and may charge you; check current
prices first. Screens and button names change, so follow what each service shows. Work through in order.

Never commit `.env` files or paste keys into chats. Enter them in each service's settings page.

**Protect the existing site and email:** do not edit the records for `bizpo.co.ke` and `www`, the mail (MX)
records or the existing text (TXT) records, and do not change settings that apply to the whole domain in
Cloudflare (such as the SSL mode) for the shop's sake.

## 1. GitHub

The code is already on GitHub. `.env`, the database, uploaded files and dependencies are ignored by Git.

- [ ] Decide whether the repository stays private. It should, if you plan to sell the code.

## 2. Cloudflare R2 for uploaded files

Railway's disk is wiped on every deploy, so uploaded pictures need a bucket.

- [ ] In Cloudflare, open **R2** and create a bucket named `storepilot-media`. R2 may ask for a payment method.
- [ ] In the bucket's settings add the **custom domain** `media.bizpo.co.ke`. Everything in the bucket can then
  be viewed by anyone, so keep only public pictures in it. Leave the `r2.dev` address off.
- [ ] Create an R2 **API token** with **Object Read & Write**, limited to this bucket only. Copy its two keys
  straight into Railway; the secret is shown once.
- [ ] Railway variables: `AWS_STORAGE_BUCKET_NAME=storepilot-media`,
  `AWS_S3_ENDPOINT_URL=https://ACCOUNT_ID.r2.cloudflarestorage.com` (shown on the R2 pages),
  `AWS_S3_CUSTOM_DOMAIN=media.bizpo.co.ke`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`.
- [ ] Upload the default pictures (`default/default-user.jpg`, `vendor.jpg`, `category.jpg`, `product.jpg`) to the bucket.

Amazon S3 works too: leave the two `AWS_S3_ENDPOINT_URL` and `AWS_S3_CUSTOM_DOMAIN` settings unset and set
`AWS_S3_REGION_NAME`; the bucket policy must allow public reading only.

## 3. Railway: the API

- [ ] Create a project from the GitHub repository and set the service's **root directory** to `backend`. `backend/Procfile` starts it (migrations, static files, then Gunicorn).
- [ ] Add the custom domain `api.bizpo.co.ke`. In Cloudflare DNS add exactly the records Railway shows, with the
  proxy **off** ("DNS only"). Wait until Railway says the certificate is ready.
- [ ] Add these variables:

| Variable | Value |
|---|---|
| `DJANGO_SECRET_KEY` | A new long random value; make it with the command below |
| `DJANGO_ALLOWED_HOSTS` | `api.bizpo.co.ke` (Railway's own address is added automatically) |
| `CORS_ALLOWED_ORIGINS` | `https://shop.bizpo.co.ke` |
| `FRONTEND_URL` | `https://shop.bizpo.co.ke` |
| `DATABASE_URL` | From section 4 |
| `AWS_...` | From section 2 |
| Email, payment and text-message settings | Sections 6 and 8 below, and [todo/setup-and-testing.md](todo/setup-and-testing.md) |

Leave `DJANGO_NUM_PROXIES` unset while the `api` record is "DNS only". If you later turn Cloudflare's proxy on
for it, set `2`, or the sign-in limits will treat all visitors as one.

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(64))"
```

- [ ] After the first deploy, open `/admin/` and create your superuser (run `python manage.py createsuperuser` in the service's shell).
- [ ] In the same shell run `python manage.py admin_2fa YOUR-EMAIL` and add the key to an authenticator app;
  the hosted admin refuses accounts without one.
- [ ] Do **not** set `ALLOWED_HOSTS` to `*` or `DJANGO_DEBUG` to `true`.

## 4. Postgres database

- [ ] In the Railway project, add a PostgreSQL database.
- [ ] Set `DATABASE_URL` on the API service to the database's **private** address (a variable reference, so no password is copied).
- [ ] Turn on backups, and try restoring one.

The hosted database starts empty. Do not point your own computer at it for everyday work.

## 5. Cloudflare: the website

- [ ] In **Workers & Pages**, choose **Create application → From Git repository → Connect GitHub**. Give
  Cloudflare access to the StorePilot repository only.
- [ ] Project name `storepilot-shop`, production branch `main`, root directory `frontend`, build command
  `npm run build`, deploy command `npx wrangler deploy`.
- [ ] In the project's **Domains** settings add the custom domain `shop.bizpo.co.ke`. Cloudflare adds the record.

The repository already holds the rest: `frontend/wrangler.jsonc` (serve the built files, send unknown
addresses to the app), `.env.production` (the API's address), `public/_headers` (security headers),
`.node-version` and `robots.txt`. Netlify also works: see `netlify.toml`.

The website shows no products until the API (section 3) is running.

## 6. Email (Brevo)

The domain already has a Brevo verification record. If that account is yours:

- [ ] In Brevo, authenticate `bizpo.co.ke` and add the records it shows. A domain may have only **one** SPF
  record: if Brevo asks for SPF, add its `include:` to the existing line, do not add a second.
- [ ] On Railway set `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`,
  `EMAIL_HOST=smtp-relay.brevo.com`, `EMAIL_PORT=587`, `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` (the SMTP
  login and key from Brevo), and `DEFAULT_FROM_EMAIL=StorePilot <no-reply@bizpo.co.ke>`.
- [ ] Set `CONTACT_EMAIL` and `ERROR_EMAIL` to an inbox you read.
- [ ] Some hosting plans block outgoing mail ports. If the test below times out, ask Railway or use another port
  Brevo offers.
- [ ] Test in the Railway shell: `python manage.py check_services --email YOU`.

## 7. After it is online

- [ ] `https://api.bizpo.co.ke/api/v1/health/` answers `{"status": "ok"}`, and `https://shop.bizpo.co.ke` loads
  products and survives reloading a product page.
- [ ] Check that `https://bizpo.co.ke` and your email still work.
- [ ] Add your categories in the admin. **Do not** load the demo or test products.
- [ ] Run through [todo/setup-and-testing.md](todo/setup-and-testing.md) on the live site, still with **test** payment keys.
- [ ] Finish [todo/before-launch.md](todo/before-launch.md) before real customers or money.
- [ ] Once HTTPS works everywhere, raise `DJANGO_HSTS_SECONDS` (for example to `31536000`).

## 8. Never lose a payment

- [ ] In Stripe, add a webhook for `checkout.session.completed` pointing to
  `https://api.bizpo.co.ke/api/v1/stripe-webhook/`, and set `STRIPE_WEBHOOK_SECRET`.
- [ ] Set `MPESA_CALLBACK_URL` to `https://api.bizpo.co.ke/api/v1/payment-callback/`.
- [ ] Schedule `python manage.py reconcile_payments` every 5 minutes (a Railway cron service), with the same settings as the API.

## 9. Search engines

- [ ] Register `shop.bizpo.co.ke` with Google Search Console. `robots.txt` already names the sitemap on the API.

Pages are built in the browser, so social networks show only the site-wide title and description.

## 10. Backups and monitoring

- [ ] Turn on Railway's database backups.
- [ ] Also keep your own copies somewhere else, with the command below (needs the PostgreSQL client tools, same major version as the server or newer).

```bash
DATABASE_URL=postgresql://... scripts/backup.sh
```

- [ ] Practise restoring into an **empty** database, never over the live one:

```bash
pg_restore --no-owner --dbname=postgresql://.../empty_database backups/FILE.dump
```

- [ ] Keep a copy of the uploaded pictures somewhere else; the bucket alone is not a backup.
- [ ] In Railway, set the health check path to `/api/v1/health/`.
- [ ] Point an uptime monitor at the same address and at the website.
- [ ] Set `ERROR_EMAIL` so server errors are emailed to you.
