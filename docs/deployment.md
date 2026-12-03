# Putting StorePilot online

The plan follows the course: code on GitHub, API and database on Railway, uploaded files on
Amazon S3, website on Netlify. **Nothing here has been done yet.** Each service needs your own
account and may charge you; check current prices first. Work through the sections in order.

Never commit `.env` files or paste keys into chats. Enter them in each service's settings page.

## 1. GitHub

The code is already on GitHub. `.env`, the database, uploaded files and dependencies are ignored by Git.

- [ ] Decide whether the repository stays private. It should, if you plan to sell the code.

## 2. Amazon S3 for uploaded files

Railway's disk is wiped on every deploy, so uploaded pictures need S3 (or similar).

- [ ] Create a bucket. Keep ACLs disabled. Turn off only the two "block public access" settings that mention bucket **policies**.
- [ ] Add this bucket policy, with your bucket name. It lets anyone **read** files and nothing else:

```json
{
  "Version": "2012-10-17",
  "Statement": [{"Effect": "Allow", "Principal": "*", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::YOUR-BUCKET/*"}]
}
```

- [ ] Create an IAM user for the site only, allowed `s3:GetObject`, `s3:PutObject` and `s3:DeleteObject` on `arn:aws:s3:::YOUR-BUCKET/*`. Do not give it full S3 access or console access.
- [ ] Create its access key. These settings go into Railway in section 3: `AWS_STORAGE_BUCKET_NAME`, `AWS_S3_REGION_NAME`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`.
- [ ] Upload the default pictures (`default/default-user.jpg`, `vendor.jpg`, `category.jpg`, `product.jpg`) to the bucket.

## 3. Railway: the API

- [ ] Create a project from the GitHub repository and set the service's **root directory** to `backend`. `backend/Procfile` starts it (migrations, static files, then Gunicorn).
- [ ] Generate a public domain for the service.
- [ ] Add these variables:

| Variable | Value |
|---|---|
| `DJANGO_SECRET_KEY` | A new long random value; make it with the command below |
| `DJANGO_ALLOWED_HOSTS` | Your API's domain, without `https://` (Railway's own domain is added automatically) |
| `CORS_ALLOWED_ORIGINS` | The website's address, such as `https://yoursite.netlify.app` (no trailing slash) |
| `FRONTEND_URL` | The same website address |
| `DATABASE_URL` | From section 4 |
| `AWS_...` | From section 2 |
| Payment and email settings | See [todo/setup-and-testing.md](todo/setup-and-testing.md) |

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

## 5. Netlify: the website

- [ ] Create a site from the GitHub repository with **base directory** `frontend`. `frontend/netlify.toml` sets the build.
- [ ] Add `VITE_API_URL` = `https://YOUR-API-DOMAIN/api/v1/` (with the trailing slash) before the first build. Without it the website looks for the API on the visitor's own computer.
- [ ] Put the site's address into `CORS_ALLOWED_ORIGINS` and `FRONTEND_URL` on Railway, and redeploy the API.

## 6. After it is online

- [ ] Run through [todo/setup-and-testing.md](todo/setup-and-testing.md) on the live site, still with **test** payment keys.
- [ ] Finish [todo/before-launch.md](todo/before-launch.md) before real customers or money.
- [ ] Once HTTPS works everywhere, raise `DJANGO_HSTS_SECONDS` (for example to `31536000`).

## 7. Never lose a payment

- [ ] In Stripe, add a webhook for `checkout.session.completed` pointing to `https://YOUR-API/api/v1/stripe-webhook/`, and set `STRIPE_WEBHOOK_SECRET`.
- [ ] Set `MPESA_CALLBACK_URL` to `https://YOUR-API/api/v1/payment-callback/`.
- [ ] Schedule `python manage.py reconcile_payments` every 5 minutes (a Railway cron service), with the same settings as the API.

## 8. Search engines

- [ ] In `frontend/public/_redirects`, above the last line, add `/sitemap.xml  https://YOUR-API/api/v1/sitemap.xml  200`.
- [ ] Add `Sitemap: https://YOUR-SITE/sitemap.xml` to `frontend/public/robots.txt`, then register the site with Google Search Console.

Pages are built in the browser, so social networks show only the site-wide title and description.

## 9. Backups and monitoring

- [ ] Turn on Railway's database backups.
- [ ] Also keep your own copies somewhere else, with the command below (needs the PostgreSQL client tools, same major version as the server or newer).

```bash
DATABASE_URL=postgresql://... scripts/backup.sh
```

- [ ] Practise restoring into an **empty** database, never over the live one:

```bash
pg_restore --no-owner --dbname=postgresql://.../empty_database backups/FILE.dump
```

- [ ] Turn on versioning for the S3 bucket, so overwritten or deleted pictures can be recovered.
- [ ] In Railway, set the health check path to `/api/v1/health/`.
- [ ] Point an uptime monitor at the same address and at the website.
- [ ] Set `ERROR_EMAIL` so server errors are emailed to you.
