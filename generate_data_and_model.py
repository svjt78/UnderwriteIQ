#!/usr/bin/env python3
"""
Quick setup script to generate synthetic data and train the ML model
Run this instead of the Jupyter notebooks if you want a faster setup
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import pickle
import os

print("=" * 60)
print("QBI Analytics & Risk Scoring - Data & Model Generator")
print("=" * 60)

# Set random seeds
np.random.seed(42)
random.seed(42)

# Create directories if they don't exist
os.makedirs('data', exist_ok=True)
os.makedirs('app', exist_ok=True)

print("\n[1/4] Generating synthetic data...")

# Industry definitions
industries = [
    {"code": "23", "name": "Construction", "base_rate": 0.08, "hazard_level": "high"},
    {"code": "31-33", "name": "Manufacturing", "base_rate": 0.06, "hazard_level": "medium-high"},
    {"code": "44-45", "name": "Retail Trade", "base_rate": 0.04, "hazard_level": "medium"},
    {"code": "62", "name": "Healthcare", "base_rate": 0.05, "hazard_level": "medium"},
    {"code": "72", "name": "Food Services", "base_rate": 0.07, "hazard_level": "medium-high"},
    {"code": "54", "name": "Professional Services", "base_rate": 0.03, "hazard_level": "low"},
    {"code": "52", "name": "Finance & Insurance", "base_rate": 0.02, "hazard_level": "low"},
    {"code": "48-49", "name": "Transportation", "base_rate": 0.09, "hazard_level": "high"},
    {"code": "42", "name": "Wholesale Trade", "base_rate": 0.05, "hazard_level": "medium"},
    {"code": "56", "name": "Administrative Services", "base_rate": 0.04, "hazard_level": "medium"}
]

regions = {
    "Northeast": ["NY", "MA", "PA", "NJ", "CT"],
    "Southeast": ["FL", "GA", "NC", "VA", "TN"],
    "Midwest": ["IL", "OH", "MI", "IN", "WI"],
    "Southwest": ["TX", "AZ", "NM", "OK"],
    "West": ["CA", "WA", "OR", "NV", "CO"]
}

coverage_types = ["Workers Comp", "General Liability", "Property", "Auto", "Umbrella"]

business_prefixes = [
    "Acme", "Summit", "Pacific", "Metro", "Global", "United", "Premier", "Elite",
    "Advanced", "Superior", "First", "National", "Liberty", "Freedom", "Heritage"
]
business_suffixes = [
    "Corp", "Inc", "LLC", "Solutions", "Group", "Systems", "Services", "Industries",
    "Enterprises", "Partners", "Associates", "Holdings"
]

def generate_submissions(n=500):
    """Generate n synthetic submissions"""
    submissions = []

    for i in range(n):
        industry = random.choice(industries)
        region = random.choice(list(regions.keys()))
        state = random.choice(regions[region])
        business_name = f"{random.choice(business_prefixes)} {industry['name']} {random.choice(business_suffixes)}"

        size_factor = np.random.lognormal(0, 1)
        employees = int(np.clip(size_factor * 50, 5, 5000))

        avg_salary = np.random.normal(50000, 15000)
        payroll = int(employees * avg_salary)

        revenue_multiplier = np.random.uniform(2, 8)
        revenue = int(payroll * revenue_multiplier)

        loss_propensity = np.random.pareto(3)
        prior_losses_count = int(np.clip(loss_propensity * 2, 0, 15))

        if prior_losses_count > 0:
            hazard_multiplier = {"low": 0.5, "medium": 1.0, "medium-high": 1.5, "high": 2.0}
            avg_loss = hazard_multiplier.get(industry['hazard_level'], 1.0) * 50000
            prior_losses_incurred = int(prior_losses_count * np.random.lognormal(np.log(avg_loss), 1))
        else:
            prior_losses_incurred = 0

        coverage_type = random.choice(coverage_types)

        limit_options = [500000, 1000000, 2000000, 5000000, 10000000]
        desired_limit = random.choice(limit_options)

        deductible_options = [1000, 2500, 5000, 10000, 25000, 50000]
        desired_deductible = random.choice(deductible_options)

        base_premium = int(
            industry['base_rate'] * (payroll / 100) *
            (desired_limit / 1000000) *
            (10000 / desired_deductible) *
            np.random.uniform(0.8, 1.2)
        )

        class_code = f"{industry['code']}-{random.randint(100, 999)}"
        submission_id = f"QBI-{datetime.now().year}-{str(i+1).zfill(5)}"
        status = random.choice(["New", "In Review", "Quoted", "Pending"])

        submission = {
            "submission_id": submission_id,
            "business_name": business_name,
            "industry_code": industry['code'],
            "industry_name": industry['name'],
            "state": state,
            "region": region,
            "coverage_type": coverage_type,
            "payroll": payroll,
            "revenue": revenue,
            "employees": employees,
            "prior_losses_count": prior_losses_count,
            "prior_losses_incurred": prior_losses_incurred,
            "base_premium": base_premium,
            "desired_limit": desired_limit,
            "desired_deductible": desired_deductible,
            "class_code": class_code,
            "status": status
        }

        submissions.append(submission)

    return pd.DataFrame(submissions)

# Generate data
df = generate_submissions(500)
df.to_csv('data/submissions.csv', index=False)
print(f"✓ Generated {len(df)} submissions → data/submissions.csv")

print("\n[2/4] Creating target variable (Loss Ratio)...")

def calculate_loss_ratio(row):
    """Calculate simulated loss ratio"""
    industry_base_lr = {
        "23": 0.75, "31-33": 0.65, "44-45": 0.55, "62": 0.60,
        "72": 0.70, "54": 0.45, "52": 0.40, "48-49": 0.80,
        "42": 0.58, "56": 0.55
    }

    base_lr = industry_base_lr.get(row['industry_code'], 0.60)

    if row['prior_losses_count'] > 0:
        loss_impact = min(row['prior_losses_count'] * 0.05, 0.30)
        base_lr += loss_impact

    if row['employees'] < 20:
        base_lr += 0.05
    elif row['employees'] > 1000:
        base_lr -= 0.05

    if row['coverage_type'] == "Workers Comp":
        base_lr += 0.05
    elif row['coverage_type'] == "Property":
        base_lr -= 0.05

    deductible_factor = np.log10(row['desired_deductible']) / 5
    base_lr -= deductible_factor * 0.02

    noise = np.random.normal(0, 0.10)
    final_lr = max(0.10, min(base_lr + noise, 1.50))

    return final_lr

df['loss_ratio'] = df.apply(calculate_loss_ratio, axis=1)
print(f"✓ Loss ratios calculated (mean: {df['loss_ratio'].mean():.3f})")

print("\n[3/4] Training LightGBM model...")

# Feature engineering
df['log_payroll'] = np.log1p(df['payroll'])
df['log_revenue'] = np.log1p(df['revenue'])
df['log_employees'] = np.log1p(df['employees'])
df['payroll_per_employee'] = df['payroll'] / (df['employees'] + 1)
df['revenue_per_employee'] = df['revenue'] / (df['employees'] + 1)
df['prior_loss_severity'] = df['prior_losses_incurred'] / (df['prior_losses_count'] + 1)
df['loss_frequency'] = df['prior_losses_count'] / 5
df['limit_deductible_ratio'] = df['desired_limit'] / df['desired_deductible']

# Encode categoricals
label_encoders = {}
categorical_cols = ['industry_code', 'state', 'region', 'coverage_type']

for col in categorical_cols:
    le = LabelEncoder()
    df[f'{col}_encoded'] = le.fit_transform(df[col])
    label_encoders[col] = le

# Prepare features
feature_cols = [
    'industry_code_encoded', 'region_encoded', 'coverage_type_encoded',
    'log_payroll', 'log_revenue', 'log_employees',
    'payroll_per_employee', 'revenue_per_employee',
    'prior_losses_count', 'prior_loss_severity', 'loss_frequency',
    'desired_limit', 'desired_deductible', 'limit_deductible_ratio',
    'base_premium'
]

X = df[feature_cols]
y = df['loss_ratio']

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train LightGBM
train_data = lgb.Dataset(X_train, label=y_train)
test_data = lgb.Dataset(X_test, label=y_test, reference=train_data)

params = {
    'objective': 'regression',
    'metric': 'rmse',
    'boosting_type': 'gbdt',
    'num_leaves': 31,
    'learning_rate': 0.05,
    'feature_fraction': 0.9,
    'bagging_fraction': 0.8,
    'bagging_freq': 5,
    'verbose': -1,
    'seed': 42
}

model = lgb.train(
    params,
    train_data,
    num_boost_round=200,
    valid_sets=[train_data, test_data],
    valid_names=['train', 'valid']
)

# Evaluate
y_pred_test = model.predict(X_test)
test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
test_mae = mean_absolute_error(y_test, y_pred_test)
test_r2 = r2_score(y_test, y_pred_test)

print(f"✓ Model trained successfully")
print(f"  - R² Score: {test_r2:.4f}")
print(f"  - RMSE: {test_rmse:.4f}")
print(f"  - MAE: {test_mae:.4f}")

# Feature importance
importance = model.feature_importance(importance_type='gain')
feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': importance
}).sort_values('importance', ascending=False)

# Add predictions to dataframe
df['predicted_lr'] = model.predict(X)

# Calculate risk scores
def loss_ratio_to_risk_score(lr):
    if lr < 0.50:
        return int((lr / 0.50) * 40)
    elif lr < 0.75:
        return int(40 + ((lr - 0.50) / 0.25) * 30)
    else:
        return int(min(70 + ((lr - 0.75) / 0.75) * 30, 100))

df['risk_score'] = df['predicted_lr'].apply(loss_ratio_to_risk_score)

print(f"✓ Risk scores calculated (mean: {df['risk_score'].mean():.1f})")

print("\n[4/4] Saving model and data...")

# Save model artifacts
model_artifacts = {
    'model': model,
    'feature_cols': feature_cols,
    'label_encoders': label_encoders,
    'feature_importance': feature_importance,
    'performance_metrics': {
        'test_rmse': test_rmse,
        'test_mae': test_mae,
        'test_r2': test_r2
    }
}

with open('app/model.pkl', 'wb') as f:
    pickle.dump(model_artifacts, f)

print(f"✓ Model saved → app/model.pkl ({os.path.getsize('app/model.pkl') / 1024:.1f} KB)")

# Save enhanced submissions
df.to_csv('data/submissions_with_predictions.csv', index=False)
print(f"✓ Enhanced data saved → data/submissions_with_predictions.csv")

print("\n" + "=" * 60)
print("✅ SETUP COMPLETE!")
print("=" * 60)
print("\nGenerated files:")
print("  📄 data/submissions.csv")
print("  📄 data/submissions_with_predictions.csv")
print("  🤖 app/model.pkl")
print("\nNext steps:")
print("  1. Set your OPENAI_API_KEY in .env file")
print("  2. Run: docker-compose up --build")
print("  3. Open: http://localhost:8501")
print("\nOr run locally without Docker:")
print("  Terminal 1: cd app && uvicorn main:app --reload --port 8002")
print("  Terminal 2: cd ui && streamlit run app.py")
print("=" * 60)
