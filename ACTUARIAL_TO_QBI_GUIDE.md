# Actuarial → Underwriting (QBI) Functional Handoff

This document outlines how the AIW actuarial app can inform the QBI underwriting app from a business/functional standpoint—defining the rules, guidance, and guardrails actuaries provide, and how underwriters consume them in QBI. No technical integration is assumed.

## What Actuaries Provide (from AIW)
- Pricing scaffolding: base rates/pure premium benchmarks by segment (industry, region, risk rating), deductible/limit relativities, trend/IBNR load guidance, and target loss ratio ranges.
- Risk classification & appetite: tiering schema (Preferred/Standard/Watch/Decline) driven by COPE-style factors, segment risk ratings, appetite tags, and caps.
- Guardrails: min/max credits/debits, min deductibles and max limits per tier, uncertainty/immaturity load requirements, and referral triggers (e.g., quoting below adequacy band).
- Monitoring targets: segment concentration limits, top/bottom performer lists, and “immature data” flags that tighten pricing or require review.
- Explanations: plain-language rationale for loadings/limits and uncertainty indicators to support underwriting judgment.

## How Underwriters Apply It in QBI
1) Select segment/tier and start with actuarial base rate or pure premium benchmark.  
2) Plug applicant data (industry, region, exposure, risk controls, loss history if available) into actuarial LR/severity indications and uncertainty cues.  
3) Adjust within bounds: apply credits/debits within actuarial corridors; enforce min deductibles/max limits; add required uncertainty/immaturity load if flagged.  
4) Check adequacy and appetite: compare to actuarial adequacy band and appetite rules (tier fit, concentration); trigger referral if outside tolerance or uncertainty is high.  
5) Document rationale: record credits/debits, tier choice, and any overrides against actuarial guidance.

## Delivery Options (no hard integration required)
- Static playbooks: PDFs/Confluence with rate tables, tiers, credits/debits, min/max limits, referral rules; training for underwriters to apply in QBI.
- Periodic exports/imports: AIW exports CSV/Excel of rates, tier rules, guardrails; QBI uploads/applies on a cadence (e.g., weekly/monthly).
- Shared reference file: centrally maintained CSV/JSON; QBI reads it at startup/on demand to drive pricing guidance, adequacy bands, and tiering.
- Guided forms/checklists in QBI: embed actuarial bounds, referral triggers, and appetite tags in on-screen calculators; still powered by static data.
- Light API (optional): read-only endpoints for QBI to pull benchmarks/uncertainty factors on demand; keeps logic centralized without tight coupling.

## Recommended First Step
Start lightweight: periodic CSV/Excel exports of rates/tier rules + a QBI upload flow that enforces guardrails (credits/debits bounds, min deductibles/max limits, adequacy band checks, referral triggers). Layer in appetite/concentration alerts and override capture for governance. Move to a shared reference file or light API only if freshness or manual effort becomes a constraint.
