# How Synthetic Data Generation Works

## ⚡ Quick Answer

**There are NO pre-existing data files to download.**

The application **CREATES** synthetic (fake) insurance data from scratch using Python code.

---

## 📊 Example: How One Submission is Generated

```python
import random
import numpy as np

# Step 1: Pick a random industry
industry = random.choice([
    "Construction",      # High risk, base LR = 0.75
    "Manufacturing",     # Medium risk, base LR = 0.65
    "Retail",           # Lower risk, base LR = 0.55
    "Healthcare",       # Medium risk, base LR = 0.60
    # ... 6 more industries
])

# Step 2: Generate random business metrics
employees = random.randint(5, 500)           # e.g., 142 employees
payroll = employees * random.uniform(40000, 60000)  # e.g., $6,500,000
revenue = payroll * random.uniform(2, 8)     # e.g., $32,000,000

# Step 3: Simulate loss history (realistic Pareto distribution)
# Most companies have 0-2 losses, few have many losses
prior_losses = int(np.random.pareto(3) * 2)  # e.g., 2 losses
total_incurred = prior_losses * 45000        # e.g., $90,000

# Step 4: Calculate premium based on industry risk
base_premium = payroll * 0.06                # e.g., $390,000

# Step 5: Create the submission record
submission = {
    "submission_id": "QBI-2025-00123",
    "business_name": "Acme Manufacturing Inc",
    "industry": "Manufacturing",
    "employees": 142,
    "payroll": 6500000,
    "revenue": 32000000,
    "prior_losses_count": 2,
    "prior_losses_incurred": 90000,
    "base_premium": 390000,
    "state": "CA",
    "region": "West",
    "coverage_type": "Workers Comp",
    # ... more fields
}
```

This process repeats **500 times** to create a full dataset.

---

## 🎲 Why Synthetic Data?

### Real insurance data is:
- ❌ Proprietary and confidential
- ❌ Subject to privacy regulations (GDPR, CCPA)
- ❌ Not publicly available
- ❌ Requires legal agreements to access

### Synthetic data is:
- ✅ Generated on-demand by code
- ✅ Statistically realistic
- ✅ No privacy concerns
- ✅ Perfect for demos and MVPs
- ✅ Can be customized to any scenario

---

## 🔄 Full Data Pipeline

```
1. Run Script
   ↓
2. Generate 500 Submissions
   - Random industries, sizes, regions
   - Realistic correlations (bigger company = higher payroll)
   - Pareto-distributed losses (few high, many low)
   ↓
3. Calculate Target Variable (Loss Ratio)
   - Based on industry risk
   - Adjusted for loss history
   - Adjusted for company size
   - Add random noise for realism
   ↓
4. Save to CSV
   → data/submissions.csv
   ↓
5. Train ML Model
   - Features: industry, payroll, losses, etc.
   - Target: loss ratio
   - Algorithm: LightGBM
   ↓
6. Add Predictions to Data
   → data/submissions_with_predictions.csv
   ↓
7. Save Trained Model
   → app/model.pkl
```

---

## 🚀 What You Need to Do

### Option 1: Auto-Generate Everything (Easiest)

```bash
# Install dependencies
pip install pandas numpy lightgbm scikit-learn

# Run the generation script
python3 generate_data_and_model.py
```

**Output:**
```
Generating 500 submissions...
✓ data/submissions.csv created (500 rows)
✓ Training ML model...
✓ app/model.pkl saved (2.1 MB)
✓ data/submissions_with_predictions.csv created
```

### Option 2: Docker (Zero Local Setup)

```bash
# Docker will generate data automatically when you build
docker-compose up --build

# But you still need to run the script first
docker run --rm -v $(pwd):/workspace -w /workspace python:3.11-slim bash -c "
  pip install pandas numpy lightgbm scikit-learn &&
  python3 generate_data_and_model.py
"
```

---

## 📁 What Files Are Created

After running the script:

```
qbi-risk-analytics/
├── data/
│   ├── submissions.csv                    # 500 synthetic submissions
│   │                                      # Columns: business_name, industry,
│   │                                      #          payroll, employees, losses, etc.
│   │                                      # Size: ~200 KB
│   │
│   └── submissions_with_predictions.csv   # Same + ML predictions
│                                          # Additional columns: predicted_lr,
│                                          #                     risk_score
│                                          # Size: ~250 KB
│
└── app/
    └── model.pkl                          # Trained LightGBM model
                                           # Contains: model, feature names,
                                           #           encoders, importances
                                           # Size: ~2 MB
```

---

## 💡 Want to See Sample Data?

Here's what one row of generated data looks like:

```csv
submission_id,business_name,industry_name,state,region,payroll,employees,prior_losses_count,base_premium,risk_score,predicted_lr
QBI-2025-00001,Acme Manufacturing Inc,Manufacturing,CA,West,2500000,50,2,125000,62,0.653
QBI-2025-00002,Summit Construction LLC,Construction,NY,Northeast,5200000,85,5,416000,89,0.897
QBI-2025-00003,Pacific Retail Corp,Retail Trade,WA,West,1200000,30,0,48000,28,0.380
```

---

## ❓ Common Questions

**Q: Is this real insurance data?**
A: No, it's 100% synthetic/fake data generated by Python code.

**Q: Will it work for a real demo?**
A: Yes! The data is statistically realistic and demonstrates all features.

**Q: Can I customize the data?**
A: Yes! Edit `generate_data_and_model.py` to change industries, loss patterns, etc.

**Q: Do I need to download anything?**
A: No! Just run the script and it creates everything.

---

## 🎯 Bottom Line

**You don't download data - you CREATE it by running the script!**

```bash
# Just run this:
python3 generate_data_and_model.py

# And you'll have everything you need!
```
