# CR-010: Seasonal promo strip + cross-sell injection on all content pages

## What
Inject a seasonal offer strip into the conversion zone (immediately above the
`.band` CTA block) of all 53 content pages, plus cross-sell links to AAL's
currency-exchange and SIM-card services.

## Why
The live AAL campaign (verified in production `site_settings`): **10% off all
fast track packages, 2026-12-20 → 2027-02-28** - deliberately spanning
Christmas, New Year and Tết 2027 (Feb 17). The feeder's 53 intent pages are the
top of the conversion funnel (209 referred visits all-time, ~45/month to zh
booking alone) but none of them mention the discount: the CTA copy is a bare
"Check live prices". Seasonal traffic peaks exactly in this window; every
referred visitor who lands on aal.vn and discovers the discount there could
have been pre-sold on the feeder. Separately, currency exchange and SIM cards
are natural arrival-adjacent add-ons the feeder never mentions - free basket
expansion on the same intent.

## Scope
- Edit: 53 content pages (36 EN + 17 ZH) - insert one `.promo-strip` block
  immediately before `<div class="band">`:
  - EN: "Limited-time offer - 10% off every airport fast track package.
    Christmas, New Year and Tết travel covered. Book by February 28 -
    discount applies automatically at checkout." + cross-sell line
    "Also at the airport: currency exchange · SIM & eSIM" (tracked links).
  - ZH: equivalent simplified-Chinese copy (全线9折, 2月28日前下单自动立减)
    linking to /zh/ service pages.
- All outbound links keep the existing `go.vieschool.com/out?u=...&src=dl-<slug>`
  redirect pattern so click tracking attribution is preserved per page.
- Skip: `about/contact/privacy/terms/google-verify` (non-commercial utility
  pages - a sales strip there would read as spammy and dilute E-E-A-T).
- Styling: self-contained inline styles (gold gradient strip, navy text) -
  no CSS file changes, matches existing `--gold`/`--navy` palette.
- Post-deploy: IndexNow submit all 53 URLs (re-crawl nudge).

## Impact
- No structural changes: purely additive block inside existing page shell;
  band CTA and schema untouched.
- SEO: unchanged keyword targeting; slightly richer above-CTA content.
  Risk of copy duplication across pages is accepted - the strip is a sitewide
  commercial banner, same class as the shared footer, and small relative to
  each page's unique body copy.
- Measurement: `src=dl-<slug>` redirect logs + `utm_source=dlsite` on target
  URLs; conversion visible in booking_visits grouped by referrer.
- Out of scope: aal.vn cross-linking (separate CR), zh funnel contact-path
  work (separate CR).

## Owner
VieSchool SEO ops - 2026-12-20
