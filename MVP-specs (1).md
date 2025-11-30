
# QBI Analytics & Risk Scoring – MVP Specification
(Extracted from uploaded PDF)  
Source: fileciteturn2file0

---

## Option 2: “QBI Analytics & Risk Scoring” – A Micro-Slice of Quote-Bind-Issue

Liberty calls out Quote-Bind-Issue (QBI) and cyber underwriting as flagship initiatives.  
A small demo that looks like a QBI analytics slice could hit them right in their strategic sweet spot.

---

## What the Prototype Could Do

### **1. Simulated Submissions**
Synthetic dataset of commercial submissions:
- Industry  
- Size  
- Payroll  
- Revenue  
- Geography  
- Coverage requested  
- Prior losses  

Web UI listing submissions with:
- Base premium  
- Risk Score  
- Underwriter Priority (High/Medium/Low)

---

### **2. Risk Scoring Model**
Simple ML model that:
- Predicts expected loss ratio or claim probability  
- Outputs a **Risk Score (1–100)**  
- Flags:
  - High loss history  
  - High-risk industry  
  - Specific region  

---

### **3. Underwriter & Actuarial Views**

#### **Underwriter (“What to look at first?”)**
Sortable table by:
- Risk  
- Premium  
- Expected LR  

#### **Actuary (“Portfolio impact?”)**
Aggregate view by segment:
- Expected vs target LR  

---

### **4. What-If Pricing Knobs**
Sliders for:
- Deductible  
- Rate loading  

Shows real-time changes to:
- Expected LR  
- Profitability  
- Underwriter priority  

---

## How to Pitch It

“GRS is investing in QBI to compress time-to-quote and improve risk selection.  
I built a micro-slice of what that could look like from a data & analytics perspective:  
risk scoring of submissions + prioritization + portfolio impact views.”

This demonstrates:
- Understanding of QBI  
- Ability to connect ML to workflow  
- Thinking like a Director of Tech for Actuarial & ML  

---

# OVERVIEW

### **Goal**
Build a compelling “slice” of an AI-enabled QBI analytics tool.

### **Value Proposition**
Show how underwriters and actuaries can:
- Score submissions  
- Prioritize  
- Evaluate portfolio-level risk impacts  

Aligned with Liberty’s strategic initiative (QBI).

### Hiring Manager Signals
- Deep QBI understanding  
- Ability to integrate ML + actuarial + UW workflows  
- Modernization mindset  
- Director-level product + execution  

---

# ⭐ CORE MVP FEATURES (Minimum + High Impact)

## **1. Submission Intake Simulator (Synthetic Data)**  
Fields:
- Business Name  
- Industry (NAICS)  
- Location  
- Payroll / Revenue  
- Number of employees  
- Prior losses (3–5 yrs)  
- Class code  
- Desired limits / deductible  
- Coverage type (GL, Property, WC, etc.)

Purpose: Mimics front-end of QBI.

---

## **2. ML-Driven Risk Score**
Model outputs:
- Risk Score  
- Expected LR  
- Frequency/Severity  
- Top 3 risk drivers  

Display:
- Color badge (Green/Yellow/Red)  
- Driver tooltip  
- Segment commentary  

Outcome: Demonstrates ML applied to underwriting & pricing.

---

## **3. Underwriter Prioritization Queue**
Sort by:
- High Risk  
- High Premium  
- High Risk × High Premium  
- Low Risk (Fast Quote)  
- Model uncertainty  

Outcome: Shows workflow automation for underwriting.

---

## **4. Portfolio-Level View (Actuarial Driven)**
Includes:
- Portfolio Expected LR  
- LR by Industry  
- Concentration  
- Synthetic loss trend visualizations  

Outcome: Shows UW + Actuarial integration.

---

## **5. Optional What-If Pricing Simulator**
User modifies:
- Rate multiplier  
- Deductible  
- Limit  

System recalculates:
- Expected LR  
- Risk score  
- Priority  
- Recommended action  

Outcome: Shows pricing fundamentals + actuarial UX.

---

## **6. GenAI Explanation Panel**
User asks:
- Why high risk?  
- Portfolio summary?  
- Loss ratio drivers?  

AI outputs:
- Summary  
- Drivers  
- Recommendations  

Outcome: Aligns with LibertyGPT and Responsible AI.

---

# ⭐ UI Pages (Streamlit or React)

## **PAGE 1 — Submission Queue (QBI Intake View)**
- Table of submissions  
- Search & filters  
- Risk Score column  
- Priority column  
- View details  

## **PAGE 2 — Submission Details / Risk Assessment**
- Submission info  
- ML explanation  
- Actuarial KPIs  
- Pricing sliders  
- GenAI panel  

## **PAGE 3 — Portfolio Dashboard**
- Risk Score vs Premium scatterplot  
- LR histogram  
- Industry concentration  
- Segment profitability  

## **PAGE 4 — Model Insights (Optional)**
- Feature importance  
- Calibration plot  
- Risk bands  

---

# ⭐ TECH STACK (Fastest + Most Impressive)

## Frontend
- Streamlit or Next.js + Tailwind  

## Backend
- FastAPI  

## ML Layer
- scikit-learn  
- LightGBM (optional)  

## GenAI
- OpenAI GPT-4o mini  

## Charts
- Plotly  
- Seaborn / Matplotlib  

---

# ⭐ REPO STRUCTURE (Professional)

```
qbi-risk-analytics/
├── README.md
├── VISION.md
├── ARCHITECTURE.md
│
├── data/
│ ├── submissions.csv
│ ├── losses.csv
│ └── exposure.csv
│
├── app/
│ ├── main.py
│ ├── predict.py
│ ├── explain.py
│ ├── pricing.py
│ ├── portfolio.py
│ └── model.pkl
│
├── ui/
│ ├── app.py
│ ├── pages/
│ │ ├── 1_Submissions.py
│ │ ├── 2_Details.py
│ │ ├── 3_Portfolio.py
│ │ └── 4_ModelInsights.py
│ └── components/
│
├── notebooks/
│ ├── model_training.ipynb
│ ├── synthetic_data_prep.ipynb
│ └── portfolio_analysis.ipynb
│
└── requirements.txt
```

---

# ⭐ DEVELOPMENT PLAN (Step-by-Step)

## **Day 1: Data + Backend**
1. Generate synthetic submissions  
2. Create claims/premium/loss dataset  
3. Train ML model  
4. Build `/predict`  
5. Build `/portfolio`  
6. Build `/explain` (OpenAI)

## **Day 2: UI + Integration**
1. Build Submission Queue  
2. Build Risk Assessment  
3. Add Pricing Simulator  
4. Add Portfolio Dashboard  
5. Add GenAI Panel  
6. Polish visuals  
7. Write README + diagrams  

Total Time: **10–12 hours focused work**

---

# ⭐ WHY THIS MVP IMPRESSES LIBERTY MANAGERS

It shows:
- Strategic QBI understanding  
- End-to-end delivery capability  
- UW + Pricing + Actuarial integration  
- Practical ML + workflow thinking  
- Loss ratio improvement mindset  
- Director-level architecture and product thinking  

---

# ⭐ AVAILABLE NEXT STEPS
- VISION.md  
- ARCHITECTURE.md  
- README.md  
- Repo scaffold ZIP  
- Streamlit UI  
- FastAPI backend  
- Synthetic datasets  
- Pitch deck  
