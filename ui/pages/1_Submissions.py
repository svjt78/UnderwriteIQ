"""
Submissions Queue Page - Prioritization and filtering of submissions
"""
import os
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Submissions Queue", page_icon="📋", layout="wide")

# Get API URL from session state or environment
API_BASE_URL = st.session_state.get("api_base_url")
if not API_BASE_URL:
    API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8002")
    st.session_state["api_base_url"] = API_BASE_URL

# Page header
st.title("📋 Submissions Queue")
st.markdown("View, filter, and prioritize commercial insurance submissions")

# Helper functions
def get_risk_color(score):
    """Return color based on risk score"""
    if score <= 40:
        return "🟢"
    elif score <= 70:
        return "🟡"
    else:
        return "🔴"

def format_currency(value):
    """Format value as currency"""
    return f"${value:,.0f}"

# Load data
@st.cache_data(ttl=60)
def load_submissions():
    """Load all submissions from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/portfolio/submissions", timeout=10)
        if response.status_code == 200:
            data = response.json()
            df = pd.DataFrame(data['submissions'])
            return df
        else:
            st.error(f"Error loading submissions: {response.status_code}")
            return pd.DataFrame()
    except Exception as e:
        st.error(f"Failed to load submissions: {e}")
        return pd.DataFrame()

# Load data
with st.spinner("Loading submissions..."):
    df = load_submissions()

if df.empty:
    st.warning("No submissions found. Please ensure the API is running and data is loaded.")
    st.stop()

# Sidebar filters
st.sidebar.header("Filters")

# Search
search_query = st.sidebar.text_input(
    "🔍 Search",
    placeholder="Business name or submission ID..."
)

# Industry filter
industries = ["All"] + sorted(df['industry_name'].unique().tolist())
selected_industry = st.sidebar.selectbox("Industry", industries)

# Region filter
regions = ["All"] + sorted(df['region'].unique().tolist())
selected_region = st.sidebar.selectbox("Region", regions)

# Coverage type filter
coverages = ["All"] + sorted(df['coverage_type'].unique().tolist())
selected_coverage = st.sidebar.selectbox("Coverage Type", coverages)

# Risk band filter
st.sidebar.markdown("**Risk Score Range**")
risk_min, risk_max = st.sidebar.slider(
    "Select range",
    0, 100, (0, 100),
    help="Filter by risk score (0-100)"
)

# Priority strategy
st.sidebar.markdown("---")
st.sidebar.header("Priority Strategy")

priority_strategy = st.sidebar.radio(
    "Sort by:",
    [
        "High Risk",
        "High Premium",
        "Risk × Premium",
        "Fast Quote (Low Risk)",
        "Model Uncertainty"
    ],
    help="Select how to prioritize submissions in the queue"
)

# Apply filters
filtered_df = df.copy()

# Search filter
if search_query:
    filtered_df = filtered_df[
        filtered_df['business_name'].str.contains(search_query, case=False, na=False) |
        filtered_df['submission_id'].str.contains(search_query, case=False, na=False)
    ]

# Industry filter
if selected_industry != "All":
    filtered_df = filtered_df[filtered_df['industry_name'] == selected_industry]

# Region filter
if selected_region != "All":
    filtered_df = filtered_df[filtered_df['region'] == selected_region]

# Coverage filter
if selected_coverage != "All":
    filtered_df = filtered_df[filtered_df['coverage_type'] == selected_coverage]

# Risk score filter
filtered_df = filtered_df[
    (filtered_df['risk_score'] >= risk_min) &
    (filtered_df['risk_score'] <= risk_max)
]

# Apply priority sorting
if priority_strategy == "High Risk":
    filtered_df = filtered_df.sort_values('risk_score', ascending=False)
elif priority_strategy == "High Premium":
    filtered_df = filtered_df.sort_values('base_premium', ascending=False)
elif priority_strategy == "Risk × Premium":
    filtered_df['priority_score'] = filtered_df['risk_score'] * filtered_df['base_premium']
    filtered_df = filtered_df.sort_values('priority_score', ascending=False)
elif priority_strategy == "Fast Quote (Low Risk)":
    filtered_df = filtered_df.sort_values('risk_score', ascending=True)
else:  # Model Uncertainty - sort by scores near boundaries
    filtered_df['uncertainty'] = abs(filtered_df['risk_score'] - 55)  # 55 is midpoint
    filtered_df = filtered_df.sort_values('uncertainty', ascending=True)

# Summary metrics
st.subheader("Queue Summary")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Submissions", f"{len(filtered_df):,}")

with col2:
    total_premium = filtered_df['base_premium'].sum()
    st.metric("Total Premium", format_currency(total_premium))

with col3:
    avg_risk = filtered_df['risk_score'].mean()
    st.metric("Avg Risk Score", f"{avg_risk:.1f}")

with col4:
    high_risk_pct = (filtered_df['risk_score'] > 70).sum() / len(filtered_df) * 100 if len(filtered_df) > 0 else 0
    st.metric("High Risk %", f"{high_risk_pct:.1f}%")

with col5:
    avg_lr = filtered_df['predicted_lr'].mean() if 'predicted_lr' in filtered_df.columns else 0
    st.metric("Avg Expected LR", f"{avg_lr:.3f}")

st.markdown("---")

# Risk distribution chart
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Risk Score Distribution")
    fig = px.histogram(
        filtered_df,
        x='risk_score',
        nbins=20,
        color_discrete_sequence=['#1f77b4'],
        labels={'risk_score': 'Risk Score', 'count': 'Count'}
    )
    fig.add_vline(x=40, line_dash="dash", line_color="green", annotation_text="Low/Med")
    fig.add_vline(x=70, line_dash="dash", line_color="red", annotation_text="Med/High")
    fig.update_layout(showlegend=False, height=250)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Risk Bands")
    risk_bands = pd.cut(
        filtered_df['risk_score'],
        bins=[0, 40, 70, 100],
        labels=['Low (0-40)', 'Medium (41-70)', 'High (71-100)']
    ).value_counts()

    fig = px.pie(
        values=risk_bands.values,
        names=risk_bands.index,
        color=risk_bands.index,
        color_discrete_map={
            'Low (0-40)': '#388e3c',
            'Medium (41-70)': '#f57c00',
            'High (71-100)': '#d32f2f'
        }
    )
    fig.update_layout(showlegend=True, height=250)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Submissions table
st.subheader(f"Submissions ({len(filtered_df)} shown)")

# Prepare display dataframe
display_df = filtered_df[[
    'submission_id',
    'business_name',
    'industry_name',
    'region',
    'coverage_type',
    'desired_limit',
    'desired_deductible',
    'base_premium',
    'risk_score',
    'predicted_lr',
    'status'
]].copy()

display_df.columns = [
    'Submission ID',
    'Business Name',
    'Industry',
    'Region',
    'Coverage',
    'Limit',
    'Deductible',
    'Premium',
    'Risk Score',
    'Expected LR',
    'Status'
]

# Format currency columns
display_df['Limit'] = display_df['Limit'].apply(lambda x: format_currency(x))
display_df['Deductible'] = display_df['Deductible'].apply(lambda x: format_currency(x))
display_df['Premium'] = display_df['Premium'].apply(lambda x: format_currency(x))

# Add risk indicator
display_df['Risk'] = display_df['Risk Score'].apply(get_risk_color)

# Reorder columns
display_df = display_df[[
    'Risk',
    'Submission ID',
    'Business Name',
    'Industry',
    'Region',
    'Coverage',
    'Limit',
    'Deductible',
    'Premium',
    'Risk Score',
    'Expected LR',
    'Status'
]]

# Display table with selection
selected_indices = st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
    height=400
)

# Export option
st.download_button(
    label="📥 Export to CSV",
    data=filtered_df.to_csv(index=False),
    file_name="submissions_queue.csv",
    mime="text/csv"
)

# Submission selection
st.markdown("---")
st.subheader("View Submission Details")

submission_ids = filtered_df['submission_id'].tolist()
selected_id = st.selectbox(
    "Select a submission to view details:",
    submission_ids,
    format_func=lambda x: f"{x} - {filtered_df[filtered_df['submission_id']==x]['business_name'].iloc[0]}"
)

if st.button("🔍 View Details", type="primary"):
    st.session_state.selected_submission_id = selected_id
    st.info(f"Navigate to **Submission Details** page to view {selected_id}")
    # Note: In a real multi-page app, you could use st.switch_page() if available

# Footer
st.markdown("---")
st.caption(f"Showing {len(filtered_df)} of {len(df)} total submissions | Priority: {priority_strategy}")
