import os
import sqlite3
import joblib
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="LeadGenIQ | Predictive Lead Scoring & Sales Pipeline Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1F4E79;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 1.0rem;
        color: #595959;
        margin-bottom: 20px;
    }
    .metric-card {
        background-color: #F8F9FA;
        border-radius: 8px;
        padding: 15px;
        border-left: 5px solid #1F4E79;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'leadgeniq.db')
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'lead_scoring_model.pkl')

@st.cache_data(ttl=30)
def load_data():
    if not os.path.exists(DB_PATH):
        return None, None, None, None
    conn = sqlite3.connect(DB_PATH)
    df_pipeline = pd.read_sql_query("SELECT * FROM vw_pipeline_health", conn)
    df_leads = pd.read_sql_query("SELECT * FROM vw_lead_prioritization", conn)
    df_reps = pd.read_sql_query("SELECT * FROM vw_sales_rep_performance", conn)
    df_market = pd.read_sql_query("SELECT * FROM vw_market_intelligence", conn)
    conn.close()
    return df_pipeline, df_leads, df_reps, df_market

df_pipeline, df_leads, df_reps, df_market = load_data()

# Header Section
st.markdown('<p class="main-header">⚡ LeadGenIQ - Predictive Lead Scoring & Sales Pipeline Dashboard</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Data-driven prospect prioritization, ML conversion propensity, and sales forecasting intelligence</p>', unsafe_allow_html=True)

if df_leads is None:
    st.warning("Database leadgeniq.db not found! Run 'python main.py' to initialize the data pipeline.")
    st.stop()

# Sidebar Filters
st.sidebar.header("🔍 Global Filters")

selected_industries = st.sidebar.multiselect("Filter Industry", options=df_leads['industry'].unique(), default=df_leads['industry'].unique())
selected_tiers = st.sidebar.multiselect("Filter Priority Tier", options=df_leads['priority_tier'].unique(), default=df_leads['priority_tier'].unique())
selected_sources = st.sidebar.multiselect("Filter Lead Source", options=df_leads['lead_source'].unique(), default=df_leads['lead_source'].unique())

filtered_leads = df_leads[
    (df_leads['industry'].isin(selected_industries)) &
    (df_leads['priority_tier'].isin(selected_tiers)) &
    (df_leads['lead_source'].isin(selected_sources))
]

# Tabs Layout
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Executive Pipeline Overview", 
    "🎯 Interactive ML Scoring Calculator", 
    "📋 Lead Prioritization Worktable", 
    "🏆 Sales Rep Leaderboard"
])

# Tab 1: Executive Overview
with tab1:
    col1, col2, col3, col4 = st.columns(4)

    total_leads_count = len(filtered_leads)
    gross_pipeline = filtered_leads['deal_value_usd'].sum()
    hot_leads_count = len(filtered_leads[filtered_leads['priority_tier'] == 'Hot (80-100)'])
    avg_score = filtered_leads['lead_score'].mean() if total_leads_count > 0 else 0

    col1.metric("Total Active Leads", f"{total_leads_count:,}")
    col2.metric("Gross Pipeline Value", f"${gross_pipeline:,.0f}")
    col3.metric("High-Value Hot Leads", f"{hot_leads_count:,} ({ (hot_leads_count/total_leads_count*100 if total_leads_count > 0 else 0):.1f}%)")
    col4.metric("Avg Lead Score", f"{avg_score:.1f} / 100")

    st.markdown("---")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Sales Pipeline Conversion Funnel")
        funnel_data = filtered_leads.groupby('pipeline_stage')['deal_value_usd'].sum().reset_index()
        stage_order = ['Prospect', 'Contacted', 'Qualified', 'Proposal Sent', 'Negotiation', 'Closed Won', 'Closed Lost']
        funnel_data['pipeline_stage'] = pd.Categorical(funnel_data['pipeline_stage'], categories=stage_order, ordered=True)
        funnel_data = funnel_data.sort_values('pipeline_stage')
        
        fig_funnel = px.funnel(funnel_data, x='deal_value_usd', y='pipeline_stage', color='pipeline_stage',
                               color_discrete_sequence=px.colors.sequential.Blues_r)
        st.plotly_chart(fig_funnel, use_container_width=True)

    with chart_col2:
        st.subheader("Gross vs Weighted Pipeline Value by Industry")
        ind_summary = filtered_leads.groupby('industry').agg(
            gross_val=('deal_value_usd', 'sum'),
            avg_score=('lead_score', 'mean')
        ).reset_index()
        fig_ind = px.bar(ind_summary, x='industry', y='gross_val', color='avg_score',
                         color_continuous_scale='Viridis', labels={'gross_val': 'Pipeline Value ($)', 'avg_score': 'Avg Score'})
        st.plotly_chart(fig_ind, use_container_width=True)

# Tab 2: Interactive ML Calculator
with tab2:
    st.subheader("🎯 Real-Time ML Lead Propensity Calculator")
    st.markdown("Input prospective lead attributes below to evaluate immediate conversion probability and priority tier.")

    calc_col1, calc_col2 = st.columns(2)

    with calc_col1:
        calc_industry = st.selectbox("Company Industry", options=['SaaS', 'Finance', 'Healthcare', 'E-commerce', 'Manufacturing', 'Retail', 'Telecommunications', 'Education'])
        calc_size = st.selectbox("Company Size", options=['Startup (1-50)', 'SMB (51-200)', 'Mid-Market (201-1000)', 'Enterprise (1000+)'])
        calc_revenue = st.number_input("Annual Revenue ($)", min_value=100000, max_value=500000000, value=5000000, step=500000)
        calc_source = st.selectbox("Lead Source", options=['Inbound Organic', 'LinkedIn Ads', 'Paid Search', 'Cold Email Outbound', 'Webinar Signup', 'Content Download', 'Customer Referral', 'Industry Conference'])

    with calc_col2:
        calc_visits = st.slider("Website Page Visits", 1, 50, 12)
        calc_pricing = st.slider("Pricing Page Visits", 0, 15, 4)
        calc_downloads = st.slider("Content Downloads", 0, 8, 2)
        calc_email_open = st.slider("Email Open Rate (%)", 0, 100, 65) / 100.0
        calc_email_click = st.slider("Email Click Rate (%)", 0, 100, 35) / 100.0
        calc_demo = st.checkbox("Demo Requested?", value=True)
        calc_webinar = st.checkbox("Webinar Attended?", value=False)
        calc_decision = st.checkbox("Decision Maker Involved?", value=True)

    if st.button("🚀 Calculate Lead Score"):
        if os.path.exists(MODEL_PATH):
            model_pipeline = joblib.load(MODEL_PATH)
            
            sample_df = pd.DataFrame([{
                'annual_revenue_usd': calc_revenue,
                'website_visits': calc_visits,
                'pricing_page_visits': calc_pricing,
                'content_downloads': calc_downloads,
                'email_open_rate': calc_email_open,
                'email_click_rate': calc_email_click,
                'demo_requested': 1 if calc_demo else 0,
                'webinar_attended': 1 if calc_webinar else 0,
                'decision_maker_involved': 1 if calc_decision else 0,
                'engagement_velocity': calc_visits + (calc_pricing * 3) + (calc_downloads * 2),
                'email_intent_score': calc_email_open * 0.4 + calc_email_click * 0.6,
                'industry': calc_industry,
                'company_size': calc_size,
                'lead_source': calc_source
            }])

            prob = model_pipeline.predict_proba(sample_df)[0, 1]
            score = int(round(prob * 100))
            
            if score >= 80:
                tier = "Hot (80-100)"
                color = "green"
                action = "🔥 High Priority! Assign to senior account executive immediately for direct outreach."
            elif score >= 50:
                tier = "Warm (50-79)"
                color = "orange"
                action = "⚡ Warm Prospect! Enroll in automated email nurture sequence and schedule discovery call."
            else:
                tier = "Cold (0-49)"
                color = "red"
                action = "❄️ Cold Lead. Keep in long-term marketing drip feed."

            st.markdown(f"### Predicted Lead Score: **{score} / 100**")
            st.markdown(f"### Priority Tier: **:{color}[{tier}]** (Conversion Probability: **{prob*100:.1f}%**)")
            st.info(f"**Recommended Action**: {action}")
        else:
            st.error("Model pipeline file missing. Please train the model first.")

# Tab 3: Lead Prioritization Matrix
with tab3:
    st.subheader("📋 Top Prioritized Prospect Matrix")
    
    st.dataframe(
        filtered_leads[['lead_id', 'company_name', 'industry', 'lead_score', 'priority_tier', 'conversion_probability_pct', 'pipeline_stage', 'deal_value_usd', 'assigned_sales_rep']],
        column_config={
            "lead_score": st.column_config.ProgressColumn("Lead Score", min_value=0, max_value=100, format="%d"),
            "deal_value_usd": st.column_config.NumberColumn("Deal Value ($)", format="$%d"),
            "conversion_probability_pct": st.column_config.NumberColumn("Conversion Prob (%)", format="%.1f%%")
        },
        use_container_width=True,
        hide_index=True
    )

# Tab 4: Sales Rep Leaderboard
with tab4:
    st.subheader("🏆 Sales Representative Quota & Performance Leaderboard")
    
    fig_reps = px.bar(
        df_reps, 
        x='rep_name', 
        y=['closed_won_revenue_usd', 'quarterly_quota_usd'],
        barmode='group',
        labels={'value': 'USD ($)', 'rep_name': 'Sales Representative'},
        title="Closed Revenue vs Quarterly Quota"
    )
    st.plotly_chart(fig_reps, use_container_width=True)

    st.dataframe(df_reps, use_container_width=True, hide_index=True)
