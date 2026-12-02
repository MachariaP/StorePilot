# Setup and testing still to do

Features that are built but have only been tested with the outside service simulated.
Tick each item when done. Wider launch work is in [before-launch.md](before-launch.md).

Put settings in `backend/.env` (never commit it or paste keys into chats), then restart
the Django server. The names are listed in `backend/.env.example`.

## First: check the settings

After adding keys, run this in `backend` (it never prints them), then do the payments below.

```bash
venv/bin/python manage.py check_services --email you@example.com
```

## Automatic tests

- [ ] Open the **Actions** tab on GitHub and confirm the latest "Tests" run passed.

## Shop data (the development database is empty)

- [ ] In the admin, add a category, a vendor, a few published products with stock, a coupon and Kenya's tax rate.

## Seller codes by text message (Africa's Talking)

- [ ] Without keys, register at `/sell` and copy the code from the Django server's terminal.
- [ ] Sandbox: set `SMS_USERNAME=sandbox`, the sandbox `SMS_API_KEY` and
  `SMS_URL=https://api.sandbox.africastalking.com/version1/messaging`; check the message in their simulator.
- [ ] Live: use your own username and key, top up, and send a code to a real phone.

## M-Pesa (sandbox)

Set `MPESA_CONSUMER_KEY`, `MPESA_CONSUMER_SECRET`, `MPESA_SHORTCODE` and `MPESA_PASSKEY`
from a sandbox app at <https://developer.safaricom.co.ke>, and `MPESA_CALLBACK_URL` to a
public `https` address on a domain you control. `MPESA_BASE_URL` already points to the sandbox.

- [ ] Pay an order and enter the PIN: the order shows as paid.
- [ ] Cancel the prompt: checkout says the payment did not go through, and a second try works.
- [ ] Ignore the prompt until it expires.
- [ ] While a prompt is waiting, try to apply a coupon: it is refused.
- [ ] Close the page after entering the PIN, reopen checkout and press **Pay with M-Pesa**: the order is confirmed without a second charge.
- [ ] Check that the result codes Safaricom returns match those in `backend/store/mpesa.py`.

## Stripe (test mode)

Set `STRIPE_SECRET_KEY` to a test key (`sk_test_...`).

- [ ] Pay with card `4242 4242 4242 4242`, any future date and any CVC: you return to the success page and the order is paid.
- [ ] Press back on Stripe's page: you return to checkout and the order is unpaid.
- [ ] Try a declined card, `4000 0000 0000 0002`.
- [ ] Apply a coupon after opening the payment page: the old page can no longer be paid.

## Email

Set `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`, `EMAIL_HOST`, `EMAIL_PORT`,
`EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL` and `FRONTEND_URL`.
Until then, emails are printed in the Django server terminal.

- [ ] After a payment, the buyer and each vendor receive their email, and it looks right on a phone.
- [ ] A password reset email arrives and its link works.

## After payment

- [ ] Notifications for the buyer and vendors appear under **Notifications** in the admin.

## Reviews

- [ ] Write a review while signed in, approve it in the admin and see it on the product page.

## Customer account

- [ ] After a real payment, the order, invoice and notification appear under **My account**.
- [ ] Print an invoice to PDF.

## Vendor area

- [ ] In the admin, create a vendor for a test account, log in as it and open **My shop**.
- [ ] After a real payment, the sale, earnings and notification appear for that vendor only.
- [ ] Create, edit and delete a coupon; reply to a review; upload a shop picture.
- [ ] Add a product with pictures, colours and sizes; edit it; delete it. Try publishing before and after approving the shop.

## Stock, delivery and missed payments

- [ ] After a real payment, stock drops and the cart empties.
- [ ] Pay, then close the page at once: the order becomes paid through the webhook, callback or `reconcile_payments`.
- [ ] As the vendor, mark the order shipped with a tracking number: the buyer sees it and gets an email.

## Full journey in the browser

- [ ] As a guest: browse, add to cart, create an order, apply a coupon, pay.
- [ ] The same while signed in; confirm another account cannot open the order.

## Shop essentials

- [ ] Ask to open a shop from **Sell on StorePilot**, approve it in the admin, and see its products appear.
- [ ] Set `CONTACT_EMAIL`, send a message from the contact page and reply to it.
- [ ] Change your password in settings and confirm another device is signed out.
