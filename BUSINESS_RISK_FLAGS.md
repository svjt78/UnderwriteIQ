# Business Risk Flags - Rule Base Documentation

## Overview

The **Business Risk Flags** are rule-based categorical indicators that identify submissions with characteristics traditionally flagged by commercial insurance underwriters. These flags are independent of the ML model predictions and represent domain knowledge from underwriting best practices.

**Purpose:**
- Provide underwriters with immediate visibility into traditional risk factors
- Complement ML-based predictions with business rules
- Enable consistent risk identification across all submissions
- Support regulatory and portfolio management requirements

**Location:** Implemented in `app/utils.py` - `generate_risk_tags()` function (lines 276-306)

---

## Rule Base Definition

The system evaluates **6 categorical rules** for every submission. Each rule represents a distinct risk factor based on underwriting domain knowledge.

---

### Rule 1: High Loss History

**Description:** Identifies submissions with excessive prior loss activity

**Logic:**
```python
if prior_losses_count > 3:
    tag = "High loss history"
```

**Trigger Condition:** More than 3 prior losses in the 5-year lookback period

**Rationale:**
- Submissions with 4+ losses demonstrate a pattern of frequent claims
- Historical loss frequency is a strong predictor of future claims
- May indicate inadequate risk controls or hazardous operations

**Example:**
- Submission with 5 prior losses in 5 years → ⚠️ **High loss history**
- Submission with 2 prior losses in 5 years → No flag

---

### Rule 2: High-Risk Industry

**Description:** Flags industries with elevated inherent risk exposure

**Logic:**
```python
high_risk_industries = ["23", "48-49", "72"]
if industry_code in high_risk_industries:
    tag = "High-risk industry"
```

**Trigger Condition:** Industry code matches one of:
- **"23"** - Construction
- **"48-49"** - Transportation & Warehousing
- **"72"** - Food Services & Accommodation

**Rationale:**
- These industries have statistically higher loss ratios
- Construction: Falls, equipment accidents, project risks
- Transportation: Vehicle accidents, cargo damage, driver injuries
- Food Services: Slips/falls, burns, food-borne illness liability

**NAICS Code Mapping:**
| Code | Industry | Key Risk Factors |
|------|----------|------------------|
| 23 | Construction | Fall hazards, heavy equipment, project complexity |
| 48-49 | Transportation & Warehousing | Vehicle accidents, cargo loss, driver injuries |
| 72 | Food Services & Accommodation | Premises liability, food safety, guest injuries |

**Example:**
- Transportation company (code "48-49") → ⚠️ **High-risk industry**
- Professional services (code "54") → No flag

---

### Rule 3: CAT-Exposed Region

**Description:** Identifies submissions in catastrophe-prone geographic areas

**Logic:**
```python
cat_regions = ["Southeast", "Southwest"]
if region in cat_regions:
    tag = "CAT-exposed region"
```

**Trigger Condition:** Region is one of:
- **Southeast** - Hurricane exposure zones (FL, GA, SC, NC, VA)
- **Southwest** - Tornado/severe weather zones (TX, OK, KS, etc.)

**Rationale:**
- These regions have elevated catastrophic event risk
- Hurricanes cause property damage, business interruption, liability
- Tornadoes and severe weather create similar exposures
- CAT exposure affects pricing, capacity, and reinsurance needs

**Regional Hazard Mapping:**
| Region | Primary CAT Perils | Typical Impact |
|--------|-------------------|----------------|
| Southeast | Hurricanes, flooding, wind | Property damage, BI, supply chain disruption |
| Southwest | Tornadoes, hail, severe storms | Property damage, equipment loss |

**Example:**
- Business in Florida (Southeast) → ⚠️ **CAT-exposed region**
- Business in Oregon (West) → No flag

---

### Rule 4: Large Workforce

**Description:** Flags submissions with significant employee exposure

**Logic:**
```python
if employees > 500:
    tag = "Large workforce"
```

**Trigger Condition:** More than 500 employees

**Rationale:**
- Larger workforces increase workers' compensation exposure
- More employees = higher probability of workplace injuries
- Requires sophisticated safety programs and risk management
- Administrative complexity in claims management

**Example:**
- Manufacturing facility with 750 employees → ⚠️ **Large workforce**
- Small business with 50 employees → No flag

---

### Rule 5: High Severity Losses

**Description:** Identifies submissions with major historical loss events

**Logic:**
```python
if prior_losses_incurred > 200000:
    tag = "High severity losses"
```

**Trigger Condition:** Total prior losses incurred exceeds $200,000 (5-year period)

**Rationale:**
- High severity indicates catastrophic loss potential
- Even a single large loss can signal systemic risk issues
- May indicate inadequate limits, poor risk controls, or hazardous operations
- Large losses have disproportionate impact on loss ratios

**Example:**
- Submission with $250,000 in prior losses → ⚠️ **High severity losses**
- Submission with $150,000 in prior losses → No flag

**Note:** This rule triggers on cumulative incurred, regardless of loss count. One $250K loss will trigger this flag.

---

### Rule 6: Critical Risk Level

**Description:** Flags submissions with ML risk scores indicating extreme risk

**Logic:**
```python
if risk_score > 80:
    tag = "Critical risk level"
```

**Trigger Condition:** ML-predicted risk score exceeds 80 (out of 100)

**Rationale:**
- Risk scores above 80 indicate very high expected loss ratios (typically > 0.90)
- Represents the intersection of ML prediction and business rules
- Signals need for senior underwriter review or decline consideration
- May be unprofitable at any reasonable premium level

**Risk Score Mapping:**
| Risk Score Range | Loss Ratio Range | Action |
|-----------------|------------------|--------|
| 0-40 | < 0.50 | Standard underwriting |
| 41-70 | 0.50-0.75 | Enhanced review |
| 71-80 | 0.75-0.90 | Senior review required |
| **81-100** | **> 0.90** | **⚠️ Critical risk level** |

**Example:**
- Submission with risk score 85 → ⚠️ **Critical risk level**
- Submission with risk score 75 → No flag (but still high risk)

---

## Implementation Details

### Function Signature
```python
def generate_risk_tags(submission: Dict[str, Any], risk_score: int) -> List[str]
```

### Input Parameters
- `submission`: Dictionary containing submission data fields
  - `prior_losses_count` (int)
  - `industry_code` (str)
  - `region` (str)
  - `employees` (int)
  - `prior_losses_incurred` (float)
- `risk_score`: ML-predicted risk score (0-100)

### Output
- Returns: `List[str]` of applicable risk tag labels
- Empty list `[]` if no rules trigger
- Multiple tags possible if submission meets multiple criteria

### Example Output
```python
["High-risk industry", "CAT-exposed region", "High loss history"]
```

---

## Rule Evaluation Logic

### Sequential Evaluation
All 6 rules are evaluated **independently** for every submission. The order of evaluation does not affect the outcome.

### Cumulative Flagging
A submission can trigger **multiple flags simultaneously**:
- A construction company in Florida with 4 losses could have:
  - ⚠️ High-risk industry
  - ⚠️ CAT-exposed region
  - ⚠️ High loss history

### No Flag Scenario
If no rules trigger, the UI displays:
- ✅ **No major risk flags**

---

## Usage in Application

### Backend Integration
**File:** `app/predict.py`

The function is called during risk prediction:
```python
tags = generate_risk_tags(submission.model_dump(), risk_score)
```

Tags are included in the `PredictionResponse` and `SubmissionDetailsResponse`:
```python
PredictionResponse(
    ...
    tags=tags,  # List of risk flag strings
    ...
)
```

### Frontend Display
**File:** `ui/pages/2_Details.py`

Tags are displayed in the "Business Risk Flags" section with explanatory caption:
```python
st.markdown("**Business Risk Flags:**")
st.caption("Industry and operational characteristics flagged by underwriting rules")

for tag in tags:
    st.markdown(f"- ⚠️ {tag}")
```

---

## Modifying the Rule Base

### Adding a New Rule

To add a new business risk flag:

1. **Add logic to `generate_risk_tags()` in `app/utils.py`:**
```python
# New rule: High deductible-to-premium ratio
if submission.get('desired_deductible', 0) / submission.get('base_premium', 1) > 0.5:
    tags.append("High deductible exposure")
```

2. **Document the rule** in this file (BUSINESS_RISK_FLAGS.md)

3. **Test the rule** with example submissions

4. **Restart the backend** to load the new rule

### Modifying Existing Thresholds

**Example:** Change "High loss history" threshold from 3 to 4 losses:

```python
# Before
if submission.get('prior_losses_count', 0) > 3:

# After
if submission.get('prior_losses_count', 0) > 4:
```

**Impact:** Fewer submissions will trigger this flag, reducing sensitivity

### Removing a Rule

To disable a rule, comment out or remove the logic:

```python
# Disabled: High risk industry
# if submission.get('industry_code') in high_risk_industries:
#     tags.append("High-risk industry")
```

**Note:** Removing rules reduces the information available to underwriters. Consider business impact before removal.

---

## Rule Design Principles

### 1. Actionable
Each flag should provide actionable information to underwriters:
- "High loss history" → Review loss details, request loss runs
- "CAT-exposed region" → Evaluate CAT coverage limits, consider exclusions

### 2. Objective
Rules use quantitative thresholds, not subjective judgments:
- ✅ `employees > 500`
- ❌ "company seems risky"

### 3. Business-Driven
Rules reflect underwriting domain knowledge, not ML patterns:
- Industry risk tiers based on actuarial loss data
- Geographic CAT zones based on NOAA hazard maps
- Loss thresholds based on portfolio performance

### 4. Complementary to ML
Rules identify categories the ML model might miss:
- Systemic industry risks
- Geographic catastrophe exposure
- Binary thresholds (e.g., 500 employees)

### 5. Stable
Rules should not change frequently. Stability ensures:
- Consistent underwriting decisions
- Reliable audit trails
- Predictable portfolio composition

---

## Comparison: Business Risk Flags vs. Top Predictive Factors

| Aspect | Business Risk Flags | Top Predictive Factors |
|--------|---------------------|------------------------|
| **Source** | Hardcoded business rules | ML model feature contributions |
| **Logic** | Domain knowledge, underwriting guidelines | Statistical learning from data |
| **Evaluation** | Binary yes/no for each rule | Ranked by contribution magnitude |
| **Purpose** | Identify categorical risk factors | Explain what drove the prediction |
| **Consistency** | Same rules for all submissions | Varies by submission characteristics |
| **Example** | "High-risk industry" if code = "23" | "Prior Losses Count - High impact" |

**Key Difference:**
- Business Risk Flags answer: **"What categories does this submission fall into?"**
- Top Predictive Factors answer: **"What drove the ML prediction for THIS submission?"**

---

## Audit and Compliance

### Regulatory Considerations
- Rules must be **non-discriminatory** (comply with fair lending laws)
- Industry codes must align with **NAICS** standards
- Geographic regions should be **actuarially justified**

### Documentation Requirements
- All rule changes must be **version controlled** (Git)
- Maintain **changelog** of rule modifications
- Document **rationale** for thresholds

### Testing Requirements
- **Unit tests** for each rule (test boundary conditions)
- **Integration tests** for rule combinations
- **Regression tests** when modifying thresholds

---

## Performance Considerations

### Efficiency
- Rules are evaluated **in-memory** (no database queries)
- Execution time: **< 1ms** per submission
- No external API calls required

### Caching
- Rules are stateless (no caching needed)
- Results cached at frontend layer (60s TTL)

---

## Future Enhancements

### Potential New Rules

1. **Industry-Specific Rules:**
   - "Hazmat operations" (for chemical/industrial)
   - "Fleet operations" (for transportation)
   - "Multi-state operations" (for national businesses)

2. **Financial Ratio Rules:**
   - "Low payroll-to-revenue ratio" (labor intensity)
   - "High limit-to-premium ratio" (coverage adequacy)

3. **Loss Trend Rules:**
   - "Increasing loss trend" (comparing 1st/2nd half of period)
   - "Recent large loss" (loss within last 12 months)

4. **Compliance Rules:**
   - "OSHA violations on file"
   - "EMR (Experience Mod) > 1.2"

### Dynamic Thresholds
Consider making thresholds configurable via environment variables or database:
```python
HIGH_LOSS_THRESHOLD = int(os.getenv("HIGH_LOSS_THRESHOLD", "3"))
```

### Rule Weighting
Future enhancement: Assign weights to flags for aggregate risk scoring:
```python
flag_weights = {
    "High loss history": 3.0,
    "High-risk industry": 2.0,
    "CAT-exposed region": 1.5,
    ...
}
```

---

## Version History

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.0 | 2025-01-29 | Initial rule base documentation | System |
| 1.1 | 2025-01-29 | Added critical risk level rule | System |

---

## References

- **NAICS Codes:** [https://www.census.gov/naics/](https://www.census.gov/naics/)
- **CAT Zone Maps:** NOAA National Hurricane Center, Storm Prediction Center
- **Workers Comp Loss Data:** NCCI (National Council on Compensation Insurance)
- **Underwriting Guidelines:** Internal QBI Risk Analytics standards

---

## Contact

For questions about business risk flag rules:
- **Technical Implementation:** Engineering team
- **Business Logic:** Underwriting leadership
- **Threshold Modifications:** Chief Underwriting Officer approval required

---

*Last Updated: 2025-01-29*
