"""
Business Risk Flags Configuration Page

Allows underwriters to configure business risk flag thresholds
"""
import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Business Rules", page_icon="🚩", layout="wide")

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8002")
if "api_base_url" in st.session_state:
    API_BASE_URL = st.session_state.api_base_url

st.title("🚩 Business Risk Flags Configuration")
st.markdown("Configure thresholds for business risk flag rules")
st.info("ℹ️ **Note:** Industry codes and CAT regions remain hardcoded in the system. Only numeric thresholds are configurable.")
st.markdown("---")


# Helper functions
@st.cache_data(ttl=60)
def load_flags_config():
    """Load current flags configuration from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/flags-config", timeout=10)
        if response.status_code == 200:
            return response.json()["config"]
        else:
            st.error(f"Error loading configuration: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"Failed to load configuration: {e}")
        return None


def save_flags_config(config_data):
    """Save configuration to API"""
    try:
        response = requests.put(f"{API_BASE_URL}/api/flags-config", json=config_data, timeout=10)
        return response.json()
    except Exception as e:
        return {"success": False, "message": f"Failed to save configuration: {str(e)}"}


def validate_flags_config(config_data):
    """Validate configuration without saving"""
    try:
        response = requests.post(f"{API_BASE_URL}/api/flags-config/validate", json=config_data, timeout=10)
        return response.json()
    except Exception as e:
        return {"success": False, "message": f"Validation failed: {str(e)}"}


def reset_flags_config():
    """Reset configuration to defaults"""
    try:
        response = requests.post(f"{API_BASE_URL}/api/flags-config/reset", timeout=10)
        return response.json()
    except Exception as e:
        return {"success": False, "message": f"Reset failed: {str(e)}"}


def preview_flags(submission, thresholds):
    """Preview which flags would trigger for a submission"""
    flags = []

    # Configurable thresholds
    if submission['prior_losses_count'] > thresholds['high_loss_count']:
        flags.append("High loss history")

    if submission['employees'] > thresholds['large_workforce']:
        flags.append("Large workforce")

    if submission['prior_losses_incurred'] > thresholds['high_severity_amount']:
        flags.append("High severity losses")

    if submission['risk_score'] > thresholds['critical_risk_score']:
        flags.append("Critical risk level")

    # Hardcoded rules (always apply)
    high_risk_industries = ["23", "48-49", "72"]
    if submission['industry_code'] in high_risk_industries:
        flags.append("High-risk industry")

    cat_regions = ["Southeast", "Southwest"]
    if submission['region'] in cat_regions:
        flags.append("CAT-exposed region")

    return flags


# Load current config
config = load_flags_config()

if config is None:
    st.error("Unable to load configuration. Please ensure the API is running.")
    st.stop()

# Initialize session state for form values
if "flags_form" not in st.session_state:
    st.session_state.flags_form = {
        "high_loss_count": config["business_risk_flags"]["high_loss_count"],
        "large_workforce": config["business_risk_flags"]["large_workforce"],
        "high_severity_amount": config["business_risk_flags"]["high_severity_amount"],
        "critical_risk_score": config["business_risk_flags"]["critical_risk_score"]
    }

# Main layout: 2 columns
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📋 Configurable Thresholds")
    st.markdown("Adjust numeric thresholds for business risk flag rules")

    high_loss_count = st.number_input(
        "High Loss Count Threshold",
        min_value=1,
        max_value=20,
        value=int(st.session_state.flags_form["high_loss_count"]),
        step=1,
        help="Number of prior losses to trigger 'High loss history' flag"
    )

    large_workforce = st.number_input(
        "Large Workforce Threshold",
        min_value=1,
        max_value=10000,
        value=int(st.session_state.flags_form["large_workforce"]),
        step=50,
        help="Number of employees to trigger 'Large workforce' flag"
    )

    high_severity_amount = st.number_input(
        "High Severity Amount Threshold ($)",
        min_value=1.0,
        max_value=10000000.0,
        value=float(st.session_state.flags_form["high_severity_amount"]),
        step=10000.0,
        format="%.0f",
        help="Total prior losses incurred to trigger 'High severity losses' flag"
    )

    critical_risk_score = st.number_input(
        "Critical Risk Score Threshold",
        min_value=0,
        max_value=100,
        value=int(st.session_state.flags_form["critical_risk_score"]),
        step=1,
        help="Risk score to trigger 'Critical risk level' flag"
    )

    st.markdown("---")

    st.subheader("🔒 Hardcoded Rules (Not Configurable)")
    st.markdown("The following rules use fixed values:")

    st.markdown("""
    - **High-risk industry:** Industry codes `23`, `48-49`, `72`
      - 23: Construction
      - 48-49: Transportation & Warehousing
      - 72: Food Services & Accommodation

    - **CAT-exposed region:** Regions `Southeast`, `Southwest`
      - Southeast: Hurricane exposure zones
      - Southwest: Tornado/severe weather zones
    """)

with col2:
    st.subheader("🔍 Preview: Example Submissions")

    # Create example submissions with diverse characteristics
    example_submissions = [
        {"id": "EX-001", "prior_losses_count": 2, "employees": 300, "prior_losses_incurred": 150000, "risk_score": 65, "industry_code": "54", "region": "West"},
        {"id": "EX-002", "prior_losses_count": 5, "employees": 100, "prior_losses_incurred": 100000, "risk_score": 75, "industry_code": "31-33", "region": "Midwest"},
        {"id": "EX-003", "prior_losses_count": 1, "employees": 750, "prior_losses_incurred": 50000, "risk_score": 55, "industry_code": "23", "region": "Northeast"},
        {"id": "EX-004", "prior_losses_count": 0, "employees": 50, "prior_losses_incurred": 0, "risk_score": 35, "industry_code": "62", "region": "West"},
        {"id": "EX-005", "prior_losses_count": 4, "employees": 200, "prior_losses_incurred": 300000, "risk_score": 85, "industry_code": "48-49", "region": "Southeast"},
        {"id": "EX-006", "prior_losses_count": 3, "employees": 400, "prior_losses_incurred": 180000, "risk_score": 70, "industry_code": "72", "region": "Southwest"},
        {"id": "EX-007", "prior_losses_count": 1, "employees": 150, "prior_losses_incurred": 250000, "risk_score": 68, "industry_code": "44-45", "region": "Southeast"},
        {"id": "EX-008", "prior_losses_count": 6, "employees": 900, "prior_losses_incurred": 400000, "risk_score": 92, "industry_code": "23", "region": "Southwest"},
    ]

    # Generate preview data
    preview_data = []
    current_thresholds = {
        "high_loss_count": high_loss_count,
        "large_workforce": large_workforce,
        "high_severity_amount": high_severity_amount,
        "critical_risk_score": critical_risk_score
    }

    for sub in example_submissions:
        flags = preview_flags(sub, current_thresholds)
        preview_data.append({
            "ID": sub["id"],
            "Losses": sub["prior_losses_count"],
            "Employees": sub["employees"],
            "Incurred": f"${sub['prior_losses_incurred']:,.0f}",
            "Risk Score": sub["risk_score"],
            "Flags": len(flags),
            "Triggered Flags": ", ".join(flags) if flags else "None"
        })

    df_preview = pd.DataFrame(preview_data)
    st.dataframe(df_preview, use_container_width=True, hide_index=True)

    st.caption("🔔 Flags update in real-time as you adjust thresholds")

# Action buttons
st.markdown("---")
col_btn1, col_btn2, col_btn3, col_btn4 = st.columns(4)

with col_btn1:
    if st.button("✅ Validate Configuration", use_container_width=True):
        # Build config dict
        config_update = {
            "business_risk_flags": {
                "high_loss_count": high_loss_count,
                "large_workforce": large_workforce,
                "high_severity_amount": high_severity_amount,
                "critical_risk_score": critical_risk_score
            }
        }

        result = validate_flags_config(config_update)

        if result.get("success"):
            st.success("✅ Configuration is valid!")
        else:
            st.error(f"❌ Validation failed: {result.get('message')}")
            if result.get("errors"):
                for error in result["errors"]:
                    st.error(f"  - {error}")

with col_btn2:
    if st.button("💾 Save Configuration", use_container_width=True, type="primary"):
        # Build config dict
        config_update = {
            "business_risk_flags": {
                "high_loss_count": high_loss_count,
                "large_workforce": large_workforce,
                "high_severity_amount": high_severity_amount,
                "critical_risk_score": critical_risk_score
            }
        }

        result = save_flags_config(config_update)

        if result.get("success"):
            st.success("✅ Configuration saved successfully!")
            st.session_state.flags_form = {
                "high_loss_count": high_loss_count,
                "large_workforce": large_workforce,
                "high_severity_amount": high_severity_amount,
                "critical_risk_score": critical_risk_score
            }
            # Clear cache to force reload
            st.cache_data.clear()
            st.rerun()
        else:
            st.error(f"❌ Failed to save configuration: {result.get('message')}")
            if result.get("errors"):
                for error in result["errors"]:
                    st.error(f"  - {error}")

with col_btn3:
    if st.button("🔄 Reset to Defaults", use_container_width=True):
        result = reset_flags_config()

        if result.get("success"):
            st.success("✅ Configuration reset to defaults!")
            # Clear cache and session state
            st.cache_data.clear()
            if "flags_form" in st.session_state:
                del st.session_state.flags_form
            st.rerun()
        else:
            st.error(f"❌ Failed to reset configuration: {result.get('message')}")

with col_btn4:
    if st.button("🔙 Reload from Server", use_container_width=True):
        st.cache_data.clear()
        if "flags_form" in st.session_state:
            del st.session_state.flags_form
        st.rerun()

# Display current configuration metadata
st.markdown("---")
st.caption(f"Last updated: {config['metadata']['last_updated']} | Version: {config['metadata']['version']}")
st.caption("⚠️ Note: Configuration changes take effect immediately for new predictions. Historical data is not recalculated.")
