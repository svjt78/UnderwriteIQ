# Portfolio Tab - Portfolio Analytics Documentation

**Audience:** Executives and Product Managers
**Purpose:** Understand portfolio-level risk, performance, and concentration analysis
**Last Updated:** 2025-11-28

---

## Overview

The Portfolio tab provides a bird's-eye view of your entire book of business. While the Submissions tab helps you analyze individual quotes and the Details tab dives deep into one submission, the Portfolio tab answers strategic questions like:

- Are we profitable overall?
- Which industries are driving losses?
- Are we too concentrated in one region or product line?
- What's our risk profile across the entire portfolio?

Think of it as your executive dashboard—the place where senior leadership and portfolio managers monitor the health of the business.

---

## Page Layout

The Portfolio tab is organized into eight main sections:

1. **Key Performance Indicators (KPIs)** - Five critical metrics at a glance
2. **Risk vs Premium Analysis** - Scatter plot showing risk/premium relationship
3. **Expected Loss Ratio by Industry** - Bar chart comparing industry performance
4. **Concentration Analysis** - Pie charts showing geographic and product mix
5. **Industry Performance Details** - Detailed table with metrics by industry
6. **Portfolio Insights & Recommendations** - Auto-generated strategic insights
7. **AI-Powered Portfolio Questions** - Interactive Q&A about your portfolio
8. **Export Options** - Download data for further analysis

---

## Section 1: Key Performance Indicators (KPIs)

**What you see:**
Five large metric cards displayed across the top of the page.

### KPI #1: Total Expected Premium

**What it shows:** The total dollar value of all premiums in your portfolio

**How it's calculated:**
```
Total Expected Premium = Sum of all base premiums
```

**Example:** $45,250,000

**Why it matters:**
This is your top-line revenue number. It tells you the total size of your book of business. Growing this number is important, but not if it comes with disproportionate risk.

**Business insight:**
Compare this quarter-over-quarter or year-over-year to track growth. A 20% increase in premium is great—unless it's all in high-risk industries that will lose money.

---

### KPI #2: Portfolio Expected Loss Ratio

**What it shows:** The predicted percentage of premium that will be paid out as claims across your entire portfolio

**How it's calculated:**
```
Portfolio Loss Ratio = (Sum of all: predicted_lr × base_premium) ÷ Total Premium
```

This is a **premium-weighted average**, meaning larger policies have more influence on the overall number.

**Example:** 0.682 (68.2%)

**Why it matters:**
This is your profitability metric. Remember the rule of thumb:
- **Below 70%**: Healthy, profitable portfolio
- **70-75%**: Acceptable but thin margins
- **Above 75%**: Losing money; need immediate action

**The delta indicator:**
You'll see a small arrow showing whether this is above or below your 0.70 target:
- 🟢 **Green down arrow**: Below 0.70 (good news—profitable)
- 🔴 **Red up arrow**: Above 0.70 (warning—tighter margins or losses)

**Business insight:**
Unlike simple averaging, the weighted calculation means a $5 million policy at 0.80 LR affects this number more than a $50,000 policy at 0.60 LR. This gives you a true picture of profitability.

**Example calculation:**
```
Submission A: $1,000,000 premium × 0.65 LR = $650,000 expected claims
Submission B: $500,000 premium × 0.75 LR = $375,000 expected claims
Submission C: $500,000 premium × 0.70 LR = $350,000 expected claims

Portfolio LR = ($650k + $375k + $350k) ÷ $2,000,000 = 0.6875 (68.75%)
```

---

### KPI #3: Total Submissions

**What it shows:** The total number of insurance quotes in your portfolio

**How it's calculated:**
```
Total Submissions = Count of all submission records
```

**Example:** 1,247 submissions

**Why it matters:**
This tells you the volume of business you're managing. More submissions means:
- More underwriting work required
- More diversification (usually good)
- More administrative overhead
- Potentially more opportunities for growth

**Business insight:**
Compare this to your underwriting team size. If you have 1,247 submissions and 5 underwriters, that's about 250 submissions per person—very manageable. If you have 5,000 submissions, you might need automation or more staff.

---

### KPI #4: High-Risk Ratio

**What it shows:** What percentage of your portfolio is considered high risk (risk score above 70)

**How it's calculated:**
```
High-Risk Ratio = (Count of submissions with risk_score > 70) ÷ Total Submissions
```

**Example:** 18.5% (meaning 18.5% of submissions are high risk)

**Why it matters:**
This is your risk concentration metric. A few high-risk policies in a diversified portfolio is normal. Too many high-risk policies means:
- You might be attracting adverse selection (bad risks seeking insurance)
- Your underwriting guidelines might be too loose
- You need to ensure pricing adequately reflects the risk

**Typical benchmarks:**
- **Below 15%**: Healthy mix, mostly low-medium risk
- **15-25%**: Acceptable if properly priced
- **Above 25%**: Warning sign—too much high-risk concentration

**Business insight:**
If your high-risk ratio is climbing month-over-month, investigate why. Are underwriters approving riskier submissions? Is your marketing attracting higher-risk industries? Has something changed in your risk scoring model?

---

### KPI #5: Top Industry

**What it shows:** The industry with the highest total premium volume in your portfolio

**How it's calculated:**
```
1. Group all submissions by industry
2. Sum the base_premium for each industry
3. Sort by total premium (descending)
4. Select the top industry
```

**Example:** "Construction" with $12.5M in premium

**Why it matters:**
Your top industry represents both your biggest opportunity and your biggest risk. If Construction is 40% of your portfolio and the economy hits that industry hard, you're in trouble.

**Business insight:**
Use this to:
- Identify concentration risk (see Section 4 for details)
- Focus underwriting expertise (maybe you need a Construction specialist)
- Guide marketing efforts (if you're good at Construction, lean into it—or diversify if you're too concentrated)

**The full picture:**
Below this metric, you'll typically see the top 3 industries listed. This gives you a quick sense of where your business is concentrated.

---

## Section 2: Risk vs Premium Analysis (Scatter Plot)

**What you see:**
A scatter plot with each dot representing one submission in your portfolio.

### How to Read the Chart

**Horizontal Axis (X):** Base Premium (dollar amount)
- Further right = higher premium policies

**Vertical Axis (Y):** Risk Score (0-100)
- Higher up = riskier submissions

**Dot Colors:**
- 🟢 **Green**: Low risk (score 0-40)
- 🟡 **Orange**: Medium risk (score 41-70)
- 🔴 **Red**: High risk (score 71-100)

**Reference Lines:**
- **Dashed line at Y=40**: Boundary between Low and Medium risk
- **Dashed line at Y=70**: Boundary between Medium and High risk

**Hover Information:**
When you hover over a dot, you'll see:
- Business name
- Exact risk score
- Base premium
- Predicted loss ratio

### What to Look For

**🟢 Bottom-left clustering (Low risk, Low premium):**
- Lots of small, safe accounts
- Good for diversification
- May not move the needle on revenue

**🟢 Bottom-right clustering (Low risk, High premium):**
- **IDEAL ZONE** - Large, profitable accounts
- These are your best customers
- Protect and grow this segment

**🔴 Top-left clustering (High risk, Low premium):**
- Small but risky accounts
- Not worth the underwriting effort
- Consider declining or requiring minimum premiums

**🔴 Top-right clustering (High risk, High premium):**
- **ATTENTION NEEDED** - Large, risky accounts
- Could be profitable if priced correctly
- Requires senior underwriter review
- One bad claim could wipe out a year of profit

### Business Use Cases

**Scenario 1: You see lots of red dots in the upper right**
- **Interpretation:** You're writing large, risky policies
- **Action:** Review pricing—are you charging enough? Consider reinsurance to cap exposure
- **Question to ask:** "Are these risks we understand and can price properly?"

**Scenario 2: Most dots are green in the bottom left**
- **Interpretation:** Safe portfolio, but maybe too conservative
- **Action:** You might be leaving money on the table by avoiding moderate risk
- **Question to ask:** "Can we safely expand into medium-risk accounts with proper pricing?"

**Scenario 3: Wide spread with no clear pattern**
- **Interpretation:** Well-diversified portfolio across risk levels
- **Action:** Ensure each risk segment is properly priced
- **Question to ask:** "Is each risk tier meeting our profit targets?"

---

## Section 3: Expected Loss Ratio by Industry (Bar Chart)

**What you see:**
A horizontal bar chart showing average loss ratio for each industry in your portfolio.

### How to Read the Chart

**Vertical Axis (Y):** Industry names
- Sorted by total premium (largest industries at top)

**Horizontal Axis (X):** Average Loss Ratio (0.00 to 1.00+)
- Further right = higher loss ratio (worse performance)

**Bar Colors:**
- 🟢 **Green**: Loss ratio ≤ 0.70 (meeting or beating target)
- 🔴 **Red**: Loss ratio > 0.70 (exceeding target, unprofitable)

**Reference Line:**
- **Blue dashed line at X=0.70**: Target loss ratio threshold

### How Average Loss Ratio is Calculated

For each industry:
```
Average Loss Ratio = Mean of predicted_lr for all submissions in that industry
```

**Example:**
Construction industry has 50 submissions:
- 20 submissions with LR 0.65
- 20 submissions with LR 0.70
- 10 submissions with LR 0.85

Average LR = (20×0.65 + 20×0.70 + 10×0.85) ÷ 50 = 0.71

**Important note:** This is a simple average, not premium-weighted. Each submission counts equally regardless of size.

### What to Look For

**🟢 Green bars to the left of the line:**
- These industries are performing well
- Profitable segments—consider growing here
- Your underwriting and pricing are working

**🔴 Red bars extending far right:**
- These industries are losing money
- Immediate action required
- Options: Increase rates, tighten underwriting, or exit the segment

**Bars clustering near 0.70:**
- Close to target—monitor carefully
- Small changes could tip them into profit or loss
- Ensure pricing stays competitive but adequate

### Business Use Cases

**Scenario 1: Construction shows 0.85 LR (red bar extending right)**
- **Interpretation:** Construction segment is unprofitable
- **Root causes to investigate:**
  - Underpricing due to competition
  - Higher-than-expected claims frequency
  - Inadequate safety requirements
  - Geographic exposure (working in high-claim states)
- **Actions:**
  - Analyze loss drivers (frequency vs. severity)
  - Implement 15-20% rate increases
  - Add safety program requirements
  - Consider exiting certain sub-segments (residential vs. commercial)

**Scenario 2: Professional Services shows 0.55 LR (green bar, well left of line)**
- **Interpretation:** Very profitable segment
- **Opportunity:** You might be overpricing and could grow market share
- **Actions:**
  - Consider modest rate decreases to win more business
  - Invest in marketing to this industry
  - Ensure you're not adversely selecting only the best risks (cherry-picking)

**Scenario 3: Healthcare is just barely red at 0.72 LR**
- **Interpretation:** Slightly unprofitable but close to target
- **Actions:**
  - Small rate adjustment (3-5% increase)
  - Review underwriting for specific Healthcare sub-segments
  - No need for drastic changes

---

## Section 4: Concentration Analysis

**Purpose:** Identify if you have too many eggs in one basket.

Concentration risk means that a single event (hurricane, regional recession, regulatory change) could impact a large portion of your portfolio.

### Part A: Premium Distribution by Region (Pie Chart)

**What you see:**
A donut chart showing what percentage of your total premium comes from each geographic region.

**How it's calculated:**
```
For each region:
  Region Premium = Sum of all base_premiums in that region
  Region Percentage = (Region Premium ÷ Total Portfolio Premium) × 100
```

**Example:**
- Southeast: $15M (33%)
- West: $12M (27%)
- Northeast: $10M (22%)
- Midwest: $8M (18%)

**Accompanying table:**
Below the pie chart, you'll see a table with exact numbers:

| Region | Premium | Percentage |
|--------|---------|------------|
| Southeast | $15,000,000 | 33.3% |
| West | $12,000,000 | 26.7% |
| ... | ... | ... |

### What to Look For (Regional Concentration)

**🔴 Red Flag: One region > 40% of portfolio**
- **Risk:** A regional catastrophe (hurricane, earthquake, wildfire) could devastate your portfolio
- **Example:** If Southeast is 45% of your book and a major hurricane season hits...
- **Action:** Actively market to other regions or purchase catastrophe reinsurance

**🟡 Caution: Top 2 regions > 70% of portfolio**
- **Risk:** Limited geographic diversification
- **Action:** Set growth targets in underrepresented regions

**🟢 Healthy: No region > 35%, top 3 regions < 75%**
- **Interpretation:** Well-diversified across geographies
- **Benefit:** Regional events won't sink the portfolio

### Regional Risk Factors to Consider

Different regions have different risk profiles:

- **Southeast:** Hurricane exposure (FL, GA, SC, NC)
- **West Coast:** Earthquake exposure (CA), wildfire risk
- **Midwest:** Tornado alley, severe storms
- **Northeast:** Winter storms, higher labor costs
- **Southwest:** Drought, extreme heat

### Business Use Case: Over-Concentration

**Scenario:** You discover Southeast is 48% of your portfolio, and hurricane season is starting.

**Immediate Actions:**
1. **Assess catastrophe exposure:** How many policies are in coastal counties?
2. **Review reinsurance:** Do you have adequate CAT coverage?
3. **Pause new business:** Temporarily stop writing new Southeast policies
4. **Accelerate diversification:** Run marketing campaigns in Midwest and Northeast
5. **Stress test:** Model what happens if a Category 4 hurricane hits Miami

**Long-term Strategy:**
- Set regional caps (e.g., no region > 35%)
- Tie underwriter bonuses to diversification metrics
- Price regional risk into premiums (charge more in CAT zones)

---

### Part B: Premium Distribution by Coverage Type (Pie Chart)

**What you see:**
A donut chart showing what percentage of your total premium comes from each type of insurance coverage.

**How it's calculated:**
```
For each coverage type:
  Coverage Premium = Sum of all base_premiums for that coverage type
  Coverage Percentage = (Coverage Premium ÷ Total Portfolio Premium) × 100
```

**Example:**
- General Liability: $18M (40%)
- Workers Compensation: $15M (33%)
- Professional Liability: $8M (18%)
- Property: $4M (9%)

**Accompanying table:**
Shows exact premium and percentage for each coverage type.

### What to Look For (Product Mix Concentration)

**🔴 Red Flag: One coverage type > 50% of portfolio**
- **Risk:** Regulatory changes or market shifts in one product line could cripple your business
- **Example:** If Workers Comp is 60% of your book and your state passes employer-friendly legislation reducing claim payouts, your revenue could drop dramatically
- **Action:** Diversify into other product lines

**🟡 Caution: Top 2 coverage types > 80% of portfolio**
- **Risk:** Limited product diversification
- **Action:** Build expertise and distribution in additional coverage types

**🟢 Healthy: Multiple coverage types, none > 40%**
- **Interpretation:** Balanced product mix
- **Benefit:** Changes in one market won't sink the business

### Product-Specific Considerations

Different coverage types have different characteristics:

| Coverage Type | Typical Loss Ratio | Volatility | Notes |
|---------------|-------------------|------------|-------|
| **General Liability** | 60-70% | Medium | Broad market, steady claims |
| **Workers Compensation** | 65-75% | Low | State-regulated, predictable |
| **Professional Liability** | 55-65% | High | Long-tail claims, E&O exposure |
| **Property** | 50-80% | Very High | Catastrophe exposure |
| **Commercial Auto** | 70-80% | Medium | Frequency-driven, urban vs. rural |

### Business Use Case: Over-Concentration

**Scenario:** You discover Workers Compensation is 65% of your portfolio.

**Risks:**
- **Regulatory Risk:** State changes to workers comp laws
- **Economic Risk:** Recession reduces payrolls (your premium base)
- **Competition Risk:** Large insurer enters market with aggressive pricing
- **Claims Risk:** All your eggs in one claims basket

**Actions:**
1. **Short-term:** Accept the concentration but monitor closely
2. **Medium-term:** Build General Liability expertise and sales channels
3. **Long-term:** Target 40% Workers Comp, 30% GL, 30% other mix
4. **Pricing:** Ensure Workers Comp rates reflect concentration risk

---

## Section 5: Industry Performance Details (Table)

**What you see:**
A detailed table showing key metrics for each industry in your portfolio.

### Table Columns Explained

| Column | What It Shows | How It's Calculated |
|--------|---------------|---------------------|
| **Industry** | Industry name | From submission data |
| **Avg LR** | Average predicted loss ratio | Mean of predicted_lr for all submissions in industry |
| **Count** | Number of submissions | Count of submissions in industry |
| **Total Premium** | Sum of all premiums | Sum of base_premium in industry |
| **LR Variance** | Difference from target | avg_lr - 0.70 target |

**Sorting:** The table is sorted by Total Premium (descending), so your largest industries appear first.

### How to Use This Table

**Quick health check:**
Scan the "LR Variance" column:
- Negative numbers (green) = Below target, profitable
- Positive numbers (red) = Above target, unprofitable

**Identify priorities:**
Industries with high Total Premium AND positive LR Variance need immediate attention—they're your biggest profit drains.

**Assess scale:**
Compare "Count" to "Total Premium" to understand average policy size:
- High count, low premium = Lots of small accounts
- Low count, high premium = A few large accounts

### Business Use Cases

**Example Table:**

| Industry | Avg LR | Count | Total Premium | LR Variance |
|----------|--------|-------|---------------|-------------|
| Construction | 0.78 | 125 | $12,500,000 | +0.08 🔴 |
| Healthcare | 0.68 | 85 | $9,200,000 | -0.02 🟢 |
| Retail | 0.72 | 200 | $8,000,000 | +0.02 🔴 |
| Professional Services | 0.58 | 45 | $5,500,000 | -0.12 🟢 |

**Analysis:**

**Construction (🔴 Priority 1):**
- Largest segment at $12.5M
- Losing 8 points on LR (0.78 vs 0.70 target)
- **Impact:** Losing ~$1M in profit annually
- **Action:** Urgent rate increase or underwriting tightening

**Healthcare (🟢 Healthy):**
- Second largest at $9.2M
- Beating target by 2 points
- **Impact:** Contributing ~$200K extra profit
- **Action:** Maintain current approach, consider modest growth

**Retail (🔴 Priority 2):**
- Third largest at $8M
- Slightly over target by 2 points
- **Impact:** Losing ~$160K annually
- **Action:** Small rate adjustment (3-5%)

**Professional Services (🟢 Star Performer):**
- Smaller segment at $5.5M
- Beating target by 12 points (!!)
- **Impact:** Contributing ~$660K extra profit
- **Action:** Major growth opportunity—marketing investment

---

## Section 6: Portfolio Insights & Recommendations

**What you see:**
Auto-generated text insights based on your portfolio data, displayed as colored info boxes.

### How Insights Are Generated

The system runs a series of rules against your portfolio metrics and generates relevant warnings or confirmations:

### Rule 1: Loss Ratio Warning
```
IF portfolio_expected_lr > 0.70 THEN
  Display warning: "Portfolio LR of [X] exceeds target of 0.70"
```

**Example:**
🔴 **Warning:** "Portfolio expected loss ratio of 0.735 exceeds target of 0.70. Consider rate increases or tighter underwriting."

**What to do:**
- Review pricing across all segments
- Identify the industries dragging down the portfolio (see LR by Industry chart)
- Implement selective rate increases
- Tighten underwriting guidelines

---

### Rule 2: High-Risk Ratio Warning
```
IF high_risk_ratio > 0.25 (25%) THEN
  Display warning: "[X]% of submissions are high risk"
```

**Example:**
🔴 **Warning:** "28.5% of submissions are classified as high risk (score > 70). Portfolio may be overexposed to risky accounts."

**What to do:**
- Review underwriting guidelines—are they too lenient?
- Check if marketing is attracting adverse selection
- Ensure high-risk accounts are priced with adequate risk load
- Consider declining more high-risk submissions

---

### Rule 3: Worst Industry Performance
```
IF any industry has avg_lr > 0.80 THEN
  Display warning: "[Industry] has LR of [X], significantly above target"
```

**Example:**
🔴 **Warning:** "Construction industry has an average loss ratio of 0.85, significantly above target. This segment requires immediate attention."

**What to do:**
- Deep dive into Construction segment
- Analyze loss drivers (frequency vs. severity)
- Implement meaningful rate increases (10-20%)
- Add safety requirements or enhanced underwriting
- Consider exiting unprofitable sub-segments

---

### Rule 4: Best Industry Performance
```
ALWAYS display best performing industry
```

**Example:**
🟢 **Success:** "Professional Services industry is performing well with an average loss ratio of 0.58."

**What to do:**
- Identify what's working and replicate it
- Invest in growth marketing for this segment
- Ensure you're not overpricing (could grow more)
- Document successful underwriting practices

---

### Rule 5: Concentration Risk Warning
```
IF any region has > 40% of total premium THEN
  Display warning: "[Region] represents [X]% of portfolio"
```

**Example:**
🔴 **Warning:** "Southeast region represents 44.2% of total portfolio premium, creating geographic concentration risk. Consider diversification strategies."

**What to do:**
- Assess catastrophe exposure (hurricanes, floods)
- Review reinsurance coverage
- Set growth targets in other regions
- Consider pausing new business in over-concentrated region
- Price regional risk into premiums

---

## Section 7: AI-Powered Portfolio Questions

**What you see:**
An interactive dropdown menu with pre-written questions and an "Ask AI" button.

### The Four Pre-Loaded Questions

**1. "Summarize the portfolio's risk profile"**
- Gets a natural language overview of your portfolio health
- Highlights key risks and strengths
- Useful for executive summaries or board presentations

**2. "Which industries are driving portfolio loss ratio?"**
- Identifies the specific industries pulling down profitability
- Explains why (frequency, severity, pricing)
- Provides actionable recommendations

**3. "What concentration risks exist?"**
- Analyzes geographic and product mix concentration
- Quantifies the risk exposure
- Suggests diversification strategies

**4. "How can we improve portfolio profitability?"**
- Provides specific recommendations (rate increases, underwriting changes)
- Prioritizes actions by impact
- Considers market competitiveness

### How the AI Works

**Behind the scenes:**
1. You select a question and click "Ask AI"
2. The system sends your portfolio data (KPIs, industry metrics, concentration data) to the AI
3. OpenAI's GPT-3.5-turbo analyzes the data
4. The AI generates a plain-English response based on insurance best practices
5. The answer appears in an info box on the page

**Important:** The AI is analyzing your actual portfolio data, not making up generic advice. If it says "Construction is driving losses," it's because your Construction LR is actually high.

### Example AI Response

**Question:** "How can we improve portfolio profitability?"

**AI Answer:**
"Based on your portfolio analysis, here are three priority actions to improve profitability:

1. **Construction Rate Increase (Highest Impact):** The Construction segment has a 0.85 loss ratio on $12.5M in premium, resulting in approximately $1.9M in losses annually. Implement a 15% rate increase to bring the LR down to 0.74, improving profitability by ~$1.4M.

2. **Reduce High-Risk Concentration:** With 28.5% of submissions classified as high risk, you're overexposed. Implement stricter underwriting criteria, requiring enhanced safety programs or declining submissions with risk scores above 80 unless rate adequacy can be demonstrated.

3. **Grow Professional Services (Expansion Opportunity):** This segment has a very profitable 0.58 LR on $5.5M in premium. Increasing this segment by 50% ($2.75M) could add approximately $330K in annual profit while improving overall portfolio balance.

Expected combined impact: ~$1.7M improvement in annual profitability."

### When to Use the AI Assistant

**Use it for:**
- Quick analysis when you're short on time
- Explaining portfolio issues to non-technical stakeholders
- Getting a fresh perspective on your data
- Generating talking points for meetings

**Don't rely on it for:**
- Final decision-making (always verify recommendations)
- Complex strategic planning (it lacks full business context)
- Regulatory compliance advice
- Legal or contractual interpretations

---

## Section 8: Export Options

**What you see:**
Two download buttons at the bottom of the page.

### Export 1: Industry Data CSV

**What's included:**
A CSV file with the industry performance table data:
- Industry name
- Average Loss Ratio
- Submission count
- Total Premium
- LR Variance from target

**Use cases:**
- Import into Excel for deeper analysis
- Create custom visualizations
- Share with leadership team
- Track performance trends over time (compare month-to-month exports)

---

### Export 2: Concentration Data CSV

**What's included:**
A CSV file with two sections:

**Section A: By Region**
- Region name
- Total Premium
- Percentage of portfolio

**Section B: By Coverage Type**
- Coverage type
- Total Premium
- Percentage of portfolio

**Use cases:**
- Monitor concentration trends
- Build custom dashboards
- Present to risk committee
- Audit compliance with concentration limits

---

## Understanding the Calculations in Depth

### Premium-Weighted vs. Simple Averages

This is a critical concept for understanding your portfolio metrics.

**Simple Average:**
```
Average = Sum of all values ÷ Number of values
```
Every submission counts equally.

**Example:**
3 submissions with LRs: 0.60, 0.70, 0.90
Simple Average LR = (0.60 + 0.70 + 0.90) ÷ 3 = 0.733

**Premium-Weighted Average:**
```
Weighted Average = Sum of (value × weight) ÷ Sum of weights
```
Larger premiums have more influence.

**Example:**
- Submission A: LR 0.60, Premium $1,000,000
- Submission B: LR 0.70, Premium $500,000
- Submission C: LR 0.90, Premium $100,000

Weighted Average LR = (0.60 × $1M + 0.70 × $500K + 0.90 × $100K) ÷ $1.6M
                    = ($600K + $350K + $90K) ÷ $1.6M
                    = $1.04M ÷ $1.6M
                    = 0.650

**Notice the difference:**
- Simple average: 0.733 (seems unprofitable)
- Weighted average: 0.650 (actually profitable!)

**Why weighted is better:**
The weighted average tells you the true profitability because it accounts for premium size. In this example, the large profitable submission ($1M at 0.60 LR) dominates the portfolio performance, which is the economic reality.

**Where each is used in the Portfolio tab:**
- **Portfolio Expected LR (KPI #2):** Premium-weighted (shows true profitability)
- **Expected LR by Industry (Chart):** Simple average (treats each submission equally for comparison)

---

### Concentration Percentage Calculation

**Formula:**
```
Segment Percentage = (Segment Premium ÷ Total Portfolio Premium) × 100
```

**Example:**
- Total Portfolio Premium: $50,000,000
- Southeast Premium: $22,000,000

Southeast Percentage = ($22M ÷ $50M) × 100 = 44%

**What this means:**
44 cents of every premium dollar comes from the Southeast.

**Risk interpretation:**
If a major hurricane causes $10M in claims in the Southeast, that's nearly 20% of your entire portfolio premium wiped out.

---

## Key Thresholds and Benchmarks

### Loss Ratio Targets

| Range | Assessment | Action |
|-------|------------|--------|
| Below 60% | Very profitable (possibly overpriced) | Monitor competition, consider modest rate reductions to grow |
| 60-70% | Target range (healthy margins) | Maintain current approach |
| 70-75% | Acceptable but thin margins | Monitor closely, small rate increases |
| 75-85% | Unprofitable (breakeven or loss) | Significant rate increases or underwriting tightening required |
| Above 85% | Severe losses | Urgent action: major rate increases or exit segment |

### High-Risk Ratio Benchmarks

| Ratio | Assessment |
|-------|------------|
| Below 15% | Very conservative portfolio |
| 15-25% | Healthy mix of risk levels |
| 25-35% | High risk concentration (monitor) |
| Above 35% | Excessive risk exposure (action required) |

### Concentration Limits (Best Practices)

**By Region:**
- No single region > 35% of portfolio
- Top 3 regions < 75% of portfolio

**By Coverage Type:**
- No single coverage type > 45% of portfolio
- Top 2 coverage types < 70% of portfolio

**By Industry:**
- No single industry > 30% of portfolio
- Top 5 industries < 80% of portfolio

---

## Typical Workflow Using the Portfolio Tab

### Monthly Portfolio Review (15-20 minutes)

**Step 1: Health Check (2 minutes)**
1. Glance at KPI strip—are any metrics red-flagged?
2. Check Portfolio LR—green or red?
3. Check High-Risk Ratio—trending up or down?

**Step 2: Deep Dive (5 minutes)**
1. Review Risk vs Premium scatter plot—any concerning clusters?
2. Review LR by Industry—which segments need attention?
3. Check Industry Performance table—prioritize by Total Premium × LR Variance

**Step 3: Concentration Review (3 minutes)**
1. Check regional concentration—any over 40%?
2. Check coverage type concentration—any over 50%?
3. Assess if diversification is improving or worsening

**Step 4: Insights & Actions (5 minutes)**
1. Read auto-generated insights
2. Ask AI a relevant question (e.g., "Which industries are driving portfolio loss ratio?")
3. Document action items

**Step 5: Export & Report (5 minutes)**
1. Export industry and concentration data
2. Prepare executive summary for leadership
3. Share key findings with underwriting team

---

## Integration with Other Tabs

### From Submissions Tab
- Use Submissions tab to drill into individual accounts identified in Portfolio analysis
- Example: Portfolio shows Southeast over-concentrated → Filter Submissions by Southeast region

### To Details Tab
- Click on specific high-risk submissions from scatter plot
- Review individual accounts in high-LR industries

### From Model Insights Tab
- Understand why certain industries have high LR
- See which features drive risk scores

---

## Frequently Asked Questions

**Q: Why is the Portfolio LR different from the average LR by Industry?**
Portfolio LR is premium-weighted (accounts for policy size), while industry averages treat each submission equally. This is intentional—portfolio LR shows true profitability.

**Q: Can I change the 0.70 target loss ratio?**
The 0.70 target is hardcoded in the application. If your business model targets a different LR, contact your analytics team to adjust.

**Q: How often does portfolio data refresh?**
Data is cached for 60 seconds, so you'll see updates every minute at most. For real-time updates, contact IT about reducing cache TTL.

**Q: What if an industry shows high LR but I know it's profitable?**
Remember, the LR shown is predicted (expected), not actual. If you have actual loss data showing profitability, the model may need retraining with updated data.

**Q: Can I filter the portfolio by date range?**
Not currently. The portfolio shows all active submissions. For historical analysis, export data monthly and track trends in Excel.

**Q: How do I set concentration limits?**
Concentration limits are business decisions, not system-enforced. Work with your Risk Committee to establish limits, then monitor them using this tab.

---

## Best Practices

**DO:**
- ✅ Review portfolio metrics monthly at minimum
- ✅ Track trends over time (export data regularly)
- ✅ Set and monitor concentration limits
- ✅ Investigate sudden changes in metrics
- ✅ Use AI insights to explain complex patterns
- ✅ Share portfolio health with underwriting team

**DON'T:**
- ❌ Ignore red flags in auto-generated insights
- ❌ Focus solely on premium growth without watching LR
- ❌ Let any segment exceed 50% of portfolio
- ❌ Make major portfolio decisions based on one month of data
- ❌ Forget to stress test concentration risks (hurricanes, recessions)

---

## Key Definitions

**Portfolio Loss Ratio:** Premium-weighted average of predicted loss ratios across all submissions.

**High-Risk Ratio:** Percentage of submissions with risk scores above 70.

**Concentration Risk:** Overexposure to a single region, industry, or product line.

**Premium-Weighted Average:** Average where larger values have proportionally more influence.

**LR Variance:** Difference between actual/predicted LR and the 0.70 target.

**Segment:** A subset of the portfolio (by region, industry, or coverage type).

---

## Technical References

For developers and technical staff:
- Frontend: `ui/pages/3_Portfolio.py`
- Backend API: `app/portfolio.py`
- Calculation Functions: `app/utils.py`
- Data Schemas: `app/schemas.py`
- Data Source: `app/data/submissions_with_predictions.csv`

---

## Questions & Support

**For questions about:**
- **Portfolio strategy:** Contact Chief Underwriting Officer or Portfolio Manager
- **Concentration limits:** Contact Risk Committee or Risk Management
- **Metric calculations:** Contact Analytics Team
- **System functionality:** Contact IT Support or Product Team
- **Reinsurance for concentration risk:** Contact Reinsurance Manager

---

**Remember:** The Portfolio tab is your strategic command center. Use it to ensure you're not just growing premium, but growing profitable, well-diversified premium that will stand up to market volatility and catastrophic events.
