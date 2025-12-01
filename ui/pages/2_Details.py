"""
Submission Details & Risk Assessment Page
"""
import os
import streamlit as st
import requests
import plotly.graph_objects as go

st.set_page_config(page_title="Submission Details", page_icon="🔍", layout="wide")

# Get API URL from session state or environment
API_BASE_URL = st.session_state.get("api_base_url")
if not API_BASE_URL:
    API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8002")
    st.session_state["api_base_url"] = API_BASE_URL

# Page header
st.title("🔍 Submission Details & Risk Assessment")

# Helper functions
@st.cache_data(ttl=300)
def load_config():
    """Load configuration from API with fallback to defaults"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/config", timeout=5)
        if response.status_code == 200:
            return response.json()["config"]
    except:
        pass
    # Fallback to defaults
    return {
        "risk_scoring": {
            "risk_score_boundaries": {"low_medium": 40, "medium_high": 70}
        }
    }

# Load config
config = load_config()
score_bounds = config["risk_scoring"]["risk_score_boundaries"]
low_medium_threshold = score_bounds["low_medium"]
medium_high_threshold = score_bounds["medium_high"]
lr_bounds = config["risk_scoring"].get("loss_ratio_boundaries", {"low_medium": 0.50, "medium_high": 0.75})
lr_low_medium = lr_bounds["low_medium"]
lr_medium_high = lr_bounds["medium_high"]

def get_risk_badge(score):
    """Return HTML badge for risk score (using dynamic config)"""
    if score <= low_medium_threshold:
        return f'<span style="background-color:#388e3c;color:white;padding:0.3rem 0.6rem;border-radius:0.3rem;font-weight:bold;">{score} - LOW RISK</span>'
    elif score <= medium_high_threshold:
        return f'<span style="background-color:#f57c00;color:white;padding:0.3rem 0.6rem;border-radius:0.3rem;font-weight:bold;">{score} - MEDIUM RISK</span>'
    else:
        return f'<span style="background-color:#d32f2f;color:white;padding:0.3rem 0.6rem;border-radius:0.3rem;font-weight:bold;">{score} - HIGH RISK</span>'

def get_risk_badge_from_lr(lr, risk_score):
    """Return HTML badge based on loss ratio (which determines risk category)"""
    if lr <= lr_low_medium:
        risk_level = "LOW RISK"
        color = "#388e3c"
    elif lr <= lr_medium_high:
        risk_level = "MEDIUM RISK"
        color = "#f57c00"
    else:
        risk_level = "HIGH RISK"
        color = "#d32f2f"

    return f'<span style="background-color:{color};color:white;padding:0.3rem 0.6rem;border-radius:0.3rem;font-weight:bold;">{risk_level}</span>'

@st.cache_data(ttl=60)
def load_all_submissions():
    """Load all submissions for selection"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/portfolio/submissions", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data['submissions']
        return []
    except:
        return []

# Load submissions for dropdown
all_submissions = load_all_submissions()

if not all_submissions:
    st.warning("No submissions found. Please ensure the API is running.")
    st.stop()

# Submission selector
submission_ids = [s['submission_id'] for s in all_submissions]
submission_names = {s['submission_id']: f"{s['submission_id']} - {s['business_name']}" for s in all_submissions}

# Check if a submission was selected from the queue page
default_index = 0
if 'selected_submission_id' in st.session_state and st.session_state.selected_submission_id in submission_ids:
    default_index = submission_ids.index(st.session_state.selected_submission_id)

selected_id = st.selectbox(
    "Select Submission:",
    submission_ids,
    index=default_index,
    format_func=lambda x: submission_names[x]
)

# Load selected submission
@st.cache_data(ttl=60)
def load_submission(submission_id):
    """Load submission details with risk assessment"""
    try:
        # Call new combined endpoint
        response = requests.get(f"{API_BASE_URL}/api/portfolio/submission/{submission_id}/details", timeout=10)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error loading submission: {e}")
        return None

submission = load_submission(selected_id)

if not submission:
    st.error("Failed to load submission details")
    st.stop()

# Layout: Left column (Submission Info) and Right column (Pricing & AI)
left_col, right_col = st.columns([1, 1])

# ===== LEFT COLUMN =====
with left_col:
    st.subheader("Submission Information")

    # Business info
    with st.expander("📄 Business Details", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Business Name:** {submission['business_name']}")
            st.markdown(f"**Submission ID:** {submission['submission_id']}")
            st.markdown(f"**Industry:** {submission['industry_name']}")
            st.markdown(f"**Region:** {submission['region']} ({submission['state']})")
        with col2:
            st.markdown(f"**Coverage Type:** {submission['coverage_type']}")
            st.markdown(f"**Status:** {submission['status']}")
            st.markdown(f"**Class Code:** {submission['class_code']}")

    # Financial metrics
    with st.expander("💰 Financial Metrics", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Employees", f"{submission['employees']:,}")
        with col2:
            st.metric("Annual Payroll", f"${submission['payroll']:,.0f}")
        with col3:
            st.metric("Revenue", f"${submission['revenue']:,.0f}")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Base Premium", f"${submission['base_premium']:,.0f}")
        with col2:
            st.metric("Desired Limit", f"${submission['desired_limit']:,.0f}")
        with col3:
            st.metric("Deductible", f"${submission['desired_deductible']:,.0f}")

    # Loss history
    with st.expander("📊 Prior Loss History", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Loss Count (5yr)", submission['prior_losses_count'])
        with col2:
            st.metric("Total Incurred", f"${submission['prior_losses_incurred']:,.0f}")
        with col3:
            avg_severity = submission['prior_losses_incurred'] / (submission['prior_losses_count'] + 1)
            st.metric("Avg Severity", f"${avg_severity:,.0f}")

    # Risk Summary
    st.markdown("---")
    st.subheader("Risk Assessment")

    # Risk score badge (categorization based on loss ratio)
    risk_score = submission.get('risk_score', 50)
    expected_lr = submission.get('expected_loss_ratio', 0.60)
    st.markdown(get_risk_badge_from_lr(expected_lr, risk_score), unsafe_allow_html=True)

    # Key metrics - 2x2 grid
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Expected Risk Score", risk_score)
    with col2:
        st.metric("Expected Loss Ratio", f"{expected_lr:.3f}")

    col1, col2 = st.columns(2)
    with col1:
        freq = submission.get('frequency_bucket', 'Unknown')
        st.metric("Frequency Bucket", freq)
    with col2:
        sev = submission.get('severity_bucket', 'Unknown')
        st.metric("Severity Bucket", sev)

    # Actuarial Risk Flags (rule-based)
    st.markdown("**Actuarial Risk Flags:**")
    st.caption("Industry and operational characteristics flagged by underwriting rules")
    tags = submission.get('tags', [])

    if tags:
        for tag in tags:
            st.markdown(f"- ⚠️ {tag}")
    else:
        st.markdown("- ✅ No major risk flags")

    st.markdown("---")

    # ML Prediction Drivers (model-based)
    st.markdown("**Top Predictive Factors:**")
    st.caption("Features that most influenced the ML loss ratio prediction for this submission")
    drivers = submission.get('drivers', [])

    if drivers:
        for idx, driver in enumerate(drivers, 1):
            # Map impact to readable labels
            impact_map = {
                "high_positive": "High impact",
                "moderate_positive": "Medium impact",
                "low_positive": "Low impact",
                "minimal": "Minimal impact"
            }
            impact_label = impact_map.get(driver['impact'], driver['impact'])
            feature_name = driver['feature']
            st.markdown(f"{idx}. {feature_name} - {impact_label}")
    else:
        st.markdown("1. No driver data available")

# ===== RIGHT COLUMN =====
with right_col:
    st.subheader("What-If Pricing Simulator")

    with st.form("pricing_form"):
        st.markdown("Adjust pricing parameters to see impact on risk and profitability:")

        # Rate multiplier slider
        rate_multiplier = st.slider(
            "Rate Multiplier",
            min_value=0.8,
            max_value=1.2,
            value=1.0,
            step=0.05,
            help="Adjust the base premium rate (0.8 = 20% decrease, 1.2 = 20% increase)"
        )

        col1, col2 = st.columns(2)
        with col1:
            # Deductible selector
            deductible_options = [1000, 2500, 5000, 10000, 25000, 50000]
            deductible = st.selectbox(
                "Deductible",
                deductible_options,
                index=deductible_options.index(submission['desired_deductible']) if submission['desired_deductible'] in deductible_options else 2
            )
        with col2:
            # Limit selector
            limit_options = [500000, 1000000, 2000000, 5000000, 10000000]
            limit = st.selectbox(
                "Coverage Limit",
                limit_options,
                index=limit_options.index(submission['desired_limit']) if submission['desired_limit'] in limit_options else 1
            )

        simulate_button = st.form_submit_button("Calculate Impact", type="primary", use_container_width=True)

    if simulate_button:
        with st.spinner("Simulating pricing..."):
            try:
                # Call pricing API
                response = requests.post(
                    f"{API_BASE_URL}/api/pricing",
                    json={
                        "submission_id": selected_id,
                        "rate_multiplier": rate_multiplier,
                        "deductible": deductible,
                        "limit": limit
                    },
                    timeout=10
                )

                if response.status_code == 200:
                    pricing_result = response.json()

                    # Display results
                    st.success("✅ Pricing simulation complete")

                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric(
                            "Original Premium",
                            f"${pricing_result['original_premium']:,.0f}"
                        )
                        st.metric(
                            "Risk Score",
                            pricing_result['risk_score']
                        )
                    with col2:
                        premium_change = pricing_result['adjusted_premium'] - pricing_result['original_premium']
                        st.metric(
                            "Adjusted Premium",
                            f"${pricing_result['adjusted_premium']:,.0f}",
                            delta=f"${premium_change:,.0f}"
                        )
                        st.metric(
                            "Expected Loss Ratio",
                            f"{pricing_result['expected_loss_ratio']:.3f}"
                        )

                    # Recommendation
                    rec = pricing_result['recommendation']
                    rec_color = {
                        "Proceed": "green",
                        "Modify Terms": "orange",
                        "Decline": "red"
                    }.get(rec, "blue")

                    st.markdown(f"**Recommendation:** :{rec_color}[{rec}]")
                    st.info(pricing_result['rationale'])

                else:
                    st.error(f"Error: {response.status_code}")
            except Exception as e:
                st.error(f"Simulation failed: {e}")

    # GenAI Assistant
    st.markdown("---")
    st.subheader("🤖 AI Assistant")

    # Pre-defined prompt chips
    st.markdown("**Quick Questions:**")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Why is risk score high?", use_container_width=True):
            st.session_state.ai_question = "Why is this submission's risk score high?"

        if st.button("Key risk drivers?", use_container_width=True):
            st.session_state.ai_question = "What are the key risk drivers for this account?"

    with col2:
        if st.button("How to reduce LR?", use_container_width=True):
            st.session_state.ai_question = "What underwriting actions would reduce the loss ratio?"

        if st.button("Should we proceed?", use_container_width=True):
            st.session_state.ai_question = "Should we proceed with this submission?"

    # Custom question input
    custom_question = st.text_input(
        "Or ask a custom question:",
        value=st.session_state.get('ai_question', ''),
        placeholder="e.g., How does this compare to similar accounts?"
    )

    if st.button("Ask AI", type="primary", disabled=not custom_question):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/api/explain",
                    json={
                        "submission_id": selected_id,
                        "context_type": "submission",
                        "question": custom_question
                    },
                    timeout=30
                )

                if response.status_code == 200:
                    result = response.json()
                    st.markdown("**AI Response:**")
                    st.markdown(result['explanation'])
                    st.caption(f"Sources: {', '.join(result['sources'])}")
                else:
                    st.error(f"Error: {response.status_code}")
            except Exception as e:
                st.error(f"AI request failed: {e}")

# Footer
st.markdown("---")
st.caption(f"Viewing submission: {selected_id}")
