ADVERSARIAL CHECK OF THE DECISION-DRIVING CLAIMS (checked 2026-09-30)

VERDICT IN ONE LINE: every claim that drives the decision holds up. The corrections below are mostly small, and several items the earlier reports marked "secondary only" are now confirmed from official pages. Nothing found changes the conclusion: headless Shopify (B) does not give native abandoned-checkout emails or app pixels on our Next.js pages, and the card fees are the same on Shopify and Stripe.

How I got the US prices: shopify.com and stripe.com geolocate to EUR from this machine. I read the official US pages from Wayback snapshots taken on the same day (shopify.com/pricing 2026-09-30; stripe.com/pricing 2026-09-30; stripe.com/pricing/local-payment-methods 2026-09-29).

==================================================
CORRECTIONS AND UPGRADES (read these first)
==================================================
1. UPGRADED: Shopify US monthly prices and the +1% international card rate are now CONFIRMED from the official US pricing page. The earlier reports marked them "secondary only".
2. CORRECTED: Plus is shown as "Starts at $2,300 USD/mo" in the pay-monthly row. The pricing page does not mention a 3-year term, so that detail is unverified.
3. CORRECTED: Checkout background images. Since Feb 5, 2026 they can no longer be added to the checkout HEADER or the MAIN content area (not just the main area). An order-summary background image is still allowed.
4. CORRECTED: PayPal on Shopify for a US store. Help center: "PayPal Express Checkout isn't available to merchants in France or the United States." A US store gets PayPal only through PayPal Wallet via Shopify Payments.
   - Fee: "Starting at 3.49% + 49¢", plus a 3% conversion fee.
   - So the headless report's line "no Shopify fee on PayPal Express" is moot for Tadasong. Separately, the help center says PayPal is excluded from third-party transaction fees while Shopify Payments is active.
5. UPGRADED to CONFIRMED: Multi-Currency Payouts.
   - Advanced and Plus only. Help center: "If your store is on the Basic, Grow, or Shopify plan, then you aren't eligible."
   - US stores can be paid out in AUD, CAD, EUR or GBP. CHF is not available.
   - US fee: 1% on Advanced, 0.75% on Plus.
6. PARTLY CORRECTED (the BUILD/OPS claim "compare-at prices with fixed market prices only via CSV"): Shopify's own docs conflict.
   - The sale-pricing page says sale prices for international markets "can't be created within the Shopify admin" and must be imported by CSV.
   - The newer catalog page says you can "Set a specific Compare-at price for individual products".
   - Status: UNVERIFIED. Test it in the admin.
7. CONFIRMED WITH A PRICE: Stripe Checkout custom domain is $10/month. It is not needed if we use the embedded form on tadasong.com.
8. NUANCE for option A's abandoned-cart flow (Stripe docs): when a Checkout Session expires, the customer's email isn't returned in the webhook unless they gave promotional-email consent. We should therefore capture the email in our quiz. The recovery URL is valid 30 days. Sessions expire after 24h by default, 30 minutes at minimum.

==================================================
CLAIM-BY-CLAIM
==================================================
A) STOREFRONT API AND SHOPIFY CHECKOUT ON BASIC
- CONFIRMED: the Headless channel is free.
  - Its docs: "maximum of 100 active storefronts and access tokens per shop". No plan restriction is stated.
  - US pricing page: "Build headless storefronts" is 1 on Basic, Grow and Advanced, and 25 on Plus.
- CONFIRMED: cart.checkoutUrl "redirects customers through Shopify's web checkout".
  - Cart line attributes are supported.
  - @inContext(country:) returns local prices and compareAtPriceRange. Each currency must first be enabled in payment settings.
  - Discount codes: cartDiscountCodesUpdate; "Discount codes are case-insensitive".
- CONFIRMED: local currencies in headless. Help center: "Selling in local currencies is supported in your online store and in a headless environment using the Storefront API."
  - This requires Shopify Payments. With third-party providers, orders are "processed in your store's default currency".
  - Markets catalogs and currencies are available on all plans.
- CONFIRMED: checkout on a subdomain for a front not hosted on Oxygen. Docs: "only the subdomain must point to Shopify". Steps: Target = Online Store, then set that subdomain as Primary.
- CONFIRMED: new custom apps can't be created in the admin after Jan 1, 2026; they are built in the Dev Dashboard.
  - Admin-created webhooks still exist: Settings > Notifications, the "Order payment" event, JSON or XML.
- UNVERIFIED (the docs contradict each other): customer name/email/address for our backend on Basic.
  - US pricing page, "Build custom apps using Shopify APIs": "Limited data access" on Basic, "Full data access" on Grow and above.
  - Help center: "To access Custom Level 2 PII apps, your store must be on the Grow plan or higher."
  - shopify.dev: Level 2 is "Always available" for Dev Dashboard custom apps and "Varies by plan" for admin-created ones.
  - Whether admin-created webhooks hide customer fields is not documented.
  - Test on a dev store, or capture emails in our quiz.
- CONFIRMED: Shopify does not deliver digital files natively. Help center: "To provide a download link... you must use an app." Turn off "Physical product".

B) CHECKOUT BRANDING ON BASIC
- CONFIRMED: shopify.dev says "Checkout styling customizations are available only to Shopify Plus merchants" (Checkout Branding API).
- CONFIRMED: the US pricing page shows "Checkout customization: Limited" on Basic, Grow and Advanced, and "Full" on Plus.
- CONFIRMED: what the Basic editor offers:
  - Logo (alignment and width).
  - Colors: header, main area, buttons and accents, order summary, errors, inputs.
  - Fonts chosen from a list.
  - UNVERIFIED: custom font upload outside Plus. It is not documented; probably not possible.
- CONFIRMED: UI extensions on the information, shipping and payment steps are Plus only. Thank-you and Order-status page extensions work on all plans except Starter.

C) META AND TIKTOK PIXELS AND SERVER EVENTS ON HEADLESS
- CONFIRMED: Help center: "Pixels automatically load on the Storefront, Checkout, Thank you page, and Order status page". Headless storefronts are not covered anywhere.
- CONFIRMED: Shopify staff on Hydrogen (GitHub, Sep 23, 2024): Hydrogen analytics "does not include events created by App pixels or Web Pixel Manager". Events on our front (PageView, ViewContent, AddToCart) must be built by us.
- CONFIRMED: the Facebook & Instagram app requires "a Shopify online store and it can't be in private mode".
  - For B, this means the unused Online Store must not be password-protected. Use the redirect theme instead of a password.
  - iDEAL on Shopify also requires the store to be publicly accessible.
- CONFIRMED: the Meta "Maximum" data-sharing setting uses the Conversions API. It is documented only for the online store.
- UNVERIFIED: whether the Meta and TikTok app Purchase events fire on a checkout started from the Headless channel. No official doc covers it; test it.
- CONFIRMED: the TikTok app listing mentions only "1-click TikTok Pixel". The server-side Events API is not mentioned.
- CONFIRMED: Customer Privacy API for headless: headlessStorefront:true, checkoutRootDomain, storefrontRootDomain and storefrontAccessToken.
  - Quote: "Your checkout should be within the same root domain as the storefront so that it can read cookies... otherwise checkout will not be able to read and respect visitor consent".
  - Hydrogen analytics: "If you haven't configured consent through the Customer Privacy API, then analytics events won't fire."
- CONFIRMED: abandoned checkouts. Quote: "Abandoned checkout recovery is available only for the Online Store sales channel, and the Buy Button sales channel." The automation page uses the same wording, and headless is not mentioned.
  - Shopify Messaging: 10,000 free emails a month, then $1 per 1,000 (to 300k), $0.65, then $0.55. Abandoned-checkout emails are "always free".

D) PAYMENT METHODS FOR A US SELLER, BUYERS IN FR/BE/CH
Shopify Payments (US store):
- Cards: Amex, Diners, Discover, Mastercard, Visa. Cartes Bancaires is not listed.
- Apple Pay, Google Pay and Shop Pay are turned on automatically.
- Bancontact: YES. Customers must be in Belgium and pay in EUR; the fee is not published.
- iDEAL | Wero: YES, Netherlands customers, after "at least 100 orders with Shopify Payments".
- PayPal: YES, via PayPal Wallet only.
  - Requires the latest checkout.
  - 3% conversion fee.
  - Only a full refund is possible on a disputed transaction.
  - Whether EUR/CHF buyers can use it is not stated, so UNVERIFIED.
- Klarna: NO. The store must be based in Europe, the UK or Switzerland; the US is not on the list.
- TWINT: NO. The account must be in Europe or Switzerland and accept CHF.
- Shop Pay Installments: only a US store selling in USD (also CA/CAD and UK/GBP). So NO for EUR/CHF buyers; this is inferred, the case isn't stated explicitly.
- Shopify Protect: NO for Tadasong. It requires a US store using Shop Pay, and "Orders that include any digital products... aren't protected."
- US chargeback fee: $15, returned if you win.
Stripe (US account):
- PayPal: NO native support. Native PayPal is only for accounts in 30 European countries (US not listed).
  - The US route is the "PayPal custom payment method". It is a preview on request, uses your own PayPal account, and Stripe adds a fee on top of PayPal's; the price is not public, so UNKNOWN.
- Klarna: US accounts are listed, but the cross-border table says a business outside the EEA/UK/CH can only sell to customers in its own country, in its own currency. So NO for FR/BE/CH.
- TWINT: NO. The US is not in the list of account countries.
- Bancontact: YES (US listed). Fee: 1.4% + 30¢, plus 1.5% international, plus 1% if currency conversion is needed.
- Cartes Bancaires: YES (US listed).
  - A business outside France must first process one CB-eligible payment to activate it.
  - CB disputes cannot be contested; the dispute fee is €0.
- iDEAL | Wero: $0.80. EPS: 1.6% + 30¢. Both plus the international and conversion fees.

E) FEES
- CONFIRMED, Shopify US online card rates (Basic / Grow / Advanced / Plus):
  - Standard: 2.9% / 2.7% / 2.5% / 2.25% + 30¢.
  - Premium: 3.5% / 3.3% / 3.1% / 2.95% + 30¢.
  - International: +1% on every plan.
  - PayPal Wallet: "Starting at 3.49% + 49¢".
- CONFIRMED: "premium" means "domestic commercial, corporate, or business-tier cards... and all domestic American Express cards". A French consumer card gets the standard rate plus the international fee.
- CONFIRMED: currency conversion is 1.5% for US stores (2% elsewhere). The PayPal Wallet conversion fee is 3%.
- CONFIRMED, Stripe US:
  - 2.9% + 30¢ for domestic cards, +1.5% for international cards, +1% if currency conversion is required.
  - Adaptive Pricing costs the merchant nothing; the customer pays a conversion fee starting at 2%.
  - Radar Lite is included. Paid Radar: from $10/month, or $0.05 per screened transaction.
  - Disputes: $15 fee, plus a $15 counter fee that is returned if you win. Smart Disputes: 30% of the amount won.
  - Custom domain: $10/month. Post-payment invoices: 0.4%, capped at $2.
  - Feature facts only: Stripe Tax Basic 0.5% (no-code), Tax Complete from $90/month; Managed Payments +3.5%.
  - Multi-currency settlement is available for US accounts and needs a bank account in the same currency. The fee table did not render, so the fee and whether CHF is available remain UNKNOWN.
- CONFIRMED: worked example on a €54.90 order, using the ECB rate of 2026-09-30 (1 EUR = 1.1355 USD; CHF rate 0.9478).
  - Stripe US and Shopify Basic are identical: 5.4% + $0.30 = €3.23 in fees, so **€51.67 net**.
  - Grow: €51.78. Advanced: €51.89.
  - Shopify PayPal Wallet: 6.49% + 49¢, so about **€50.91 net**.

F) SHOPIFY PLAN PRICES, 2026 (official US page, Wayback 2026-09-30)
- CONFIRMED:
  - Basic: $39 monthly / $29 yearly.
  - Grow: $105 / $79.
  - Advanced: $399 / $299.
  - Plus: starts at $2,300/month.
- Promo: "$1 per month for the first 3 months".
- Additional staff accounts: none on Basic, 5 on Grow, 15 on Advanced, unlimited on Plus.
- The EUR page shown from France (€36 / €27 Basic, and so on) is only a local display; a US store is billed in USD.
- A new $0 "Agentic" plan exists, but it has no Oxygen and is not relevant here.

G) SHOPIFY TRANSACTION FEE WITH A THIRD-PARTY GATEWAY
- CONFIRMED: 2% (Basic), 1% (Grow), 0.6% (Advanced), 0.2% (Plus).
- The fee applies "even when Shopify Payments is activated" to any additional gateway.
- Exempt when Shopify Payments is active: PayPal and manual payments (the billing page names Shop Pay, Shop Pay Installments and PayPal Express Checkout).
- CONFIRMED: for stores created on or after May 12, 2025, the amount paid with store credit or gift cards is also charged this fee.
- Without Shopify Payments you also lose local-currency selling: orders are charged in USD.

H) OTHER POINTS CHECKED IN PASSING
- CONFIRMED: Oxygen is free on paid plans but hosts Hydrogen only. Limits: 30 s CPU per request, 128 MB memory, 10 MB worker. It does not help with a Next.js front.
- CONFIRMED: legacy customer accounts were deprecated on Feb 26, 2026 for new stores; the sunset date will be announced later in 2026.
- CONFIRMED: Stripe's embedded Checkout form can be styled with the Appearance API.
  - Themes: stripe, night, flat.
  - Inputs and labels options.
  - Variables: colors, fontFamily, spacingUnit, borderRadius, button and label variables.
  - Custom fonts through the `fonts` option; animations can be disabled.
  - The form's layout itself is fixed. Even so, this gives more control than Shopify Basic's checkout editor.

STILL UNVERIFIED (test before committing to B)
- Level 2 customer data in webhooks or Dev Dashboard apps on Basic.
- Whether Meta and TikTok app Purchase events fire on headless-started checkouts.
- Whether PayPal Wallet is offered to EUR/CHF buyers of a US store.
- Custom checkout fonts outside Plus.
- Whether compare-at prices in market catalogs can be set in the admin or need a CSV.
- Stripe's EUR settlement fee and CHF settlement for US accounts.
- Plus contract terms.

No legal or tax advice is given here. Tax and VAT tooling is mentioned only as a product feature.