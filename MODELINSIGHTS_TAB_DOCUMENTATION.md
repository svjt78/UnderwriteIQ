# Model Insights Tab - ML Model Transparency Documentation

**Audience:** Executives and Product Managers
**Purpose:** Understand how the AI/ML model makes predictions and validate its accuracy
**Last Updated:** 2025-11-28

---

## Overview

The Model Insights tab is your window into how the artificial intelligence works behind the scenes. While other tabs show you *what* the system predicts (risk scores, loss ratios), this tab shows you *how* it makes those predictions and *how reliable* those predictions are.

**Why this matters:**
- **Trust:** See evidence that the model is working correctly
- **Regulatory compliance:** Demonstrate model transparency for audits
- **Business decisions:** Understand which factors drive risk so you can improve underwriting
- **Continuous improvement:** Identify when the model needs retraining

Think of this as your "trust but verify" dashboard—the place where you validate that the AI is doing what it should.

---

## Key Questions This Tab Answers

1. **What factors does the model use to predict risk?** → See Feature Importance
2. **Is the model accurate?** → See Model Performance metrics
3. **Are predictions well-calibrated?** → See Calibration Plot
4. **Does it make sense by risk level?** → See Risk Band Performance
5. **What's the overall prediction pattern?** → See Distribution Analysis

---

## Section 1: Model Overview (At-a-Glance)

**What you see:**
Four key facts about the machine learning model displayed in a card format.

### The Four Facts:

**1. Model Type: LightGBM**
- **What it is:** LightGBM (Light Gradient Boosting Machine) is a modern machine learning algorithm
- **Why this was chosen:** Fast, accurate for tabular insurance data, industry-standard for actuarial modeling
- **What it does:** Learns patterns from historical data to predict future loss ratios
- **In simple terms:** Think of it as an extremely sophisticated calculator that learned from 400 past insurance quotes to predict how risky new quotes will be

**2. Training Samples: 400**
- **What it means:** The model learned from 400 historical insurance submissions
- **Is this enough?** For a proof-of-concept, yes. For production, you'd want thousands.
- **Why it matters:** More training data = more reliable predictions

**3. Features: 15**
- **What it means:** The model looks at 15 different characteristics to make predictions
- **Examples:** Prior claims count, payroll size, industry type, geographic region
- **Why 15?** Enough to capture important patterns, not so many that the model gets confused

**4. Target: Loss Ratio**
- **What it means:** The model predicts the loss ratio (claims paid ÷ premium collected)
- **Then what?** This loss ratio gets converted to a 0-100 risk score for easier interpretation
- **Goal:** Predict which submissions will have loss ratios above 70% (unprofitable)

---

## Section 2: Feature Importance (What the Model Looks At)

**What you see:**
A horizontal bar chart showing the top 10 factors the model uses, ranked by importance.

### How to Read This Chart

**Longer bar = More important to the model's predictions**

The numbers (like 850, 720, etc.) are "importance scores"—higher means the model relies on this factor more heavily.

### The Top 10 Features Explained

**1. Prior Losses Count (Importance: 850) 🥇**
- **What it is:** Number of insurance claims filed in the past 5 years
- **Why it's #1:** Past behavior is the best predictor of future behavior
- **Example:** A business with 5 prior claims is much riskier than one with 0 claims
- **Business insight:** This validates what experienced underwriters already know—claims history matters most

**2. Log Payroll (Importance: 720) 🥈**
- **What it is:** Total employee wages (mathematically transformed using logarithm)
- **Why logarithm?** Captures that doubling from $1M to $2M in payroll is similar to doubling from $5M to $10M
- **Why it matters:** Larger payrolls = more workers = more exposure to claims (especially Workers Comp)
- **Example:** A $10M payroll company is inherently higher risk than a $500K payroll company

**3. Industry Code (Importance: 650) 🥉**
- **What it is:** The type of business (Construction, Healthcare, Retail, etc.)
- **Why it matters:** Some industries are inherently riskier
- **Example:** Construction (building sites, heavy machinery) has higher risk than Accounting (offices, desks)
- **Business insight:** You can't ignore industry when pricing—a $1M Construction quote needs different pricing than a $1M Retail quote

**4. Prior Loss Severity (Importance: 580)**
- **What it is:** Average dollar amount per historical claim
- **Formula:** Total claims paid ÷ Number of claims
- **Why it matters:** Predicts how expensive future claims might be
- **Example:** A business averaging $50K per claim is riskier than one averaging $5K per claim

**5. Log Revenue (Importance: 520)**
- **What it is:** Annual business revenue (logarithm-transformed)
- **Why it matters:** Indicates business size, stability, and scale
- **Example:** A $20M revenue company is generally more stable than a $500K revenue startup

**6. Region (Importance: 450)**
- **What it is:** Geographic location (Northeast, Southeast, West, etc.)
- **Why it matters:** Different regions have different risk profiles
- **Example:**
  - Southeast: Hurricane exposure
  - West: Earthquake and wildfire risk
  - Midwest: Tornado exposure
  - Northeast: Higher labor costs affecting claim severity

**7. Loss Frequency (Importance: 380)**
- **What it is:** Average number of claims per year
- **Formula:** Prior losses count ÷ 5 years
- **Why it matters:** Frequent claims indicate systemic safety issues
- **Example:** 1 claim per year (frequency = 0.2) vs. 3 claims per year (frequency = 0.6)

**8. Coverage Type (Importance: 310)**
- **What it is:** Type of insurance (General Liability, Workers Comp, etc.)
- **Why it matters:** Different coverage types have different loss patterns
- **Example:** Workers Comp claims are frequent but moderate; General Liability claims are rare but potentially catastrophic

**9. Limit Deductible Ratio (Importance: 250)**
- **What it is:** Coverage limit ÷ Deductible amount
- **Formula:** $2M limit ÷ $10K deductible = 200 ratio
- **Why it matters:** Higher ratios = customer wants more coverage protection
- **Insight:** Risk-averse customers (high ratio) might indicate they know they have exposure

**10. Log Employees (Importance: 180)**
- **What it is:** Number of workers (logarithm-transformed)
- **Why it matters:** More employees = more exposure to workplace injuries
- **Example:** 500 employees have 10x more injury exposure than 50 employees

### What This Ranking Tells You

**The pattern:** Historical behavior (claims count, severity, frequency) dominates the top 4 spots
**The takeaway:** The model has learned what experienced underwriters already know—the best predictor of future claims is past claims

**Business application:**
- When talking to prospects with high risk scores, focus your questions on #1-3 (prior losses, payroll, industry)
- These are the factors driving their risk assessment
- If they've improved safety programs since prior losses, document it—the model doesn't know about improvements

---

## Section 3: Model Calibration (Is It Accurate?)

**What you see:**
A scatter plot showing predicted loss ratios vs. actual loss ratios.

### How to Read This Chart

**X-Axis (Horizontal):** What the model predicted
**Y-Axis (Vertical):** What actually happened

**The red diagonal line:** Perfect calibration (predicted = actual)

**The blue dots:** Each represents a group of submissions
- Dot size = How many submissions in that group
- Position shows predicted vs. actual

### What "Well-Calibrated" Looks Like

**🟢 Good Calibration:**
- Blue dots cluster near the red line
- Example: Model predicts 0.65 LR → Actual is 0.63 LR (very close!)

**🔴 Poor Calibration:**
- Blue dots far from the red line
- Example: Model predicts 0.60 LR → Actual is 0.80 LR (ouch!)

### The Calibration Error Metric

Below the chart, you'll see a number like: **"Calibration Error (MAE): 0.04"**

**What MAE means:** Mean Absolute Error
**How to interpret:**
- **0.04** = On average, predictions are off by 4 percentage points
- Example: Model predicts 0.70 LR, actual is anywhere from 0.66 to 0.74
- **Rule of thumb:**
  - MAE < 0.05: Excellent calibration
  - MAE 0.05-0.10: Good calibration
  - MAE 0.10-0.15: Acceptable calibration
  - MAE > 0.15: Poor calibration (model needs retraining)

### Why Calibration Matters

**Scenario 1: Well-calibrated model (MAE = 0.04)**
- Model says 0.72 LR → You can trust it's around 0.68-0.76
- Safe to use for pricing decisions
- **Business impact:** Confident pricing, accurate reserves

**Scenario 2: Poorly calibrated model (MAE = 0.20)**
- Model says 0.70 LR → Could actually be anywhere from 0.50 to 0.90
- Dangerous to use for decisions
- **Business impact:** Mispricing, unexpected losses, regulatory issues

### Business Use Case

**Question:** "Can I trust this model's predictions?"
**Answer from calibration plot:**
- If dots hug the red line and MAE < 0.10 → **Yes, use it confidently**
- If dots scatter wildly and MAE > 0.15 → **No, request model retraining**

---

## Section 4: Risk Band Performance (Does It Make Sense?)

**What you see:**
A table and two bar charts breaking down performance by risk level (Low, Medium, High).

### The Performance Table

Shows five key metrics for each risk band:

| Risk Band | Count | Avg Actual LR | Avg Predicted LR | Avg Premium | Total Premium |
|-----------|-------|---------------|------------------|-------------|---------------|
| Low (0-40) | 245 | 0.58 | 0.56 | $85,000 | $20,825,000 |
| Medium (41-70) | 192 | 0.68 | 0.67 | $95,000 | $18,240,000 |
| High (71-100) | 63 | 0.82 | 0.84 | $105,000 | $6,615,000 |

### What Each Column Means

**Count:**
- How many submissions fall into this risk band
- **Healthy portfolio:** Majority in Low-Medium, <20% in High

**Avg Actual LR:**
- The true loss ratio for submissions in this band (from historical data)
- What actually happened

**Avg Predicted LR:**
- What the model predicted for this band
- Should be close to "Avg Actual LR" if model is working

**Avg Premium:**
- Average policy size in this band
- Often higher-risk = higher premium (more exposure)

**Total Premium:**
- Sum of all premiums in this band
- Shows where your revenue is concentrated

### What to Look For

**🟢 Good Sign: Clear Separation**
```
Low Risk:    Avg Actual LR = 0.58
Medium Risk: Avg Actual LR = 0.68
High Risk:   Avg Actual LR = 0.82
```
Each band has progressively higher loss ratios → Model is correctly separating risk levels

**🔴 Red Flag: No Separation**
```
Low Risk:    Avg Actual LR = 0.70
Medium Risk: Avg Actual LR = 0.71
High Risk:   Avg Actual LR = 0.69
```
Risk bands have similar loss ratios → Model isn't working, just randomly assigning scores

**🟢 Good Sign: Predicted ≈ Actual**
```
Risk Band: Medium
Avg Predicted LR: 0.67
Avg Actual LR:    0.68
Difference:       0.01 (very close!)
```

**🔴 Red Flag: Predicted ≠ Actual**
```
Risk Band: High
Avg Predicted LR: 0.75
Avg Actual LR:    0.92
Difference:       0.17 (way off!)
```
Model is underestimating high-risk submissions → You're underpricing risky business

### The Two Charts Explained

**Chart 1: Count by Risk Band (Vertical Bars)**
- Shows how many submissions in Low (green), Medium (orange), High (red)
- **Ideal:** Pyramid shape (lots of green, some orange, little red)
- **Warning:** Inverted pyramid (little green, lots of red)

**Chart 2: Loss Ratio by Risk Band (Grouped Bars)**
- Blue bars: Actual loss ratio
- Orange bars: Predicted loss ratio
- Red dashed line: 0.70 target

**What to look for:**
- Blue and orange bars should be similar height (predicted ≈ actual)
- Bars should increase from left to right (Low < Medium < High)
- High risk band should be above the red line (>0.70)

### Business Use Cases

**Scenario 1: High risk band shows Actual LR = 0.92, Predicted LR = 0.75**
- **Problem:** Model underestimates high-risk accounts by 17 points
- **Impact:** You're likely underpricing high-risk submissions and losing money
- **Action:** Review pricing for high-risk accounts (scores >70); consider rate increases

**Scenario 2: All three bands cluster around 0.70 LR**
- **Problem:** Model isn't differentiating risk effectively
- **Impact:** You're treating safe and risky accounts the same
- **Action:** Retrain model with more data or different features

**Scenario 3: Low = 0.58, Medium = 0.68, High = 0.83 (clean separation)**
- **Status:** Model is working correctly
- **Action:** Continue using for underwriting decisions

---

## Section 5: Prediction Distribution Analysis

**What you see:**
Two histograms showing the spread of predictions across your portfolio.

### Histogram 1: Predicted Loss Ratio Distribution

**What it shows:**
How many submissions the model predicted at each loss ratio level.

**X-Axis:** Predicted loss ratio (0.0 to 1.5+)
**Y-Axis:** Number of submissions (frequency)
**Red dashed line:** Target LR of 0.70

### How to Read It

**Shape matters:**

**🟢 Healthy Distribution (Left-Skewed):**
```
     █
    ███
   █████
  ███████
 █████████
──────────────────
0.4  0.6  0.8  1.0
```
- Majority of submissions below 0.70 target
- Profitable portfolio overall
- Tail to the right (a few high-risk accounts)

**🔴 Concerning Distribution (Right-Skewed):**
```
         ████
        ██████
       ████████
      ██████████
──────────────────
0.4  0.6  0.8  1.0
```
- Majority of submissions above 0.70 target
- Unprofitable portfolio
- Need rate increases or underwriting tightening

**🟡 Bi-Modal Distribution (Two Peaks):**
```
  ███       ███
 █████     █████
███████   ███████
──────────────────
0.4  0.6  0.8  1.0
```
- Two distinct groups: safe accounts and risky accounts
- Normal for diversified portfolio
- Ensure you're pricing each group appropriately

### Where You Want to See the Bulk

**Ideal:** 60-70% of submissions with predicted LR between 0.50-0.70
**Acceptable:** 50-60% between 0.50-0.70, with tail extending right
**Warning:** 40%+ of submissions above 0.70 predicted LR

---

### Histogram 2: Risk Score Distribution

**What it shows:**
How many submissions fall into each risk score (0-100).

**X-Axis:** Risk score (0 to 100)
**Y-Axis:** Number of submissions
**Green dashed line:** 40 (Low/Medium boundary)
**Red dashed line:** 70 (Medium/High boundary)

### How to Read It

**Healthy portfolio distribution:**
```
 ████
██████
████████
██████████
────────────────────────────────
 0   20   40   60   80   100
     ^         ^
   Low/Med   Med/High
```
- Large peak in the Low-Medium range (20-50)
- Gradual decline toward High risk
- Small tail at high scores (80-100)

**Over-conservative portfolio:**
```
          ████
         ██████
        ████████
       ██████████
────────────────────────────────
 0   20   40   60   80   100
```
- Everything clustered in Low risk (0-30)
- Might be leaving profitable medium-risk business on the table

**Over-risky portfolio:**
```
                      ██████
                    ██████████
                   ████████████
                  ██████████████
────────────────────────────────
 0   20   40   60   80   100
```
- Everything clustered in High risk (70-90)
- Likely losing money across the portfolio

### Business Use Cases

**Scenario 1: You see 30% of submissions above risk score 70**
- **Interpretation:** High-risk ratio of 30% (above healthy 15-25% range)
- **Action:** Tighten underwriting guidelines or decline more high-risk submissions
- **Pricing implication:** Ensure high-risk accounts have adequate rate loads

**Scenario 2: Distribution is perfectly normal (bell curve) centered at 50**
- **Interpretation:** Well-balanced portfolio across risk spectrum
- **Action:** Maintain current underwriting approach
- **Growth strategy:** Can target growth in any segment depending on market opportunity

**Scenario 3: Bi-modal distribution with peaks at 35 and 75**
- **Interpretation:** Two distinct customer segments (safe and risky)
- **Action:** Treat as two separate books of business
- **Pricing strategy:** Different rate structures for each segment

---

## Section 6: Model Metadata (The Model Card)

**What you see:**
Detailed technical specifications of the machine learning model.

### Key Information Displayed

**Training Data:**
- 400 historical submissions used to train
- 100 submissions held out for testing (validation)
- 80/20 train/test split

**Performance Metrics:**
Three numbers that tell you how accurate the model is:

**1. R² (R-Squared): 0.85**
- **What it means:** The model explains 85% of the variation in loss ratios
- **Scale:** 0.0 (terrible) to 1.0 (perfect)
- **Interpretation:**
  - 0.85 = Very good
  - 0.70-0.80 = Good
  - 0.50-0.70 = Acceptable
  - <0.50 = Poor, needs retraining
- **Business translation:** Out of every 100 points of loss ratio variation, the model accurately predicts 85 of them

**2. RMSE (Root Mean Squared Error): 0.12**
- **What it means:** Typical prediction error is 12 percentage points
- **Lower is better:** 0.00 would be perfect
- **Interpretation:**
  - <0.10 = Excellent
  - 0.10-0.15 = Good
  - 0.15-0.20 = Acceptable
  - >0.20 = Poor
- **Business translation:** If model predicts 0.70 LR, actual is typically between 0.58-0.82

**3. MAE (Mean Absolute Error): 0.09**
- **What it means:** Average prediction error is 9 percentage points
- **Lower is better:** 0.00 would be perfect
- **Difference from RMSE:** MAE penalizes all errors equally; RMSE penalizes large errors more
- **Interpretation:**
  - <0.08 = Excellent
  - 0.08-0.12 = Good
  - 0.12-0.18 = Acceptable
  - >0.18 = Poor
- **Business translation:** On average, predictions are off by 9 points (e.g., predict 0.70, actual is 0.61 or 0.79)

### When to Retrain the Model

**🟢 Model is healthy (use it confidently):**
- R² > 0.80
- RMSE < 0.15
- MAE < 0.12
- Calibration plot shows dots near diagonal line

**🟡 Model is aging (monitor closely):**
- R² 0.70-0.80
- RMSE 0.15-0.20
- MAE 0.12-0.18
- Some calibration drift

**🔴 Model needs retraining (urgent):**
- R² < 0.70
- RMSE > 0.20
- MAE > 0.18
- Calibration plot shows significant drift

---

## Section 7: Model Limitations & Responsible AI

**What you see:**
Important disclaimers and limitations you should understand before relying on the model.

### Key Limitations

**1. Model is a tool, not a decision-maker**
- **What it means:** The model provides guidance, but underwriters have final authority
- **Why it matters:** Models can't capture everything (e.g., recent safety improvements, new management)
- **Business practice:** Use model predictions as a starting point, add human judgment

**2. Predictions are based on historical patterns**
- **What it means:** The model learned from the past 400 submissions
- **Why it matters:** Future may not look like the past (regulatory changes, economic shifts, new industries)
- **Business practice:** Monitor model performance and retrain when conditions change significantly

**3. Data quality impacts accuracy**
- **What it means:** Garbage in, garbage out
- **Why it matters:** If training data had errors, the model learned those errors
- **Business practice:** Regular data audits, clean up submission data, retrain with corrected data

**4. Edge cases may not be well-predicted**
- **What it means:** Unusual submissions (very large, rare industry, unique exposure) might get inaccurate predictions
- **Why it matters:** The model had few similar examples to learn from
- **Business practice:** Flag submissions outside training data range for senior underwriter review

**5. Model does not incorporate external events**
- **What it means:** The model doesn't know about:
  - Recent safety program implementations
  - Management changes
  - Regulatory updates
  - Economic conditions
- **Why it matters:** These factors affect risk but aren't in the model
- **Business practice:** Manually adjust for known external factors

### Responsible AI Practices

**Transparency:**
- This Model Insights tab exists precisely for transparency
- All stakeholders can see how the model works
- Feature importance prevents "black box" concerns

**Fairness:**
- Model uses business characteristics (payroll, claims history, industry), not protected classes
- Regular monitoring for disparate impact
- Human review for all decline decisions

**Accountability:**
- Underwriters are accountable for final decisions, not the model
- Model provides recommendations, not mandates
- Override capability for justified exceptions

**Ongoing Monitoring:**
- Track actual vs. predicted loss ratios quarterly
- Retrain model when performance degrades
- Audit for unintended biases

---

## Validation Messages (Quick Health Check)

At the bottom of the page, you'll see green checkmarks with validation messages:

**✅ Risk bands show clear separation - higher risk bands have higher loss ratios**
- What it confirms: Low/Medium/High risk bands have progressively higher actual loss ratios
- What it means: The model is correctly categorizing risk levels
- If missing: Model isn't differentiating risk effectively → needs retraining

**✅ Model predictions are well-calibrated across risk spectrum**
- What it confirms: Predicted loss ratios match actual loss ratios across all risk levels
- What it means: You can trust the model's predictions
- If missing: Calibration plot shows drift → investigate and possibly retrain

**✅ Feature importance aligns with actuarial domain knowledge**
- What it confirms: Top features (prior losses, payroll, industry) make sense to experienced underwriters
- What it means: Model learned the right patterns, not spurious correlations
- If missing: Top features seem random or illogical → model may have learned noise

---

## How to Use This Tab: Practical Workflows

### Monthly Model Health Check (10 minutes)

**Step 1: Check Performance Metrics (2 min)**
- R² should be > 0.80
- RMSE should be < 0.15
- MAE should be < 0.12
- If any are worse, flag for data science team

**Step 2: Review Calibration Plot (2 min)**
- Dots should cluster near red diagonal line
- Calculate Calibration MAE (should be < 0.10)
- If drift is evident, schedule retraining

**Step 3: Validate Risk Band Separation (3 min)**
- Confirm Low < Medium < High for actual LR
- Check that predicted ≈ actual for each band
- If separation is weak, investigate data quality

**Step 4: Review Distributions (2 min)**
- LR distribution should be left-skewed (most below 0.70)
- Risk score distribution should have majority in Low-Medium range
- If distributions shift significantly from prior month, investigate why

**Step 5: Document Findings (1 min)**
- Note any concerning trends
- Schedule retraining if needed
- Communicate model status to underwriting team

---

### Quarterly Model Audit (30 minutes)

**Step 1: Deep Calibration Analysis (10 min)**
- Export predictions and actuals
- Calculate calibration error by risk band
- Identify systematic over/under-prediction

**Step 2: Feature Importance Review (5 min)**
- Confirm top 5 features still make business sense
- Check if any features have become irrelevant
- Identify new features that should be added

**Step 3: Risk Band Performance Validation (10 min)**
- Calculate actual profitability by risk band
- Compare to predicted profitability
- Adjust pricing or underwriting if needed

**Step 4: Recommendation Report (5 min)**
- Summarize model health
- List any recommended actions (retraining, new features, data cleanup)
- Present to Risk Committee or senior leadership

---

### Annual Model Refresh (Full Retraining)

Even if the model seems healthy, plan for annual retraining to:
- Incorporate the most recent year of data
- Capture market trends and changes
- Add new features based on learnings
- Update with improved data quality

---

## Common Questions from Executives

**Q: Can we trust this AI model?**
**A:** Check three things on this tab:
1. R² > 0.80? (Yes = good accuracy)
2. Calibration plot dots near diagonal? (Yes = well-calibrated)
3. Risk bands show clear separation? (Yes = correctly categorizing risk)

If all three are "yes," the model is trustworthy.

---

**Q: Why is prior losses count the most important feature?**
**A:** Because past behavior is the best predictor of future behavior. A business with 5 prior claims is statistically much more likely to have future claims than one with 0 prior claims. This aligns with decades of actuarial science and experienced underwriter judgment.

---

**Q: Can the model replace underwriters?**
**A:** No. The model is a decision support tool, not a replacement. It excels at:
- Processing large amounts of data quickly
- Identifying statistical patterns
- Providing consistent baseline assessments

But underwriters are essential for:
- Evaluating qualitative factors (new safety programs, management quality)
- Handling edge cases outside training data
- Applying business judgment and market knowledge
- Final decision authority

---

**Q: What happens if the model makes a wrong prediction?**
**A:** A few things:
1. **Safeguard:** Underwriters review all high-risk submissions before approval
2. **Learning:** Wrong predictions become training data for the next model version
3. **Monitoring:** We track actual vs. predicted quarterly to catch systematic errors
4. **Retraining:** When performance degrades, we retrain with updated data

---

**Q: How often should we retrain the model?**
**A:**
- **Minimum:** Annually, to incorporate fresh data
- **Triggered retraining:** When any of these occur:
  - R² drops below 0.75
  - Calibration MAE exceeds 0.12
  - Major market changes (regulatory, economic)
  - New data sources become available

---

**Q: Is this model compliant with regulations?**
**A:** The Model Insights tab supports regulatory compliance by providing:
- **Transparency:** Full visibility into model mechanics
- **Documentation:** Model card with specifications
- **Validation:** Calibration and performance metrics
- **Governance:** Human-in-the-loop decision making
- **Auditability:** All features, predictions, and decisions are logged

However, consult with legal and compliance teams for specific regulatory requirements in your jurisdiction.

---

## Key Definitions

**R² (R-Squared):** Percentage of variation in outcomes that the model explains. 1.0 = perfect, 0.0 = useless.

**RMSE (Root Mean Squared Error):** Typical prediction error. Lower is better. Penalizes large errors.

**MAE (Mean Absolute Error):** Average prediction error. Lower is better. Treats all errors equally.

**Calibration:** How well predicted values match actual values. Perfect calibration = predictions = reality.

**Feature Importance:** Ranking of which input factors the model relies on most heavily.

**Loss Ratio:** Claims paid ÷ Premium collected. Target is 0.70 (70%).

**Risk Score:** A 0-100 scale derived from predicted loss ratio. Higher = riskier.

**Training Data:** Historical submissions the model learned from (400 submissions).

**Test Data:** Held-out submissions used to evaluate model accuracy (100 submissions).

---

## Technical References

For developers and data scientists:
- Frontend: `ui/pages/4_ModelInsights.py`
- Model Artifacts: `app/model.pkl`
- Utility Functions: `app/utils.py`
- Training Script: `generate_data_and_model_sklearn.py`
- Data: `data/submissions_with_predictions.csv`

---

## Questions & Support

**For questions about:**
- **Model performance:** Contact Data Science Team
- **Retraining schedule:** Contact Analytics Manager
- **Feature engineering:** Contact Actuarial Team
- **Regulatory compliance:** Contact Legal/Compliance
- **Business applications:** Contact Chief Underwriting Officer

---

**Remember:** The model is a powerful tool that makes your underwriters more efficient and consistent. But it's not infallible. Use this tab to verify the model is working correctly, understand its limitations, and know when it needs updating. Trust, but verify.
