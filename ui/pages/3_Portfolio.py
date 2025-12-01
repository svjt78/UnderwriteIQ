"""
Portfolio Dashboard Page - Portfolio-level analytics and insights
"""
import os
import streamlit as st
import requests
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="Portfolio Dashboard", page_icon="📊", layout="wide")

# Get API URL from session state or environment
API_BASE_URL = st.session_state.get("api_base_url")
if not API_BASE_URL:
    API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8002")
    st.session_state["api_base_url"] = API_BASE_URL

# Page header
st.title("📊 Portfolio Dashboard")
st.markdown("Comprehensive portfolio-level risk and profitability analytics")

# Load config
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
        "risk_scoring": {"risk_score_boundaries": {"low_medium": 40, "medium_high": 70}},
        "pricing_thresholds": {"target_loss_ratio": 0.70}
    }

config = load_config()
score_bounds = config["risk_scoring"]["risk_score_boundaries"]
low_medium_threshold = score_bounds["low_medium"]
medium_high_threshold = score_bounds["medium_high"]
target_lr = config["pricing_thresholds"]["target_loss_ratio"]

# Load portfolio data
@st.cache_data(ttl=60)
def load_portfolio_data():
    """Load portfolio analytics from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/portfolio", timeout=10)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Failed to load portfolio data: {e}")
        return None

with st.spinner("Loading portfolio analytics..."):
    portfolio_data = load_portfolio_data()

if not portfolio_data:
    st.warning("Unable to load portfolio data. Please ensure the API is running.")
    st.stop()

# Extract data
kpis = portfolio_data['kpis']
risk_premium_data = pd.DataFrame(portfolio_data['risk_premium_data'])
lr_by_industry = pd.DataFrame(portfolio_data['lr_by_industry'])
concentration = portfolio_data['concentration']

# ===== KPI STRIP =====
st.subheader("Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "Total Expected Premium",
        f"${kpis['total_premium']:,.0f}"
    )

with col2:
    lr_delta = kpis['portfolio_expected_lr'] - target_lr
    st.metric(
        "Portfolio Expected LR",
        f"{kpis['portfolio_expected_lr']:.3f}",
        delta=f"{lr_delta:+.3f}",
        delta_color="inverse"  # Lower is better for LR
    )

with col3:
    st.metric(
        "Total Submissions",
        f"{kpis['total_submissions']:,}"
    )

with col4:
    st.metric(
        "High-Risk Ratio",
        f"{kpis['high_risk_ratio']*100:.1f}%"
    )

with col5:
    # Top industry
    top_industry = kpis['top_industries'][0] if kpis['top_industries'] else {"industry": "N/A"}
    st.metric(
        "Top Industry",
        top_industry['industry']
    )

st.markdown("---")

# ===== VISUALIZATIONS =====
# Row 1: Risk vs Premium Scatter and LR by Industry
col1, col2 = st.columns(2)

with col1:
    st.subheader("Risk vs Premium Analysis")

    # Use risk_band from API (now based on loss ratio, not risk score)
    # The risk_band field is already in the data from the API

    fig = px.scatter(
        risk_premium_data,
        x='base_premium',
        y='risk_score',
        color='risk_band',
        color_discrete_map={
            'Low': '#388e3c',
            'Medium': '#f57c00',
            'High': '#d32f2f'
        },
        hover_data=['business_name', 'predicted_lr'],
        labels={
            'base_premium': 'Base Premium ($)',
            'risk_score': 'Risk Score',
            'risk_band': 'Risk Band (by Loss Ratio)'
        },
        title="Risk Score vs Premium Distribution"
    )

    fig.add_hline(y=low_medium_threshold, line_dash="dash", line_color="green",
                  annotation_text=f"Low/Medium ({low_medium_threshold})")
    fig.add_hline(y=medium_high_threshold, line_dash="dash", line_color="red",
                  annotation_text=f"Medium/High ({medium_high_threshold})")

    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Expected LR by Industry")

    # Sort by premium
    lr_by_industry_sorted = lr_by_industry.sort_values('total_premium', ascending=True)

    fig = go.Figure()

    # Add actual LR bars
    fig.add_trace(go.Bar(
        y=lr_by_industry_sorted['industry'],
        x=lr_by_industry_sorted['avg_lr'],
        name='Expected LR',
        orientation='h',
        marker_color=['#d32f2f' if lr > target_lr else '#388e3c' for lr in lr_by_industry_sorted['avg_lr']]
    ))

    # Add target LR line
    fig.add_vline(x=target_lr, line_dash="dash", line_color="blue",
                  annotation_text=f"Target LR ({target_lr:.2f})")

    fig.update_layout(
        title="Average Loss Ratio by Industry",
        xaxis_title="Loss Ratio",
        yaxis_title="Industry",
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

# Row 2: Concentration Analysis
st.markdown("---")
st.subheader("Concentration Analysis")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Premium Distribution by Region**")

    region_data = pd.DataFrame(concentration['by_region'])

    fig = px.pie(
        region_data,
        values='premium',
        names='region',
        title="Premium by Region",
        hole=0.4
    )

    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(height=350)

    st.plotly_chart(fig, use_container_width=True)

    # Display table
    st.dataframe(
        region_data.sort_values('premium', ascending=False),
        hide_index=True,
        use_container_width=True
    )

with col2:
    st.markdown("**Premium Distribution by Coverage Type**")

    coverage_data = pd.DataFrame(concentration['by_coverage'])

    fig = px.pie(
        coverage_data,
        values='premium',
        names='coverage_type',
        title="Premium by Coverage Type",
        hole=0.4
    )

    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(height=350)

    st.plotly_chart(fig, use_container_width=True)

    # Display table
    st.dataframe(
        coverage_data.sort_values('premium', ascending=False),
        hide_index=True,
        use_container_width=True
    )

# Detailed Industry Table
st.markdown("---")
st.subheader("Industry Performance Details")

# Prepare industry table
industry_table = lr_by_industry[['industry', 'count', 'total_premium', 'avg_lr', 'target_lr']].copy()
industry_table.columns = ['Industry', 'Submissions', 'Total Premium', 'Avg LR', 'Target LR']

# Format premium
industry_table['Total Premium'] = industry_table['Total Premium'].apply(lambda x: f"${x:,.0f}")

# Add variance column
industry_table['LR Variance'] = lr_by_industry['avg_lr'] - lr_by_industry['target_lr']

# Sort by total premium
industry_table = industry_table.sort_values('LR Variance', ascending=False)

st.dataframe(
    industry_table,
    hide_index=True,
    use_container_width=True,
    height=300
)

# Portfolio Insights
st.markdown("---")
st.subheader("Portfolio Insights & Recommendations")

# Generate insights
insights = []

# LR insight
if kpis['portfolio_expected_lr'] > target_lr:
    insights.append(f"⚠️ **Portfolio LR ({kpis['portfolio_expected_lr']:.3f}) exceeds target ({target_lr:.2f})** - Consider rate increases or stricter underwriting guidelines")
else:
    insights.append(f"✅ **Portfolio LR ({kpis['portfolio_expected_lr']:.3f}) is within target** - Profitability outlook is favorable")

# High risk ratio insight
if kpis['high_risk_ratio'] > 0.25:
    insights.append(f"⚠️ **{kpis['high_risk_ratio']*100:.1f}% of submissions are high-risk** - Review appetite and pricing adequacy for high-risk accounts")

# Industry insights
worst_industry = lr_by_industry.loc[lr_by_industry['avg_lr'].idxmax()]
if worst_industry['avg_lr'] > 0.80:
    insights.append(f"⚠️ **{worst_industry['industry']} showing elevated LR ({worst_industry['avg_lr']:.3f})** - Recommend tightening underwriting guidelines or exiting segment")

# Best industry
best_industry = lr_by_industry.loc[lr_by_industry['avg_lr'].idxmin()]
insights.append(f"✅ **{best_industry['industry']} performing well (LR: {best_industry['avg_lr']:.3f})** - Consider growth opportunities in this segment")

# Concentration insights
top_region = pd.DataFrame(concentration['by_region']).sort_values('premium', ascending=False).iloc[0]
if top_region['percentage'] > 40:
    insights.append(f"⚠️ **High geographic concentration in {top_region['region']} ({top_region['percentage']:.1f}%)** - Diversification recommended to reduce catastrophic risk exposure")

# Display insights
for insight in insights:
    st.markdown(insight)

# AI-powered insights (optional)
st.markdown("---")
st.subheader("🤖 Ask AI About Portfolio")

portfolio_questions = [
    "Summarize the portfolio's risk profile",
    "Which industries are driving portfolio loss ratio?",
    "What concentration risks exist?",
    "How can we improve portfolio profitability?"
]

selected_question = st.selectbox("Select a question:", portfolio_questions)

if st.button("Ask AI", type="primary"):
    with st.spinner("Generating AI insights..."):
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/explain",
                json={
                    "context_type": "portfolio",
                    "question": selected_question
                },
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                st.markdown("**AI Response:**")
                st.info(result['explanation'])
            else:
                st.error(f"Error: {response.status_code}")
        except Exception as e:
            st.error(f"AI request failed: {e}")

# Export options
st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    # Export industry data
    st.download_button(
        label="📥 Export Industry Data",
        data=lr_by_industry.to_csv(index=False),
        file_name="portfolio_industry_analysis.csv",
        mime="text/csv"
    )

with col2:
    # Export concentration data
    combined_concentration = pd.concat([
        pd.DataFrame(concentration['by_region']),
        pd.DataFrame(concentration['by_coverage'])
    ])
    st.download_button(
        label="📥 Export Concentration Data",
        data=combined_concentration.to_csv(index=False),
        file_name="portfolio_concentration.csv",
        mime="text/csv"
    )

# Footer
st.markdown("---")
st.caption(f"Portfolio Analytics | {kpis['total_submissions']} submissions | ${kpis['total_premium']:,.0f} total premium")
