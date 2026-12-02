# Taking real money

Work through this with test keys first (see [setup-and-testing.md](setup-and-testing.md)). Nothing here is done.

## Tax and fees (with an accountant)

- [ ] Whether you must register for VAT, and the rates to enter under **Taxes** in the admin.
- [ ] Whether tax and the service fee should be charged before or after coupon discounts (today: before).
- [ ] Who declares and pays tax on a shop's sales: you or the shop.
- [ ] The service fee (`SERVICE_FEE_PERCENT`, default 10%) and any commission, written into the terms and vendor agreement.
- [ ] Records you must keep, and for how long.

## Live payment approval (you apply)

- [ ] **M-Pesa:** your own PayBill, then Daraja "Go Live". Set the live keys, passkey and shortcode, and `MPESA_BASE_URL=https://api.safaricom.co.ke`.
- [ ] **Stripe:** confirm it accepts your business and settles in a way you can use; activate the account; replace the test key and webhook secret.
- [ ] Run `python manage.py check_services` on the server; it says when a key is live.
- [ ] Make one small real payment by each method, then refund it.

## Day to day

- [ ] **Refunds** (admin → Refund requests): card payments can be sent back from the admin. For M-Pesa, send the money yourself, save the reference, then choose "I have sent the money back myself". Refunds cover the whole order.
- [ ] **Payouts** (admin → Vendors → "Create a payout"): send the amount to the shop, save the reference under Payouts, then "Record as sent". Choose a regular payout day.
- [ ] Decide who may do the above, and give only those staff the permissions.
- [ ] Compare the Safaricom and Stripe statements with the orders every week.
