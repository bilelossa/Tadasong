**Adversarial check of the research claims (as of 2026-09-30).** Of 31 claims: 20 confirmed, 7 corrected, 4 unverified or partly verified. Only one correction changes the recommendation, and only partly: the rule that an app must use Apple in-app purchase is not as clear-cut as the research says (claim 1).

## A. App-store rules (Apple and Google)

1. **Claim: Apple in-app purchase is required for this product, and 3.1.3(d) and 3.1.3(e) do not apply.** CORRECTED (partly). The rule texts are quoted accurately, but "required" is not settled.
   - Guidelines last updated 2026-06-08. Rule 3.1.1 says "unlock features or functionality… must use in-app purchase" and "Digital gift cards… redeemable for digital goods or services can only be sold… using in-app purchase."
   - 3.1.3(d) covers only "real-time person-to-person services", so it does not apply.
   - 3.1.3(e) covers "physical goods or services that will be consumed outside of the app."
   - Counter-example: the Fiverr iOS app (4.9★, 573,166 US ratings) lets users "place orders" for digital freelance work (logos, illustration and so on). Its App Store page has no "In-App Purchases" entry.
   - So Apple accepts made-to-order digital work done by humans without in-app purchase in at least one large case. Cameo (below) points the other way.
   - Likely reading: an AI-produced song, and especially one playable inside the app, would need in-app purchase. A song made by humans and consumed only outside the app is arguable. Not settled either way.
   - Sources: https://developer.apple.com/app-store/review/guidelines/, https://apps.apple.com/us/app/fiverr-freelance-services/id346080608, https://itunes.apple.com/lookup?id=346080608&country=us
2. **Claim: Cameo sells through Apple in-app purchase, $0.99–$54.99, 4.9★ with 47,925 US ratings.** CONFIRMED. The App Store API gives 4.878 and 47,925 ratings, and the listing shows "Cameo Item" purchases from $0.99 to $54.99. What this says about how Apple classifies the product is an inference, weakened by Fiverr. https://apps.apple.com/us/app/cameo-personal-celeb-videos/id1258311581
3. **Claim: US apps may add buttons or links to web checkout without an entitlement, and no commission is charged on those purchases today.** CONFIRMED.
   - Rule 3.1.1(a): entitlements "are not required… in their United States storefront apps."
   - MacObserver, 2026-09-13: "No commission on US link-out purchases exists today."
   - Apple's August 2026 proposal to the court (15% standard, 10% for some programmes, 5% for Small Business Program members) is not in effect.
   - Supreme Court review was granted 2026-06-30 (case 25-1311, contempt standard only). Apple's brief was filed 2026-09-14, Epic's is due 2026-11-13, and no argument date is set yet.
   - Sources: https://www.macobserver.com/news/apple-epic-link-out-commission-proposal-15-percent/, https://9to5mac.com/2026/08/13/apple-proposes-commissions-of-up-to-15-for-off-app-store-purchases-in-the-us/, https://www.scotusblog.com/cases/apple-inc-v-epic-games-inc-2/, https://ipwatchdog.com/2026/06/30/high-court-grants-cert-in-apples-challenge-to-ninth-circuit-contempt-ruling-in-app-store-dispute/
4. **Claim: new Apple EU terms from 2026-10-01.** CONFIRMED.
   - Apple in-app purchase: 26%, or 15% for the Small Business Program.
   - Other payment processor inside the app: 20%, or 10%.
   - Link out to the web: 15%, or 10%, only on sales within 7 days of the link tap.
   - Payment choices must be kept for 12 months, under Attachment 14 of the licence agreement. The initial acquisition fee and store services fee are removed.
   - Sources: https://www.apple.com/newsroom/2026/08/apple-announces-changes-for-apps-in-the-european-union/, https://developer.apple.com/support/apps-in-the-eu/
5. **Claim: Small Business Program is 15%, for developers under $1M in proceeds or new to the store.** CONFIRMED. https://developer.apple.com/app-store/small-business-program/
6. **Claim: Switzerland is outside the EU terms, so in-app purchase is mandatory and linking out is not allowed.** CONFIRMED as far as I could check. The only link-out entitlement page found covers Netherlands dating apps, and I found no Swiss-specific entitlement. Rule 3.1.1(a) bans calls to action in "all other storefronts". https://developer.apple.com/support/storekit-external-entitlement/
7. **Claim: rules 4.2, 4.3(b) and 5.1.1(v) as quoted.** CONFIRMED. 4.2: "beyond a repackaged website". 4.3(b): "indistinguishable from what's already widely available". 5.1.1(v): "If your app supports account creation, you must also offer account deletion within the app." Same guidelines URL.
8. **Claim: "90% of submissions are reviewed in less than 24 hours", and expedited review exists for events.** CONFIRMED. https://developer.apple.com/distribute/app-review/
9. **Claim: the D-U-N-S company number can take up to 30 business days.** CORRECTED. Apple's page says "allow up to 5 business days" from D&B, then "up to 2 business days" for Apple, and to email D&B after two weeks. https://developer.apple.com/help/account/membership/D-U-N-S/
10. **Claim: Google Play personal accounts created after 2023-11-13 need 12 testers opted in for 14 days, and organisation accounts are exempt.** CONFIRMED for the 12 testers and 14 days. The organisation exemption is UNVERIFIED on Google's page, which only scopes the rule to personal accounts. The exemption is inferred from that and from third-party sites. https://support.google.com/googleplay/android-developer/answer/14151465
11. **Claim: new Google Play fees from 2026-06-30 in the US, EEA and UK: 10% service fee on the first $1M, plus a 5% billing fee only when using Play's own billing; Switzerland is under the old rules until 2027-09-30.** CONFIRMED. The fee table reads "First $1M annual earnings: 10% + billing fee, if applicable", and "Rest of World" rolls out on 2027-09-30. https://android-developers.googleblog.com/2026/06/play-expanded-billing.html, https://support.google.com/googleplay/android-developer/answer/16954621
12. **Claim: Google must use Play billing for digital items; only physical goods and services are exempt.** CORRECTED (one exemption was left out). Google's policy also says: "Purchases of digital goods or services that can only be consumed outside of a Play-distributed app and cannot be accessed in a Play-distributed app do not require Google Play's billing system."
    - An Android app that takes orders but delivers and plays the song only on the web or by email may not need Play billing.
    - This goes against the "10–15% per order" net effect for Android.
    - https://support.google.com/googleplay/android-developer/answer/10281818
13. **Claim: US Google changes since 2025-10-29; link-program fees due from 2026-10-01, reporting deadline 2026-12-01.** CONFIRMED. https://support.google.com/googleplay/android-developer/answer/15582165, https://support.google.com/googleplay/android-developer/answer/16470497

## B. Competitor apps and ratings (checked through the App Store API and Google Play)

14. **Claim: no app for the French competitors.** CONFIRMED. App Store search on the FR and US storefronts found nothing for Votre Mélodie, MeCantara, Singift, ZikForYou, Melodfy, Tailor Tune, Ma Chanson Magique, Dear Melodies, Songfinch or Songlorious.
15. **Claim: ratings for the apps that do exist.** CONFIRMED.
    - OurSongs: iOS US 4.72★ with 519 ratings, released 2026-05-12. Android 500K+ installs, 4.6★, 3.49K reviews.
    - Suno: iOS US 4.88★ with 359,718 ratings; FR 52,381 ratings.
    - SongWish: FR 0 ratings, US 1. MySongPlease: 0. GiftSong (Junling Fu): 3.
    - Songly (`songly.gift` on Android): 1K+ installs.
16. **Claim: OurSongs prices run $9.99–$79.99.** CORRECTED (minor). The visible in-app purchase list tops out at $49.99 a year. $79.99 was not seen, possibly because the list is truncated.
    - https://apps.apple.com/us/app/oursongs-custom-song-maker/id6767680175

## C. Stack, fees and hosting

17. **Claim: Vercel Hobby forbids commercial use.** CONFIRMED. Page updated 2026-09-14: "Hobby teams are restricted to non-commercial personal use only." Examples include "Any method of requesting or processing payment from visitors of the site". Pro is $20 a month per developer seat, with a $20 usage credit and 1 TB of traffic. https://vercel.com/docs/limits/fair-use-guidelines, https://vercel.com/pricing
18. **Claim: Cloudflare Workers and Pages free plan has no commercial restriction.** CONFIRMED: Cloudflare's developer-platform terms contain no such restriction. There is one caveat on video:
    - The CDN terms say non-Enterprise users "must use" paid services such as the Developer Platform, Images or Stream "to serve video and other large files via the CDN." Otherwise Cloudflare may limit access.
    - So serve the MP4s from R2, not from another host sitting behind Cloudflare's CDN.
    - Cloudflare now recommends "vinext" as the default for Next.js, with OpenNext as the alternative (confirmed).
    - Sources: https://www.cloudflare.com/service-specific-terms-developer-platform/, https://www.cloudflare.com/service-specific-terms-application-services/, https://developers.cloudflare.com/workers/framework-guides/web-apps/nextjs/
19. **Claim: Stripe on a US account costs 2.9% + $0.30, plus 1.5% for international cards and 1% for currency conversion, so an EU card settled in USD costs 5.4% + $0.30. Klarna is 5.99% + $0.30.** CONFIRMED on stripe.com/us/pricing, fetched with a US locale because the page redirects by location. The 1% only applies "if currency conversion is required".
20. **Claim: Klarna, PayPal via Stripe and TWINT are unavailable to a US account for FR/BE/CH customers; Bancontact is available.** CONFIRMED.
    - Klarna: a non-European business can only accept customers in its own country, in its own currency.
    - PayPal via Stripe: EU (except Hungary), Liechtenstein, Norway, UK and Switzerland only.
    - TWINT: the list of eligible accounts has no US.
    - Bancontact: US accounts are listed.
    - Sources: https://docs.stripe.com/payments/klarna, https://support.stripe.com/questions/paypal-payment-method-availability, https://docs.stripe.com/payments/twint, https://docs.stripe.com/payments/bancontact
21. **Claim: a US Stripe account can be paid out in EUR, fee unknown.** CONFIRMED that it is available to US accounts. It needs a EUR bank account, and Stripe "charges the applicable fee when funds settle into a non-primary settlement currency". The fee is still UNKNOWN because the table loads dynamically. https://docs.stripe.com/payouts/multi-currency-settlement
22. **Claim: Lemon Squeezy costs 5% + $0.50, plus 1.5% international, 1.5% PayPal, and 1% for payouts to a non-US bank.** CONFIRMED; the $0.50 appears in the worked example on the fees page. Services are prohibited, confirmed: "Services of any kind…".
23. **Claim: Lemon Squeezy is in "maintenance mode".** CORRECTED. The 2026 post does not say "maintenance mode". It says the team is building Stripe Managed Payments and "Our goal is to provide Lemon Squeezy users an easy way to migrate to Stripe Managed Payments." The conclusion (not eligible) stands.
    - https://docs.lemonsqueezy.com/help/getting-started/fees, https://docs.lemonsqueezy.com/help/getting-started/prohibited-products, https://www.lemonsqueezy.com/blog/2026-update
24. **Claim: Paddle costs 5% + $0.50, and the premium avatar pack is risky.** CONFIRMED. Paddle's list of what cannot be sold includes "Human services that are not related to a software offering" and content "using a person's likeness without… explicit consent", including "Human-like faces in realistic, stylized, or animated forms (Restricted Category)". https://www.paddle.com/pricing, https://www.paddle.com/help/start/intro-to-paddle/what-am-i-not-allowed-to-sell-on-paddle
25. **Claim: Stripe Managed Payments adds 3.5% on the amount including tax, requires a fully automated product, and Stripe may refund within 60 days.** CONFIRMED. Two nuances:
    - US businesses are eligible.
    - Stripe's list of allowed tax categories includes "Digital Greeting Cards – Audio Visual".
    - So a mostly AI, automated pipeline might qualify. Any human step, such as manual lyrics or clip work, disqualifies it.
    - https://support.stripe.com/questions/managed-payments-pricing, https://docs.stripe.com/payments/managed-payments/eligibility
26. **Claim: Framer has no native commerce.** CONFIRMED.
    - The pricing page lists no checkout, payments, login or file upload.
    - Framer's e-commerce options are all marketplace plugins, and Framer Commerce runs on Shopify.
    - No HTML export, confirmed: "Framer does not offer HTML export for self-hosting."
    - Form webhooks confirmed: signed JSON, "retry the request up to 5 times".
    - Plan details on the yearly-billing view: Basic $10 a month, 30 pages, 50 GB; Pro $30 a month, 150 pages, 100 GB, with staging. Extra languages cost $20 per locale.
    - UNVERIFIED: the monthly-billing prices ($15 and $45) and the Fetch limitation (the help page returned no content).
    - Sources: https://www.framer.com/pricing, https://www.framer.com/help/articles/can-i-export-my-website-to-html-and-self-host-it/, https://www.framer.com/help/articles/framer-form-webhook-setup/, https://goodspeed.studio/blog/building-an-e-commerce-store-with-framer
27. **Claim: Resend scheduled sending works up to 30 days ahead; unknown whether it is on the free plan.** CORRECTED. It is on the free plan: the pricing table shows "Schedule emails" ticked for Free, Pro, Scale and Enterprise.
    - Also confirmed: "Emails can be scheduled up to 30 days in advance." Emails can be rescheduled, but a cancelled email cannot be rescheduled.
    - Free is 3,000 emails a month with 100 a day. Pro is $20 a month for 50,000, with no daily limit.
    - Sources: https://resend.com/docs/dashboard/emails/schedule-email, https://resend.com/pricing
28. **Claim: Supabase limits.** CONFIRMED.
    - Free: 500 MB database, 1 GB files, 5 GB traffic, 50 MB per upload, paused after 1 week without activity.
    - Pro: from $25, 100 GB files, 250 GB traffic, 500 GB per upload, 7-day backups.
    - The built-in auth email is limited to "2 messages per hour" and is "not meant for production use."
    - Sources: https://supabase.com/pricing, https://supabase.com/docs/guides/auth/auth-smtp

## D. GDPR and CNIL rules for emailing the gift recipient

29. **Claims on French and Belgian marketing-email law.** CONFIRMED, with one nuance.
    - Article L34-5 of the French telecoms code (CPCE) defines prospecting as any message meant "à promouvoir, directement ou indirectement, des biens, des services **ou l'image d'une personne** vendant des biens". The image clause was not mentioned: even promoting the brand's image counts, so keep branding in the gift email to a neutral sender identification.
    - Prior consent is required, and the customer exception (soft opt-in) requires that the address was collected from that person during a sale. https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000042155961/
    - CNIL referral doctrine, confirmed verbatim: the referrer must be named, the data may be used "qu'une seule fois", and keeping it needs "consentement exprès". https://www.cnil.fr/fr/cnil-direct/question/quelles-sont-les-regles-suivre-en-matiere-de-parrainage
    - Belgian DPA Recommendation 01/2025, paragraph 36: a communication with mixed promotional and informational content "doit être considérée comme une communication de marketing direct". https://www.autoriteprotectiondonnees.be/publications/recommandation-01-2025-relative-aux-traitements-de-donnees-a-caractere-personnel-dans-le-cadre-du-marketing-direct.pdf
    - GDPR Art. 14(3)(b), notice "at the latest at the time of the first communication", confirmed. Art. 27, EU representative required unless processing is "occasional", confirmed; regular sales to EU consumers are not occasional. https://gdpr-info.eu/art-14-gdpr/, https://gdpr-info.eu/art-27-gdpr/
30. **Claim: CNIL tracking-pixel recommendation of 14 April 2026, transition ended 14 July 2026.** CONFIRMED, with a precision. It was adopted 2026-03-12 (délibération 2026-042) and published 2026-04-14; the transition ran to 2026-07-14. The consent exemption covers deliverability pixels in transactional emails that are a "service explicitly demandé par l'utilisateur". A gift email sent to a third party does not qualify, so there should be no pixel. https://www.cnil.fr/fr/recommandation-pixel-suivi-courriels, https://www.cnil.fr/fr/faq-recommandation-pixels-courriers-electroniques
31. **Claim: French data-protection law (Loi Informatique et Libertés) Art. 45 means under-15s need a parent.** CORRECTED (scope). Art. 45 requires **joint** consent of the parent *and* the child under 15. It applies to online services offered directly to children when processing relies on consent. Here the adult buyer contracts, so Art. 45 is not the direct basis. Collecting a parent's email and getting parental authorisation for the child's photo remains sensible practice. https://www.cnil.fr/fr/recommandation-4-rechercher-le-consentement-dun-parent-pour-les-mineurs-de-moins-de-15-ans

## Still unverified
- Stripe fee for being paid out in EUR on a US account (multi-currency settlement).
- Framer monthly-billing prices and the Fetch limitation.
- Stripe Tax at 0.5%.
- Shopify Payments international and currency-conversion surcharges.
- Whether Google's organisation-account exemption from the 12-tester rule is written anywhere by Google.
- Whether Apple would accept a "service" classification for this product; there is no primary ruling either way.