# Actuarial-to-Underwriting Playbook (AIW → QBI)

Use this as the single reference for configuring underwriting and risk selection rules in QBI based on AIW’s actuarial guidance. Tailor segment/tier names to your taxonomy; keep guardrails visible to underwriters and enforce referrals when exceeded.

## Segment Pricing Sheets
- Base benchmarks: pure premium or base rate by segment (industry × region × risk rating). Include trend/IBNR loads baked into the benchmark.
- Deductible/limit relativities: factor tables for common options (e.g., $1M/$2M/$5M limits; $5k/$10k/$25k deductibles). Note any minimum deductible per tier.
- Credit/debit corridors (by tier): allowable % adjustments around the benchmark (e.g., Preferred ±10%, Standard ±15%, Watch ±5%, Decline = no quote).
- Adequacy band: target LR range (e.g., 55–65%). Flag if indicated LR exceeds band after credits/debits.

## Tiering Rules
- Criteria: define preferred traits (e.g., strong controls, favorable class/region, low severity profile), standard traits, watch traits (mixed signals or emerging classes), and decline traits (prohibited classes, poor controls).
- Attach operational limits: min deductible, max limit, max net line per tier; required loadings (e.g., add severity load for Watch, immaturity load for new segments).
- Appetite tags: map tiers to appetite (Appetite / Conditional / No Appetite) to drive queue routing and pricing flexibility.

## Override & Referral Rules
- Pricing below adequacy band → referral (actuarial or manager).
- Exceeding credit/debit corridor → referral.
- High-uncertainty segments (wide intervals, immature data) → auto referral or mandatory load.
- Exceeding tier limits (deductible too low, limit too high, net line too high) → referral/decline.
- Appetite conflicts (segment capped or off-appetite) → referral with concentration check.

## Appetite & Cap Guidance
- Segment caps: max written premium or count per segment/tier (e.g., “no more than 10% of book in Watch Construction/West”).
- Concentration thresholds: geo/industry caps and per-account max line; alert underwriters when a submission breaches proximity to cap (e.g., >80%).
- Growth targets: highlight underweight profitable segments to encourage selective growth; pair with relaxed corridors within safe bounds.

## Explanatory Playbook (Plain Language)
- Why loadings apply: articulate severity-driven loadings, immaturity/credibility loadings, and uncertainty buffers so underwriters can explain decisions.
- When to tighten: new/emerging segments, volatile severity classes, adverse development signals.
- When to flex: strong controls, favorable loss history, superior risk engineering evidence—within corridor and without breaching adequacy.
- Talk track for customers/brokers: focus on adequacy band, segment benchmarks, and risk control improvements that could earn future credits.

## How Underwriters Should Apply This
1) Identify segment and tier → fetch benchmark rate/pure premium and applicable relativities.  
2) Apply deductibles/limits → adjust using relativity tables; enforce min/max limits per tier.  
3) Apply credits/debits within corridor → document each factor; stop at corridor edge unless referred.  
4) Check adequacy → ensure final indicated LR sits within the actuarial band; if not, refer.  
5) Check appetite/caps → confirm segment/tier not breaching caps; refer if approaching/exceeding.  
6) Record rationale → credits/debits used, tier justification, any required loadings, and referrals.  
7) Communicate clearly → use explanatory notes to support decisions and set expectations.
