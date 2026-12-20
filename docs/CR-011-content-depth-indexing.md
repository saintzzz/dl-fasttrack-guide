# CR-011 — Content depth restoration: fix Google's quality rejection

**Date:** 2026-12-20 · **Class:** CR (content requirement change) · **Priority:** critical

## Evidence (measured, not assumed)

GSC verdicts 2026-12-20: feeder 0/50 indexed. 17x "Crawled - currently
not indexed" (quality rejection after crawl), rest "URL unknown".
Content measurement across all 50 pages:

| Cluster | Words/page | Verdict |
|---|---|---|
| zh series (17 pages) | **116-209** | critically thin - stub-length content under Article+FAQ schema |
| en seasonal cluster (peak-seasons, tet, christmas, phu-quoc) | 482-665 | thin + 24% mutual shingle overlap |
| airport triplet (noi-bai/tan-son-nhat/da-nang) | 968-1083 | structurally fine but 25% pairwise overlap - weak differentiation |
| en long-form core (reviews, evisa, wait-times) | 700-1270 | adequate - leave as-is |

Schema coverage is already complete (FAQ+Article everywhere) - the
rejection is purely content substance.

## Root cause

Pages were batch-generated as templates. Google crawled, measured thin
near-duplicate content, and declined to index. No architectural fix can
help; only real information gain per page can.

## Scope of this CR

1. **zh depth expansion (17 pages)**: 120-210 -> 550-800 words each.
   Method: native-zh authoring built on our own factual base (the en
   long-form content is ours - localization is not duplication) plus
   real inventory pricing and mainland-traveler specifics (pay-on-
   arrival cash flow suits card-friction travelers, WeChat consultation
   line, direct-route context). No fabricated statistics.
2. **Real price tables**: live inventory prices (32 packages, 3
   airports, VND) injected into cost/comparison/airport pages - genuine
   unique data no competitor republishes.
3. **en weak cluster (6 pages)**: peak-seasons, phu-quoc, transit,
   families-groups, cost, tet -> 900+ words with differentiation.
4. **Airport triplet differentiation**: per-airport factual blocks
   (terminal flow, queue patterns, airport-specific pricing).

## Non-goals

- No fake reviews, no invented queue-time statistics, no fabricated
  testimonials. All numeric claims sourced from real inventory/pricing
  or already-published operational facts.
- Not touching the strong pages (700+ words).

## Acceptance

- Every touched page >= 550 words of body content (zh) / >= 900 (en
  weak cluster), pairwise shingle overlap in the airport triplet drops
  materially, pages keep FAQ/Article schema, visual structure unbroken.
- Redeploy + IndexNow/GSC resubmission for all touched URLs.
