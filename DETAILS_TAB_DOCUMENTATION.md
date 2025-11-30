# Details Tab - Submission Analysis & Pricing Documentation

**Audience:** Executives and Product Managers
**Purpose:** Understand how the Details tab helps underwriters analyze individual submissions and test pricing scenarios
**Last Updated:** 2025-11-28

---

## Overview

The Details tab is your "deep dive" view for any insurance submission. While the Submissions tab gives you a bird's-eye view of your entire pipeline, the Details tab lets you drill into a specific quote to understand:

- Why it has its risk score
- What factors are driving the risk
- How changing price or coverage terms affects profitability
- Whether you should proceed, adjust terms, or decline

Think of it as your underwriter's workbench—where all the analysis happens before making a decision.

---

## Page Layout

The Details tab is split into two columns:

### Left Column: Submission Analysis
- Business information and financial details
- Risk assessment with visual indicators
- Historical claims data
- Automatically generated risk flags

### Right Column: Decision Support Tools
- What-If Pricing Simulator (test different scenarios)
- AI Assistant (ask questions about the submission)

---

## Section 1: Business Details

**What you see:**
A collapsible panel showing basic information about the company requesting insurance.

**Information displayed:**
- **Business Name:** Company requesting the quote
- **Submission ID:** Unique tracking number
- **Industry:** Type of business (e.g., Construction, Retail, Healthcare)
- **Location:** State and region (e.g., California, West)
- **Coverage Type:** What kind of insurance they need (e.g., General Liability, Workers Comp)
- **Status:** Current state (Pending, Approved, Declined, etc.)
- **Class Code:** Industry-specific risk classification code

**Why it matters:**
These basics help you quickly confirm you're looking at the right submission and provide context for the risk assessment. Different industries and locations have vastly different risk profiles.

---

## Section 2: Financial Metrics

**What you see:**
Six key numbers displayed in a grid format.

### The Metrics:

| Metric | What It Means | Why It Matters |
|--------|---------------|----------------|
| **Employees** | Number of people working at the company | Larger workforces often mean more exposure to claims (especially for Workers Comp) |
| **Annual Payroll** | Total amount paid to employees per year | Higher payroll = higher premiums (it's the premium base for Workers Comp) |
| **Revenue** | Total sales/income per year | Indicates company size and stability |
| **Base Premium** | The initial quoted price | What we plan to charge before any adjustments |
| **Desired Limit** | Maximum coverage amount requested | How much we'd pay out in worst-case scenario (e.g., $2 million) |
| **Deductible** | What the customer pays before insurance kicks in | Higher deductibles = lower premiums; shows how much risk they're willing to retain |

**Business insight:**
The relationship between these numbers tells a story:
- **High payroll relative to employees** = Higher-paid workforce, potentially office work (lower physical injury risk)
- **High revenue per employee** = Efficient operation or capital-intensive business
- **High limit with low deductible** = Customer wants maximum protection (we carry more risk)

---

## Section 3: Prior Loss History

**What you see:**
A summary of the company's insurance claims over the past 5 years.

### The Three Numbers:

**1. Loss Count**
- **What it is:** Number of claims filed in the last 5 years
- **How it's used:** Predicts claim frequency
- **Example:** 0 losses = clean record; 5+ losses = concerning pattern

**2. Total Incurred**
- **What it is:** Total dollar amount paid out for all claims
- **How it's used:** Shows total claims cost
- **Example:** $150,000 over 5 years

**3. Average Severity**
- **What it is:** Average cost per claim
- **How it's calculated:** Total Incurred ÷ (Loss Count + 1)
- **Why +1?** Prevents division by zero if there are no losses
- **Example:** $150,000 ÷ 6 claims = $25,000 per claim

**Understanding the pattern:**
- **Frequency vs. Severity:** Would you rather insure a business with 10 small claims ($5,000 each) or 1 large claim ($50,000)? Often the frequent small claims indicate systemic safety issues.
- **Clean record:** Zero losses is good, but if they're a new business, there's less historical data to predict from.
- **Trending:** Are losses increasing or decreasing? (Not shown on this page, but important context)

### Risk Categorization

The system automatically groups submissions into buckets:

**Frequency Buckets:**
- **Low Frequency:** 0 claims in 5 years (clean record)
- **Medium Frequency:** 1-3 claims
- **High Frequency:** 4+ claims (pattern of issues)

**Severity Buckets:**
- **Low Severity:** Average claim under $25,000
- **Medium Severity:** Average claim $25,000-$75,000
- **High Severity:** Average claim over $75,000

**Business use case:**
A business with low frequency but high severity might need help identifying catastrophic risk exposures. High frequency with low severity might need safety training programs as a condition of coverage.

---

## Section 4: Risk Assessment

This is where the system's machine learning analysis comes together visually.

### A. Risk Score Badge

**What you see:**
A large, color-coded badge displaying the risk score (0-100) and risk level.

**The Three Risk Levels:**

| Score Range | Level | Color | What It Means |
|-------------|-------|-------|---------------|
| 0-40 | **Low Risk** | 🟢 Green | Safe to underwrite at standard rates |
| 41-70 | **Medium Risk** | 🟡 Orange | Proceed with caution; consider rate adjustments |
| 71-100 | **High Risk** | 🔴 Red | Requires enhanced pricing or possible declination |

**How the score is calculated:**

The system uses a machine learning model to predict the **Loss Ratio** (what percentage of premium will be paid out as claims), then converts it to a 0-100 risk score.

**The conversion formula works in three ranges:**

1. **Low Risk (Predicted Loss Ratio < 50%):**
   - Formula: (Loss Ratio ÷ 0.50) × 40
   - Example: 25% loss ratio → (0.25 ÷ 0.50) × 40 = **Risk Score 20**

2. **Medium Risk (Predicted Loss Ratio 50%-75%):**
   - Formula: 40 + ((Loss Ratio - 0.50) ÷ 0.25) × 30
   - Example: 62.5% loss ratio → 40 + ((0.625 - 0.50) ÷ 0.25) × 30 = **Risk Score 55**

3. **High Risk (Predicted Loss Ratio > 75%):**
   - Formula: 70 + ((Loss Ratio - 0.75) ÷ 0.75) × 30 (capped at 100)
   - Example: 100% loss ratio → 70 + ((1.00 - 0.75) ÷ 0.75) × 30 = **Risk Score 80**

**Why this matters:**
The risk score is your quick decision-making tool. If you see a red badge, you immediately know this submission needs senior underwriter review before approval.

---

### B. Key Risk Metrics

**Expected Loss Ratio:**
- **What it shows:** The predicted percentage of premium that will be paid out as claims
- **Target:** 70% or below is generally healthy
- **Example:** 0.65 (65%) means we expect to pay $65 in claims for every $100 in premium collected
- **Profitability:** The remaining 35% covers expenses (~25%) and profit (~10%)

**Frequency Bucket:**
- Shows if this submission has a clean record (Low) or history of claims (Medium/High)

**Severity Bucket:**
- Shows if past claims were small (Low), moderate (Medium), or catastrophic (High)

---

### C. Risk Tags (Dynamic Flags)

**What you see:**
Colored badges that automatically appear based on submission characteristics.

**Common risk tags and what triggers them:**

| Tag | Appears When | What It Means |
|-----|--------------|---------------|
| 🔴 **High Loss History** | More than 3 claims in 5 years | Pattern of frequent claims |
| 🔴 **High-Risk Industry** | Industry code 23, 48-49, or 72 | Construction, Transportation, or Food Service |
| 🟡 **CAT-Exposed Region** | Located in Southeast or Southwest | Hurricane, earthquake, or wildfire exposure |
| 🟡 **Large Workforce** | More than 500 employees | Higher absolute exposure to claims |
| 🔴 **High Severity Losses** | Prior losses over $200,000 | History of major claims |
| 🔴 **Critical Risk** | Risk score above 80 | Extreme risk level |

**How to use these tags:**
These are red flags that highlight specific risk factors requiring attention. For example:
- **CAT-Exposed Region** might mean you need to check if they have adequate property protection measures
- **High-Risk Industry** might require specialized underwriting expertise
- **Large Workforce** might need review of their safety programs

---

### D. Top Risk Drivers

**What you see:**
A ranked list of the top 3 factors contributing to this submission's risk score.

**Common risk drivers (ranked by importance):**

1. **Prior Losses Count** (Strongest predictor)
   - The number of historical claims is the #1 indicator of future claims

2. **Industry Type**
   - Some industries are inherently riskier (construction vs. accounting)

3. **Payroll Size**
   - Larger payrolls mean more employees and more exposure

4. **Revenue & Company Size**
   - Larger operations have different risk profiles

5. **Loss Severity History**
   - How expensive past claims were

6. **Geographic Location**
   - Regional factors (weather, legal environment, labor costs)

**Business use case:**
If "Prior Losses Count" is the top driver, you know the claims history is the main concern. You might require evidence of corrective actions (new safety programs, equipment upgrades) before proceeding.

---

## Section 5: What-If Pricing Simulator

**Purpose:** Test different pricing and coverage scenarios to find the optimal balance between competitiveness and profitability.

### How It Works

This interactive tool lets you adjust three key variables and immediately see the impact on risk and profitability.

### The Three Adjustable Parameters:

**1. Rate Multiplier (0.8 to 1.2)**
- **What it does:** Adjusts the premium up or down
- **0.8 = 20% discount** (e.g., $100,000 premium becomes $80,000)
- **1.0 = Keep current price** ($100,000 stays $100,000)
- **1.2 = 20% increase** ($100,000 becomes $120,000)

**When to adjust:**
- Decrease (0.8-0.9): To compete for low-risk, desirable customers
- Increase (1.1-1.2): To maintain profitability on higher-risk submissions

**2. Deductible**
- **Options:** $1,000 / $2,500 / $5,000 / $10,000 / $25,000 / $50,000
- **What it does:** Changes how much the customer pays before insurance covers claims
- **Higher deductible = Lower premium:** The customer retains more risk, so we charge less

**When to adjust:**
- Increase deductible if customer is price-sensitive and willing to retain more risk
- Lower deductible if customer wants first-dollar coverage (and will pay for it)

**3. Coverage Limit**
- **Options:** $500,000 / $1,000,000 / $2,000,000 / $5,000,000 / $10,000,000
- **What it does:** Sets the maximum we'll pay for a claim
- **Higher limit = Higher premium:** We're taking on more potential exposure

**When to adjust:**
- Increase if customer has significant assets to protect or contractual requirements
- Decrease if current limit seems excessive for their operation size

---

### What Happens When You Click "Calculate Impact"

The system runs a new prediction through the machine learning model with your adjusted parameters. Here's what it does behind the scenes:

**Step 1: Recalculate Premium**
```
Adjusted Premium = Original Premium × Rate Multiplier
```
Example: $100,000 × 1.1 = $110,000

**Step 2: Update Coverage Features**
The model recalculates key ratios:
- **Limit-to-Deductible Ratio** = Coverage Limit ÷ Deductible
- Example: $2,000,000 ÷ $10,000 = 200
- Higher ratio = Customer wants more coverage relative to retention

**Step 3: Predict New Loss Ratio**
The machine learning model analyzes the adjusted submission with the new premium, limit, and deductible to predict the expected loss ratio.

**Step 4: Recalculate Risk Score**
Converts the new loss ratio to a 0-100 risk score using the formula explained earlier.

**Step 5: Generate Recommendation**
The system provides one of three recommendations based on the results.

---

### The Three Possible Recommendations

**🟢 PROCEED**

**When you see this:**
- Expected Loss Ratio ≤ 70%
- Risk Score ≤ 70
- OR Loss Ratio within 5% of target (up to 75%)

**What it means:**
The adjusted pricing and terms are within acceptable parameters. You can move forward with confidence.

**Example rationale:**
"The expected loss ratio of 68% is within acceptable parameters with a medium risk score of 52. Premium pricing provides adequate margin. Recommend proceeding with these terms."

---

**🟡 MODIFY TERMS**

**When you see this:**
- Loss Ratio between 70% and 85%
- OR Risk Score > 70 AND adjusted premium < original premium
- OR general borderline cases

**What it means:**
The submission is viable but needs adjustment to be profitable. The system often suggests a specific rate increase.

**Example rationale:**
"The expected loss ratio of 77% exceeds the target of 70%. Recommend increasing rate by approximately 10% or adjusting coverage terms to bring loss ratio within acceptable range."

**Action items:**
- Increase rate multiplier (e.g., from 1.0 to 1.1)
- Increase deductible (customer retains more risk)
- Decrease coverage limit (reduce our exposure)
- Add exclusions or special conditions

---

**🔴 DECLINE**

**When you see this:**
- Expected Loss Ratio > 85%
- OR Risk Score > 85

**What it means:**
Even with adjustments, this submission is likely to lose money. The risk is too high to proceed at any competitive price.

**Example rationale:**
"The expected loss ratio of 92% significantly exceeds acceptable thresholds. Combined with a critical risk score of 88 and concerning prior loss history, recommend declining this submission."

**What to do:**
- Politely decline the submission
- Potentially suggest the customer seek coverage in the surplus/excess market
- Document the decision for regulatory compliance

---

### Output Metrics Displayed

After clicking "Calculate Impact," you'll see:

| Metric | What It Shows |
|--------|---------------|
| **Original Premium** | The base quote before your adjustments |
| **Adjusted Premium** | The new premium with your multiplier applied |
| **Premium Delta** | The dollar difference (shown in green/red) |
| **Risk Score** | Updated risk level based on new terms |
| **Expected Loss Ratio** | Predicted claims as % of adjusted premium |
| **Recommendation** | Proceed / Modify Terms / Decline |
| **Rationale** | Plain-English explanation of the recommendation |

---

## Section 6: AI Assistant

**Purpose:** Get natural language explanations about the submission in plain English.

### How It Works

The AI Assistant uses OpenAI's GPT-3.5 model to analyze the submission data and answer questions in conversational language.

### Pre-Loaded Questions (One-Click)

**1. "Why is the risk score high?"**
- Explains the specific factors driving the risk assessment
- Useful when you need to justify pricing to a prospect

**2. "What are the key risk drivers?"**
- Lists and ranks the most important risk factors
- Helps you focus on what matters most

**3. "How can we reduce the loss ratio?"**
- Suggests practical changes to improve profitability
- Examples: Increase deductible, add exclusions, require safety measures

**4. "Should we proceed with this submission?"**
- Provides a holistic recommendation considering all factors
- Includes pros and cons

### Custom Questions

You can also type your own questions:
- "What safety improvements should we require?"
- "How does this compare to our typical construction risk?"
- "What would happen if we increased the deductible to $25,000?"
- "Is this industry code particularly risky?"

### How AI Generates Answers

**Behind the scenes:**
1. Your question is sent to the backend API along with the submission ID
2. The system retrieves all submission details (financials, loss history, risk score, etc.)
3. This data is formatted into a context prompt for the AI
4. OpenAI's GPT-3.5-turbo model generates a response based on the data and insurance domain knowledge
5. The answer is displayed in the chat-style interface

**Important note:**
The AI is analyzing the specific submission data, not making up information. It's reading the same numbers you see on the page but explaining them in conversational language.

---

## Understanding the Machine Learning Model

The risk predictions you see are powered by a **LightGBM Gradient Boosting** machine learning model. Here's what you need to know:

### What the Model Predicts

**Primary output:** Expected Loss Ratio
- The model predicts what percentage of premium will be paid out as claims
- This is then converted to the 0-100 risk score

### What the Model Looks At (15 Key Factors)

The model doesn't just look at the raw submission data—it creates "engineered features" that are more predictive:

**1. Company Size (Log-Transformed)**
- Log of payroll, revenue, and employee count
- Why log? It handles the huge range from 5-person shops to 500-person companies fairly
- Example: A company with 100 employees is much more similar to one with 200 than a 5-person company is to a 50-person company

**2. Efficiency Metrics**
- **Payroll per Employee** = Total Payroll ÷ Number of Employees
  - Higher = Better-paid workforce (often safer, less physical work)
- **Revenue per Employee** = Total Revenue ÷ Number of Employees
  - Higher = More efficient or capital-intensive operation

**3. Loss History Metrics**
- **Prior Loss Severity** = Total Incurred ÷ (Loss Count + 1)
  - Average cost per claim
- **Loss Frequency** = Loss Count ÷ 5
  - Claims per year over the 5-year window

**4. Coverage Structure**
- **Limit-to-Deductible Ratio** = Coverage Limit ÷ Deductible
  - Higher ratio = Customer wants more coverage protection
  - Example: $2M limit ÷ $5K deductible = 400
  - Lower ratio might indicate cost-conscious customer willing to retain risk

**5. Categorical Factors (Encoded)**
- Industry type (construction, retail, healthcare, etc.)
- Geographic region (Northeast, Southeast, West, etc.)
- State (California, Texas, New York, etc.)
- Coverage type (General Liability, Workers Comp, etc.)
- Class code (specific risk classification)

### Most Important Predictors (Ranked)

The model has learned that these factors matter most:

1. **Prior Losses Count** (Importance: 850) - Far and away the strongest predictor
2. **Log Payroll** (720) - Size and wage levels matter
3. **Industry Code** (650) - Some industries are inherently riskier
4. **Prior Loss Severity** (580) - How expensive past claims were
5. **Log Revenue** (520) - Company size and stability
6. **Region** (450) - Geographic risk factors
7. **Loss Frequency** (380) - How often claims occur
8. **Coverage Type** (310) - Different products have different loss patterns
9. **Limit/Deductible Ratio** (250) - Coverage structure
10. **Log Employees** (180) - Workforce size

**Business insight:**
The model has essentially learned that **past behavior is the best predictor of future behavior**. A company's claims history is 1.5x more important than even their industry type or size.

---

## Recommendation Decision Logic

Here's exactly how the system decides whether to recommend Proceed, Modify Terms, or Decline:

### Decision Tree

```
If Loss Ratio > 85%
  → DECLINE (too high to be profitable)

If Risk Score > 85
  → DECLINE (critically high risk)

If Loss Ratio > 70% AND Loss Ratio ≤ 85%
  → MODIFY TERMS (exceeds target, suggest ~X% rate increase)
  → Rate increase suggestion = ((LR ÷ 0.70) - 1) × 100%
  → Example: LR of 77% → ((0.77 ÷ 0.70) - 1) × 100 = 10% increase

If Risk Score > 70 AND Adjusted Premium < Original Premium
  → MODIFY TERMS (high risk with discount is bad business)

If Loss Ratio ≤ 70% AND Risk Score ≤ 70
  → PROCEED (within acceptable parameters)

If Loss Ratio ≤ 75% (within 5% of target)
  → PROCEED (slightly above target but acceptable)

Otherwise
  → MODIFY TERMS (default safe choice)
```

### The 70% Target Explained

**Why is 70% the target loss ratio?**

In commercial insurance, every premium dollar is typically split like this:
- **~70%:** Claims paid out (loss ratio)
- **~25%:** Operating expenses (salaries, technology, overhead)
- **~5%:** Profit margin

**Going above 70%:**
- 75% = Tight margins (3% profit instead of 5%)
- 80% = Breakeven territory (zero profit)
- 85%+ = Losing money on the business

**Going below 70%:**
- 65% = Healthy profit margin (10% instead of 5%)
- 60% = Very profitable (but are we overpricing and losing to competition?)

**The balancing act:**
You want loss ratios as low as possible (more profit), but if you price too high, you lose to competitors. The sweet spot is usually 60-70% for sustainable, competitive pricing.

---

## Key Thresholds & Guidelines

**Risk Score Thresholds:**
- 0-40: Low Risk (Standard approval)
- 41-70: Medium Risk (May need rate adjustment)
- 71-85: High Risk (Enhanced pricing required)
- 86-100: Critical Risk (Strong decline consideration)

**Loss Ratio Thresholds:**
- Below 60%: Very profitable (but check if overpriced)
- 60-70%: Target range (healthy business)
- 70-75%: Acceptable with caution (thin margins)
- 75-85%: Requires rate increase (unprofitable at current price)
- Above 85%: Strong decline (will lose money)

**Rate Multiplier Guidelines:**
- 0.80-0.90: Discounting for preferred/low-risk customers
- 0.90-1.00: Slight discount for competitive positioning
- 1.00: Base rate (as initially quoted)
- 1.00-1.10: Modest increase for acceptable risk
- 1.10-1.20: Significant increase for higher risk
- Above 1.20: Customer will likely shop elsewhere; consider decline instead

**Deductible Strategy:**
- $1,000-$2,500: Full coverage, higher premium
- $5,000-$10,000: Standard range for most businesses
- $25,000-$50,000: Large businesses retaining significant risk for lower premiums

**Coverage Limit Guidance:**
- $500,000-$1M: Small businesses, low exposure
- $1M-$2M: Standard coverage for mid-size operations
- $2M-$5M: Larger operations or higher contractual requirements
- $5M-$10M: Major corporations or high-liability industries

---

## Typical Workflow Using the Details Tab

Here's how an underwriter typically uses this page:

### Step 1: Initial Review (30 seconds)
1. Select submission from dropdown
2. Glance at risk score badge—if green, quick review; if red, careful analysis
3. Check risk tags for any immediate red flags

### Step 2: Deep Analysis (2-3 minutes)
1. Review financial metrics—do they make sense for the industry?
2. Examine loss history—any concerning patterns?
3. Read risk drivers—what's causing the risk score?
4. Check if recommendation aligns with your gut feel

### Step 3: Scenario Testing (1-2 minutes)
1. Open What-If Pricing Simulator
2. Try different rate multipliers to find profitable pricing
3. Test higher deductibles if customer is price-sensitive
4. Review adjusted recommendations

### Step 4: Decision Making
1. If "Proceed"—review one more time and approve
2. If "Modify Terms"—prepare counteroffer with adjusted pricing or terms
3. If "Decline"—document reason and send declination notice

### Step 5: Optional - Get AI Insights
1. Use AI Assistant for talking points (e.g., "Why is risk score high?" for customer conversation)
2. Ask clarifying questions if unsure about specific factors

**Total time:** 5-10 minutes per submission (vs. 20-30 minutes with manual analysis)

---

## Data Sources & Updates

**Where the data comes from:**
- Submission data is stored in `/data/submissions_with_predictions.csv`
- Machine learning model stored in `/app/model.pkl`
- Data is cached for 60 seconds to improve performance

**How data is updated:**
- New submissions are added via data pipeline (batch upload or API integration)
- Model predictions are generated when submissions are first loaded
- Risk scores and recommendations are recalculated on-demand in the pricing simulator

---

## Integration with Other Tabs

**From Submissions Tab:**
- Click on any submission in the queue to jump to Details tab
- The submission is automatically pre-selected for you

**To Portfolio Tab:**
- View how this submission fits into overall portfolio
- See if you're over-concentrated in this industry or region

**To Model Insights Tab:**
- Understand why the model makes its predictions
- See feature importance rankings and validation metrics

---

## Frequently Asked Questions

**Q: Can I override the recommendation?**
Yes! The system provides guidance, but underwriters have final authority. You might proceed on a "Modify Terms" if you have additional information (like recent safety improvements not in the data).

**Q: Why does changing the deductible barely affect the risk score?**
The risk score primarily reflects claim likelihood and severity, not premium amount. Higher deductibles lower the premium but don't fundamentally change how risky the business is.

**Q: What if the AI Assistant gives a wrong answer?**
The AI is generating explanations based on the data, but it's not a decision-making tool. Always verify recommendations against your underwriting guidelines and expertise.

**Q: How accurate is the loss ratio prediction?**
The model has been validated on historical data. Check the Model Insights tab for accuracy metrics. Remember, it's a prediction, not a guarantee—past performance doesn't guarantee future results.

**Q: Can I save my pricing scenarios?**
Currently, scenarios are not saved. Consider exporting the submission data or taking notes on your recommended terms.

---

## Best Practices

**DO:**
- ✅ Use the risk score as a starting point, not the final word
- ✅ Test multiple pricing scenarios before making a final decision
- ✅ Read the AI explanations for talking points when discussing with customers
- ✅ Pay attention to risk tags—they highlight important factors
- ✅ Consider the complete picture: risk, pricing, and business strategy

**DON'T:**
- ❌ Blindly follow recommendations without understanding the risk
- ❌ Ignore high loss history just because other metrics look good
- ❌ Over-discount low-risk submissions (leave some profit margin)
- ❌ Approve critically high-risk submissions just to hit volume targets
- ❌ Forget to document your decision rationale

---

## Key Definitions

**Loss Ratio:** Claims paid ÷ Premium collected. Target is 70% or below.

**Risk Score:** A 0-100 scale predicting loss likelihood. Higher = riskier.

**Rate Multiplier:** Adjustment factor applied to base premium. 1.1 = 10% increase.

**Deductible:** Amount customer pays before insurance coverage begins.

**Coverage Limit:** Maximum amount insurance will pay for a covered loss.

**Expected Loss Ratio:** Model's prediction of what the loss ratio will be.

**Prior Loss Severity:** Average dollar amount per claim = Total Incurred ÷ Loss Count.

**Loss Frequency:** Number of claims per year = Loss Count ÷ 5 years.

**Feature Engineering:** Creating predictive metrics from raw data (like payroll per employee).

---

## Technical References

For developers and technical staff, implementation details can be found in:
- Frontend: `ui/pages/2_Details.py`
- Pricing API: `app/pricing.py`
- AI Explanations: `app/explain.py`
- Submission Data API: `app/portfolio.py`
- Model & Utilities: `app/utils.py`
- Data Schemas: `app/schemas.py`

---

## Questions & Support

**For questions about:**
- **Using the Details tab:** Contact Training or Underwriting Leadership
- **Pricing decisions:** Contact Senior Underwriters or Chief Underwriting Officer
- **System issues or bugs:** Contact IT Support or Product Team
- **Model accuracy:** Contact Analytics Team
- **AI explanations:** Contact Data Science Team

---

**Remember:** The Details tab is a decision support tool, not a decision replacement. Your underwriting expertise, combined with the system's analytics, creates the best outcomes for both profitability and customer satisfaction.
