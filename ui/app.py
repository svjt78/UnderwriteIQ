"""
QBI Analytics & Risk Scoring - Main Streamlit Application
"""
import streamlit as st
import base64
from pathlib import Path
import os

# Page configuration
st.set_page_config(
    page_title="QBI Analytics & Risk Scoring",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .risk-high {
        color: #d32f2f;
        font-weight: bold;
    }
    .risk-medium {
        color: #f57c00;
        font-weight: bold;
    }
    .risk-low {
        color: #388e3c;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# API Base URL (from environment or default)
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8002")

# Store in session state
if "api_base_url" not in st.session_state:
    st.session_state.api_base_url = API_BASE_URL

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/200x80/1f77b4/ffffff?text=QBI+Analytics", use_column_width=True)

    st.markdown("---")

    st.markdown("### Underwriting playbook")
    st.markdown(
        "<a href=\"?playbook=1\" target=\"_blank\" rel=\"noopener\" style=\"display:inline-block;padding:6px 10px;border-radius:6px;background:#1f77b4;color:white;text-decoration:none;\">Open playbook</a>",
        unsafe_allow_html=True,
    )

    st.markdown("---")

    st.markdown("### Navigation")
    st.markdown("""
    Use the pages above to navigate:

    📋 **Submissions Queue** - View and prioritize submissions

    🔍 **Submission Details** - Deep dive into risk assessment

    📊 **Portfolio Dashboard** - Portfolio-level analytics

    🤖 **Model Insights** - ML model transparency
    """)

    st.markdown("---")

    # API Configuration
    with st.expander("⚙️ API Configuration"):
        api_url = st.text_input(
            "API Base URL",
            value=st.session_state.api_base_url,
            help="Backend API endpoint"
        )
        if api_url != st.session_state.api_base_url:
            st.session_state.api_base_url = api_url
            st.success("API URL updated!")

    # User info
    st.markdown("---")
    st.markdown("**User:** Demo User")
    st.markdown("**Role:** Underwriter")

# Main content
playbook_candidates = [
    Path(__file__).resolve().parent / "UNDERWRITING_PLAYBOOK.md",
    Path(__file__).resolve().parent.parent / "UNDERWRITING_PLAYBOOK.md",
]
playbook_path = next((p for p in playbook_candidates if p.exists()), None)

# Render playbook if query param is present
query_params = st.experimental_get_query_params()
if query_params.get("playbook") == ["1"]:
    st.title("Underwriting playbook")
    if playbook_path:
        st.download_button(
            "Download playbook",
            data=playbook_path.read_bytes(),
            file_name="UNDERWRITING_PLAYBOOK.md",
            mime="text/markdown",
        )
        st.markdown(playbook_path.read_text())
    else:
        st.error("Playbook file not found.")
    st.stop()

st.markdown('<p class="main-header">QBI Analytics & Risk Scoring</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-header">Commercial Insurance Risk Assessment & Portfolio Analytics Platform</p>',
    unsafe_allow_html=True
)

# Welcome message
col1, col2, col3 = st.columns(3)

with col1:
    st.info("""
    ### 🎯 For Underwriters
    - Prioritize submissions by risk and premium
    - Understand risk drivers with AI explanations
    - Simulate what-if pricing scenarios
    """)

with col2:
    st.info("""
    ### 📈 For Actuaries
    - Analyze portfolio loss ratios
    - Track segment performance
    - Monitor concentration risks
    """)

with col3:
    st.info("""
    ### 👔 For Leadership
    - Monitor risk appetite
    - Track book performance
    - Identify growth opportunities
    """)

st.markdown("---")

# Quick stats
st.subheader("System Status")

import requests

try:
    response = requests.get(f"{st.session_state.api_base_url}/health", timeout=5)
    if response.status_code == 200:
        health = response.json()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            status_color = "🟢" if health.get("status") == "healthy" else "🔴"
            st.metric("API Status", f"{status_color} {health.get('status', 'unknown').title()}")

        with col2:
            model_status = "✅" if health.get("model_loaded") else "❌"
            st.metric("Model", model_status)

        with col3:
            data_status = "✅" if health.get("data_loaded") else "❌"
            st.metric("Data", data_status)

        with col4:
            st.metric("Version", health.get("version", "N/A"))

        if not health.get("model_loaded") or not health.get("data_loaded"):
            st.warning("""
            ⚠️ **Setup Required**: Model or data not loaded.

            Please run the following notebooks in order:
            1. `notebooks/01_synthetic_data_prep.ipynb` - Generate synthetic data
            2. `notebooks/02_model_training.ipynb` - Train ML model

            Then restart the API server.
            """)
    else:
        st.error("❌ API is not responding correctly")

except requests.exceptions.ConnectionError:
    st.error(f"""
    ❌ **Cannot connect to API**

    Please ensure the FastAPI backend is running:
    ```bash
    cd app
    uvicorn main:app --reload --host 0.0.0.0 --port 8002
    ```

    Expected API URL: {st.session_state.api_base_url}
    """)
except Exception as e:
    st.error(f"Error checking API status: {e}")

st.markdown("---")

# Getting Started
st.subheader("Getting Started")

st.markdown("""
### Quick Start Guide

1. **View Submissions** - Navigate to the *Submissions Queue* page to see all pending submissions
   - Filter by industry, region, coverage type, or risk level
   - Sort by different priority strategies
   - Click on a submission to view details

2. **Analyze Risk** - Go to *Submission Details* for any submission
   - Review ML-driven risk scores and drivers
   - Use the pricing simulator to test different terms
   - Ask the AI assistant for explanations

3. **Monitor Portfolio** - Check the *Portfolio Dashboard*
   - View aggregate KPIs and metrics
   - Analyze risk distribution and concentration
   - Identify trends by industry and region

4. **Understand the Model** - Visit *Model Insights*
   - See which features drive predictions
   - Review model calibration
   - Examine performance by risk band

### Key Features

- **ML-Driven Risk Scoring**: Predicts risk scores (0-100) and expected loss ratios
- **Intelligent Prioritization**: Multiple sorting strategies for underwriter efficiency
- **What-If Pricing**: Interactive simulator for testing rate changes
- **GenAI Explanations**: Natural language answers powered by GPT-3.5-turbo
- **Portfolio Analytics**: Comprehensive metrics for actuarial analysis

---

**Note**: This is a demo application using synthetic data for illustration purposes.
""")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>QBI Analytics & Risk Scoring MVP v1.0.0</p>
    <p>Built for commercial insurance underwriting and portfolio management</p>
</div>
""", unsafe_allow_html=True)
