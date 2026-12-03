// Plain text for the information pages. Anything in [square brackets] must be filled in by the owner,
// and the policies stay marked as drafts until they have been reviewed.
export const PAGES = {
  about: {
    title: 'About StorePilot',
    sections: [
      ['What this is', 'StorePilot is a marketplace where independent shops sell to buyers. Each shop prepares and delivers its own goods.'],
      ['Who runs it', '[Business name], [registration number], [physical address].'],
    ],
  },
  help: {
    title: 'Help',
    sections: [
      ['How do I pay?', 'At checkout, pay by M-Pesa (a prompt arrives on your phone) or by card through Stripe. Prices are charged in Kenyan shillings.'],
      ['Do I need an account?', 'No. You can order as a guest. An account keeps your orders, invoices, wishlist and notifications together.'],
      ['Where is my order?', 'Each item shows whether it is pending, shipped or delivered, with a tracking number if the shop gave one. We email you when it is sent.'],
      ['I paid but the order says unpaid', 'Open the order’s checkout page and press the same pay button again; an earlier payment is confirmed without charging twice. If not, contact us.'],
      ['How do I cancel or return an order?', 'Open the paid order under My account and choose “Cancel or return this order”. Guests can use the contact page.'],
      ['I forgot my password', 'Use “Forgot password” on the log in page.'],
    ],
  },
  terms: {
    title: 'Terms of service',
    draft: true,
    sections: [
      ['The marketplace', '[Business name] runs StorePilot. Goods are sold by the independent shops named on each product.'],
      ['Prices and fees', 'The total at checkout includes the price, shipping, any tax and a service fee.'],
      ['Accounts', 'Keep your password private. We may suspend accounts or shops that break these terms or the law.'],
      ['Shops', 'Shops must be approved before selling, may sell only lawful goods they are entitled to sell, and must deliver what buyers paid for.'],
      ['Liability and disputes', '[To be written with a lawyer, including the governing law.]'],
    ],
  },
  privacy: {
    title: 'Privacy policy',
    draft: true,
    sections: [
      ['What we collect', 'Your name, email, phone number and delivery address; your orders, reviews, wishlist and profile picture. Sellers also give a phone number that we verify and keep to trace fraud.'],
      ['Who receives it', 'The shops you buy from receive your delivery details. Safaricom (M-Pesa) or Stripe processes your payment. Africa’s Talking delivers seller codes by text message. Our fonts load from Google Fonts, so Google sees your address. If you press “Use my location”, your approximate position is sent to OpenStreetMap.'],
      ['On your device', 'We store login cookies, a cart identifier, and your currency and country choices.'],
      ['Your rights', 'You may ask to see, correct or delete your data: [contact address]. [Retention periods and data protection registration details.]'],
    ],
  },
  returns: {
    title: 'Returns and refunds',
    draft: true,
    sections: [
      ['Returning goods', 'Tell us within [number] days of delivery if something is wrong, damaged or not as described.'],
      ['Refunds', '[How and how soon refunds are paid, and who pays return shipping.]'],
      ['Not returnable', '[List, if any.]'],
    ],
  },
}
