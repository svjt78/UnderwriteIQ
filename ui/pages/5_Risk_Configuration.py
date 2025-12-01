"""
Risk Scoring Configuration Page

Allows underwriters to configure risk scoring thresholds and pricing parameters
"""
import streamlit as st
import requests
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Risk Configuration", page_icon="⚙️", layout="wide")

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8002")
if "api_base_url" in st.session_state:
    API_BASE_URL = st.session_state.api_base_url

st.title("⚙️ Risk Scoring Configuration")
st.markdown("Configure risk scoring thresholds and pricing parameters for the underwriting system")
st.markdown("---")


# Helper functions
@st.cache_data(ttl=60)
def load_config():
    """Load current configuration from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/config", timeout=10)
        if response.status_code == 200:
            return response.json()["config"]
        else:
            st.error(f"Error loading configuration: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"Failed to load configuration: {e}")
        return None


def save_config(config_data):
    """Save configuration to API"""
    try:
        response = requests.put(f"{API_BASE_URL}/api/config", json=config_data, timeout=10)
        return response.json()
    except Exception as e:
        return {"success": False, "message": f"Failed to save configuration: {str(e)}"}


def validate_config(config_data):
    """Validate configuration without saving"""
    try:
        response = requests.post(f"{API_BASE_URL}/api/config/validate", json=config_data, timeout=10)
        return response.json()
    except Exception as e:
        return {"success": False, "message": f"Validation failed: {str(e)}"}


def reset_config():
    """Reset configuration to defaults"""
    try:
        response = requests.post(f"{API_BASE_URL}/api/config/reset", timeout=10)
        return response.json()
    except Exception as e:
        return {"success": False, "message": f"Reset failed: {str(e)}"}


def preview_lr_to_score(lr, lr_low_med, lr_med_high, score_low_med, score_med_high):
    """
    Preview loss ratio to risk score conversion using provided boundaries
    """
    if lr < lr_low_med:
        # Low risk band
        return int((lr / lr_low_med) * score_low_med)
    elif lr < lr_med_high:
        # Medium risk band
        lr_range = lr_med_high - lr_low_med
        score_range = score_med_high - score_low_med
        return int(score_low_med + ((lr - lr_low_med) / lr_range) * score_range)
    else:
        # High risk band
        score_range = 100 - score_med_high
        return int(min(score_med_high + ((lr - lr_med_high) / lr_med_high) * score_range, 100))


def get_risk_band(score, score_low_med, score_med_high):
    """Get risk band from score using boundaries"""
    if score <= score_low_med:
        return "Low"
    elif score <= score_med_high:
        return "Medium"
    else:
        return "High"


def get_risk_band_from_lr(lr, lr_low_med, lr_med_high):
    """Get risk band directly from loss ratio using LR boundaries"""
    if lr <= lr_low_med:
        return "Low"
    elif lr <= lr_med_high:
        return "Medium"
    else:
        return "High"


# Load current config
config = load_config()

if config is None:
    st.error("Unable to load configuration. Please ensure the API is running.")
    st.stop()

# Initialize session state for form values
if "config_form" not in st.session_state:
    st.session_state.config_form = {
        "lr_low_medium": config["risk_scoring"]["loss_ratio_boundaries"]["low_medium"],
        "lr_medium_high": config["risk_scoring"]["loss_ratio_boundaries"]["medium_high"],
        "score_low_medium": config["risk_scoring"]["risk_score_boundaries"]["low_medium"],
        "score_medium_high": config["risk_scoring"]["risk_score_boundaries"]["medium_high"],
        "target_lr": config["pricing_thresholds"]["target_loss_ratio"],
        "decline_lr": config["pricing_thresholds"]["decline_loss_ratio"],
        "decline_score": config["pricing_thresholds"]["decline_risk_score"],
        "modify_terms_score": config["pricing_thresholds"]["modify_terms_risk_score"],
        "tolerance": config["pricing_thresholds"]["tolerance_percentage"]
    }

# Main layout: 2 columns
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📊 Loss Ratio Boundaries (Risk Categorization)")
    st.markdown("**Define the loss ratio thresholds that determine risk categories (Low/Medium/High)**")
    st.info("ℹ️ Risk categories across all tabs are now based on Loss Ratio, not Risk Score")

    lr_low_medium = st.number_input(
        "Low/Medium Threshold",
        min_value=0.01,
        max_value=1.99,
        value=float(st.session_state.config_form["lr_low_medium"]),
        step=0.01,
        format="%.2f",
        help="Loss ratios ≤ this value → Low Risk category"
    )

    lr_medium_high = st.number_input(
        "Medium/High Threshold",
        min_value=0.01,
        max_value=1.99,
        value=float(st.session_state.config_form["lr_medium_high"]),
        step=0.01,
        format="%.2f",
        help="Loss ratios > this value → High Risk category"
    )

    # Validation
    if lr_low_medium >= lr_medium_high:
        st.error("⚠️ Low/Medium threshold must be less than Medium/High threshold")

    st.markdown("---")

    st.subheader("🎯 Risk Score Boundaries")
    st.markdown("Define the risk score thresholds (0-100 scale)")

    score_low_medium = st.number_input(
        "Low/Medium Threshold",
        min_value=1,
        max_value=99,
        value=int(st.session_state.config_form["score_low_medium"]),
        step=1,
        help="Risk scores below this value are considered Low risk"
    )

    score_medium_high = st.number_input(
        "Medium/High Threshold",
        min_value=1,
        max_value=99,
        value=int(st.session_state.config_form["score_medium_high"]),
        step=1,
        help="Risk scores above this value are considered High risk"
    )

    # Validation
    if score_low_medium >= score_medium_high:
        st.error("⚠️ Low/Medium threshold must be less than Medium/High threshold")

    st.markdown("---")

    st.subheader("💰 Pricing Thresholds")
    st.markdown("Define thresholds for pricing recommendations")

    target_lr = st.number_input(
        "Target Loss Ratio",
        min_value=0.01,
        max_value=1.99,
        value=float(st.session_state.config_form["target_lr"]),
        step=0.01,
        format="%.2f",
        help="Target loss ratio for profitable underwriting"
    )

    decline_lr = st.number_input(
        "Decline Loss Ratio Threshold",
        min_value=0.01,
        max_value=1.99,
        value=float(st.session_state.config_form["decline_lr"]),
        step=0.01,
        format="%.2f",
        help="Loss ratios above this value trigger automatic decline recommendation"
    )

    decline_score = st.number_input(
        "Decline Risk Score Threshold",
        min_value=1,
        max_value=100,
        value=int(st.session_state.config_form["decline_score"]),
        step=1,
        help="Risk scores above this value trigger automatic decline recommendation"
    )

    modify_terms_score = st.number_input(
        "Modify Terms Risk Score Threshold",
        min_value=1,
        max_value=100,
        value=int(st.session_state.config_form["modify_terms_score"]),
        step=1,
        help="Risk scores above this value suggest modifying terms"
    )

    tolerance_pct = st.number_input(
        "Tolerance Percentage (%)",
        min_value=0.0,
        max_value=100.0,
        value=float(st.session_state.config_form["tolerance"] * 100),
        step=0.5,
        format="%.1f",
        help="Acceptable tolerance above target loss ratio (as percentage)"
    )
    tolerance = tolerance_pct / 100.0

    # Validation
    if target_lr >= decline_lr:
        st.error("⚠️ Target Loss Ratio must be less than Decline Loss Ratio")
    if modify_terms_score >= decline_score:
        st.error("⚠️ Modify Terms threshold must be less than Decline threshold")

with col2:
    st.subheader("📈 Preview: Loss Ratio → Risk Score Mapping")

    # Generate preview data
    lr_values = [i/100 for i in range(0, 151, 1)]  # 0.00 to 1.50
    risk_scores = [
        preview_lr_to_score(lr, lr_low_medium, lr_medium_high, score_low_medium, score_medium_high)
        for lr in lr_values
    ]

    # Create plotly chart
    fig = go.Figure()

    # Add main conversion curve
    fig.add_trace(go.Scatter(
        x=lr_values,
        y=risk_scores,
        mode='lines',
        name='Risk Score',
        line=dict(color='blue', width=2)
    ))

    # Add boundary lines
    fig.add_vline(x=lr_low_medium, line_dash="dash", line_color="green",
                  annotation_text=f"Low/Med ({lr_low_medium:.2f})")
    fig.add_vline(x=lr_medium_high, line_dash="dash", line_color="orange",
                  annotation_text=f"Med/High ({lr_medium_high:.2f})")

    fig.add_hline(y=score_low_medium, line_dash="dash", line_color="green",
                  annotation_text=f"Low/Med ({score_low_medium})")
    fig.add_hline(y=score_medium_high, line_dash="dash", line_color="orange",
                  annotation_text=f"Med/High ({score_medium_high})")

    # Add target and decline LR lines
    fig.add_vline(x=target_lr, line_dash="dot", line_color="blue",
                  annotation_text=f"Target LR ({target_lr:.2f})")
    fig.add_vline(x=decline_lr, line_dash="dot", line_color="red",
                  annotation_text=f"Decline LR ({decline_lr:.2f})")

    fig.update_layout(
        title="Loss Ratio to Risk Score Conversion",
        xaxis_title="Loss Ratio",
        yaxis_title="Risk Score (0-100)",
        hovermode='x unified',
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

    # Example mappings table
    st.markdown("**Example Mappings:**")
    st.markdown("*Note: Risk Band is now determined by Loss Ratio (not Risk Score)*")

    example_lrs = [0.25, 0.40, 0.50, 0.60, 0.70, 0.75, 0.85, 1.00, 1.25]
    example_data = []

    for lr in example_lrs:
        score = preview_lr_to_score(lr, lr_low_medium, lr_medium_high, score_low_medium, score_medium_high)
        # Risk band is now based on loss ratio, not risk score
        band = get_risk_band_from_lr(lr, lr_low_medium, lr_medium_high)
        example_data.append({
            "Loss Ratio": f"{lr:.2f}",
            "Risk Score": score,
            "Risk Band (by LR)": band
        })

    df_examples = pd.DataFrame(example_data)
    st.dataframe(df_examples, use_container_width=True, hide_index=True)

# Action buttons
st.markdown("---")
col_btn1, col_btn2, col_btn3, col_btn4 = st.columns(4)

with col_btn1:
    if st.button("✅ Validate Configuration", use_container_width=True):
        # Build config dict
        config_update = {
            "risk_scoring": {
                "loss_ratio_boundaries": {
                    "low_medium": lr_low_medium,
                    "medium_high": lr_medium_high
                },
                "risk_score_boundaries": {
                    "low_medium": score_low_medium,
                    "medium_high": score_medium_high
                },
                "band_labels": {
                    "low": "Low",
                    "medium": "Medium",
                    "high": "High"
                }
            },
            "pricing_thresholds": {
                "target_loss_ratio": target_lr,
                "decline_loss_ratio": decline_lr,
                "decline_risk_score": decline_score,
                "modify_terms_risk_score": modify_terms_score,
                "tolerance_percentage": tolerance
            }
        }

        result = validate_config(config_update)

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
            "risk_scoring": {
                "loss_ratio_boundaries": {
                    "low_medium": lr_low_medium,
                    "medium_high": lr_medium_high
                },
                "risk_score_boundaries": {
                    "low_medium": score_low_medium,
                    "medium_high": score_medium_high
                },
                "band_labels": {
                    "low": "Low",
                    "medium": "Medium",
                    "high": "High"
                }
            },
            "pricing_thresholds": {
                "target_loss_ratio": target_lr,
                "decline_loss_ratio": decline_lr,
                "decline_risk_score": decline_score,
                "modify_terms_risk_score": modify_terms_score,
                "tolerance_percentage": tolerance
            }
        }

        result = save_config(config_update)

        if result.get("success"):
            st.success("✅ Configuration saved successfully!")
            st.session_state.config_form = {
                "lr_low_medium": lr_low_medium,
                "lr_medium_high": lr_medium_high,
                "score_low_medium": score_low_medium,
                "score_medium_high": score_medium_high,
                "target_lr": target_lr,
                "decline_lr": decline_lr,
                "decline_score": decline_score,
                "modify_terms_score": modify_terms_score,
                "tolerance": tolerance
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
        result = reset_config()

        if result.get("success"):
            st.success("✅ Configuration reset to defaults!")
            # Clear cache and session state
            st.cache_data.clear()
            if "config_form" in st.session_state:
                del st.session_state.config_form
            st.rerun()
        else:
            st.error(f"❌ Failed to reset configuration: {result.get('message')}")

with col_btn4:
    if st.button("🔙 Reload from Server", use_container_width=True):
        st.cache_data.clear()
        if "config_form" in st.session_state:
            del st.session_state.config_form
        st.rerun()

# Display current configuration metadata
st.markdown("---")
st.caption(f"Last updated: {config['metadata']['last_updated']} | Version: {config['metadata']['version']}")
st.caption("⚠️ Note: Configuration changes take effect immediately for new predictions. Historical data is not recalculated.")
