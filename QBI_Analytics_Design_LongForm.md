
# QBI Analytics & Risk Scoring — Full Detailed Design (MVP)

## 1. Product Overview

**Product Name:** QBI Analytics & Risk Scoring  
**Purpose:** Provide underwriters, actuaries, and leadership with a unified interface to evaluate commercial submissions, prioritize work, assess pricing adequacy, and understand portfolio-level risk and profitability.  
**Target Users:**  
- Underwriters  
- Actuaries  
- Portfolio Managers  
- Directors of Underwriting & Analytics  

---

## 2. Personas

### **Underwriter**
- Wants to quickly see *what to work on first*
- Needs risk scores, pricing insights, and a clear explanation

### **Actuary**
- Cares about *expected loss ratio*, portfolio impact, and segment trends

### **Leadership**
- Monitors risk appetite, book performance, and exposure concentration

---

## 3. Information Architecture

### **Global Layout**
- Sidebar:
  - Submissions Queue  
  - Submission Details  
  - Portfolio Dashboard  
  - Model Insights  
- Top bar:
  - Product logo  
  - User profile  
  - Optional environment tag  

---

## 4. Page Designs

---

# **PAGE 1 — Submissions Queue**

### Purpose
Show prioritized incoming commercial submissions with risk scores, expected LR, and priority indicators.

### Features
- Search by Business Name or Submission ID
- Filters:
  - Industry (NAICS)
  - Coverage Type
  - State / Region
  - Risk Band
  - Priority
- Priority Strategy Toggle:
  - High Risk  
  - High Premium  
  - Risk × Premium  
  - Fast Quote (Low Risk)  
  - Model Uncertainty  
- Table Columns:
  - Submission ID  
  - Business Name  
  - Industry  
  - Region  
  - Coverage Type  
  - Base Premium  
  - Risk Score (with color band)  
  - Expected Loss Ratio  
  - Priority  
  - Status  
  - Action → View Submission  
- Sorting by Premium, LR, Score, Priority

### UX Notes
- Sticky filter header  
- Colored risk bands  
- Priority strategy auto-updates table  

---

# **PAGE 2 — Submission Details & Risk Assessment**

### Purpose
Provide underwriters with deep risk insight for a single submission.

---

## **A. Left Column — Submission Snapshot**

### Submission Info Card
- Business Name  
- Submission ID  
- Industry (NAICS w/ description)  
- Region & State  
- Coverage Type  
- Payroll, Revenue, Employees  
- Prior Losses (count + incurred)  
- Desired Limit & Deductible  

### Risk Summary Card
- **Risk Score (0–100)**  
- **Expected Loss Ratio**  
- Frequency / Severity Buckets  
- Underwriter Priority  
- Risk Tags (high loss history, cat-exposed region, etc.)  
- Positioning vs. segment (e.g., “Top 12% of risk in Manufacturing segment”)  

### Feature Drivers Card
Top SHAP-like drivers such as:
- Prior losses  
- Industry hazard rating  
- Geographic risk  
- High payroll in specific class code  

---

## **B. Right Column — Pricing & GenAI Panel**

### What-If Pricing Simulator
Controls:
- Rate multiplier (80%–120%)  
- Deductible slider  
- Limit dropdown  
Outputs:
- Updated premium  
- Updated expected LR  
- Updated risk score  
- Recommendation: Proceed / Modify Terms / Decline  

### GenAI Assistant
Prompt chips:
- “Explain why this risk score is high.”  
- “Summarize this account’s key risk drivers.”  
- “Suggest underwriting actions to reduce LR.”  
Responses include concise, actuarial-quality reasoning.

---

# **PAGE 3 — Portfolio Dashboard**

### Purpose
Give actuaries and leadership a portfolio-level view of risk, expected LR, concentration, and patterns.

### Top KPI Strip
- Total Expected Premium  
- Portfolio Expected LR  
- Total Submissions  
- High-risk Submission Ratio  
- Top Industries by Premium  

### Visualizations

#### **A. Risk vs Premium Scatterplot**
- X-axis: premium  
- Y-axis: risk score  
- Color-coded risk band  

#### **B. Expected LR by Industry**
- Bar chart  
- Target LR line  
- Highlights over/under performing segments  

#### **C. Concentration Analysis**
- Premium by Region  
- Premium by Coverage Type  
- Loss propensity indicators  

### Segment Insights Panel
Automatically generated insights:
- “Manufacturing shows elevated LR relative to historical averages.”  
- “WC risk in the Northeast remains above appetite thresholds.”  

---

# **PAGE 4 — Model Insights (Optional)**

### Feature Importance
Top 10 model drivers displayed with bar chart.

### Calibration Plot
Predicted vs. observed loss frequency for synthetic datasets.

### Risk Band Performance Table
- Band (0–40, 41–70, 71–100)  
- Count  
- Avg Expected LR  
- Avg Premium  

---

# **5. System & Architecture Design**

---

## **5.1 Tech Stack**

### Frontend  
- Streamlit (fast MVP) or Next.js + Tailwind (polished UX)

### Backend  
- FastAPI  
- Endpoints:
  - `/predict`  
  - `/pricing`  
  - `/portfolio`  
  - `/explain`  

### ML Layer  
- scikit-learn or LightGBM  
- `model.pkl` stored locally or via an object store  

### GenAI  
- OpenAI GPT-4o-mini for:
  - Risk explanation  
  - Recommendation generation  
  - Portfolio insights summarization  

---

# **6. API Contracts**

### **POST /predict**
```
Input: submission features
Output:
{
  "risk_score": 83,
  "expected_loss_ratio": 0.72,
  "priority": "High",
  "tags": ["High loss history"],
  "drivers": [
    {"feature": "prior_losses_count", "impact": "high_positive"},
    {"feature": "industry_code", "impact": "moderate_positive"}
  ]
}
```

### **POST /pricing**
```
Input: submission_id, multiplier, deductible, limit
Output: updated premium, LR, risk score
```

### **GET /portfolio**
Returns aggregates for dashboard charts.

### **POST /explain**
Returns plaintext AI explanation.

---

# **7. Data Design**

### Synthetic Data Schema (submissions)
- submission_id  
- business_name  
- industry_code  
- state  
- region  
- coverage_type  
- payroll  
- revenue  
- employees  
- prior_losses_count  
- prior_losses_incurred  
- base_premium  
- desired_limit  
- desired_deductible  

### Outputs stored for UI
- risk_score  
- expected_loss_ratio  
- risk tags  
- feature drivers  

---

# **8. Docker & Dev Setup**

### Backend Container
```
uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
```

### Frontend Container
For Next.js:
```
npm run dev
```

### docker-compose
- api  
- ui  
- Shared bridge network  

Volumes mounted for hot reload.

---

# **End of Document**
