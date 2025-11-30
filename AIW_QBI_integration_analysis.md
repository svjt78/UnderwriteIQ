# AIW + QBI Functional Integration Analysis

## Purpose
Describe how the Actuarial Insights Workbench (AIW) and QBI Analytics & Risk Scoring can operate as a unified ecosystem without code changes today.

## Sources Reviewed
- AIW: README.md, ARCHITECTURE.md, FUNCTIONAL_REQUIREMENTS.md, EXECUTIVE_SUMMARY.md
- QBI: QBI_Analytics_Design_LongForm.md, MVP-specs (1).md, QBI_Prompt.md

## Capability Mapping
- **Intake & Triage**: QBI runs submission queue, prioritization strategies, and risk scoring. AIW offers predictive models (LR/severity) and actuarial KPIs.
- **Risk & Pricing**: QBI needs per-submission risk score, expected LR, and pricing knobs. AIW provides LightGBM predictions, development factors, and pricing KPIs.
- **Portfolio & Reporting**: QBI has a portfolio dashboard; AIW supplies segment KPIs, loss triangles, and GenAI explanations.
- **GenAI**: Both rely on GenAI for explanations—can share a single prompt/service.
- **Data Layer**: QBI holds submission intake; AIW holds policies/claims, triangles, and model artifacts.

## Target End-to-End Flow
1) Submission enters QBI queue → 2) QBI calls AIW predict/KPI endpoints → 3) Underwriter reviews risk drivers + pricing knobs (AIW-backed) → 4) Quote/bind decision logged with AIW model version + inputs → 5) Bound policy/claims flow into AIW for monitoring/reserving → 6) Feedback loop retrains/refines QBI scoring.

## Integration Touchpoints (Business Process)
- **API Gateway**: QBI frontend hits a unified API that proxies to AIW for: `/predict`, `/portfolio`, and loss development/triangle endpoints.
- **Shared IDs & Schema**: Align submission_id/policy_id across QBI and AIW; harmonize core fields (industry/NAICS, region/state, coverage type, payroll, revenue, prior losses, base premium, limits/deductibles).
- **Risk Scoring**: QBI’s risk score and expected LR sourced from AIW’s LightGBM models to keep pricing and reserving aligned.
- **What-if Pricing**: QBI pricing simulator uses AIW pricing/KPI engine so sliders (rate multiplier, deductible, limit) recompute with the same actuarial factors.
- **Portfolio Dashboards**: QBI leadership views pull AIW’s segment KPIs (LR by industry/region, concentration, high-risk ratio) as the canonical source.
- **Loss Development Context**: From QBI submission detail, deep-link or embed AIW loss triangles and development factors for that segment/account to inform underwriting terms.
- **GenAI Layer**: Consolidate to one service/prompt set; QBI for submission-level rationale, AIW for portfolio/loss explanations—both using the same domain context.
- **Audit & Governance**: Every QBI decision logs AIW model version, inputs, and KPIs; AIW’s transparent calculations provide auditability and regulatory traceability.

## Minimal Operational Steps (no code changes implied)
- Define shared data contract for submissions/policies/claims.
- Stand up a lightweight gateway/contract so QBI can call AIW predict/KPI endpoints.
- Establish data flow from QBI bind events into AIW data store; AIW publishes refreshed KPIs nightly or streaming back to QBI.
- Align GenAI prompts/guardrails across both apps for consistent tone and rationale.

## Near-Term Priorities (recommend)
1) Replace QBI risk score source with AIW predictions for submission triage.
2) Wire QBI what-if pricing knobs to AIW pricing/KPI logic.
3) Power QBI portfolio dashboard from AIW segment KPIs and concentration metrics.
4) Add deep-links/embeds from QBI submission detail to AIW loss triangles and feature drivers.
