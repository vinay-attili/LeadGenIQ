import os
import pandas as pd
import numpy as np

def generate_revenue_forecast(df=None):
    if df is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        scored_csv = os.path.join(base_dir, 'data', 'leadgen_scored.csv')
        if not os.path.exists(scored_csv):
            scored_csv = os.path.join(base_dir, 'data', 'leadgen_raw.csv')
        df = pd.read_csv(scored_csv)

    print("[LeadGenIQ Forecast] Generating predictive revenue forecast analysis...")

    stage_probabilities = {
        'Prospect': 0.10,
        'Contacted': 0.20,
        'Qualified': 0.40,
        'Proposal Sent': 0.65,
        'Negotiation': 0.85,
        'Closed Won': 1.00,
        'Closed Lost': 0.00
    }

    df['stage_win_probability'] = df['pipeline_stage'].map(stage_probabilities)
    
    # If conversion probability exists from ML model, combine stage prob with model propensity
    if 'conversion_probability' in df.columns:
        df['combined_forecast_prob'] = (df['stage_win_probability'] * 0.5 + df['conversion_probability'] * 0.5)
    else:
        df['combined_forecast_prob'] = df['stage_win_probability']

    df['weighted_forecast_usd'] = df['deal_value_usd'] * df['combined_forecast_prob']

    # Forecast by Industry
    forecast_by_industry = df.groupby('industry').agg(
        total_leads=('lead_id', 'count'),
        total_pipeline_value=('deal_value_usd', 'sum'),
        weighted_forecast=('weighted_forecast_usd', 'sum'),
        avg_lead_score=('lead_score', 'mean') if 'lead_score' in df.columns else ('deal_value_usd', 'count')
    ).reset_index()

    # Forecast by Priority Tier
    if 'priority_tier' in df.columns:
        forecast_by_tier = df.groupby('priority_tier').agg(
            total_leads=('lead_id', 'count'),
            total_pipeline_value=('deal_value_usd', 'sum'),
            weighted_forecast=('weighted_forecast_usd', 'sum')
        ).reset_index()
    else:
        forecast_by_tier = pd.DataFrame()

    print("[LeadGenIQ Forecast] Revenue Forecast Summary:")
    print(f"  - Total Pipeline Value: ${df['deal_value_usd'].sum():,.2f}")
    print(f"  - Weighted Forecast Revenue: ${df['weighted_forecast_usd'].sum():,.2f}")

    return df, forecast_by_industry, forecast_by_tier

if __name__ == '__main__':
    generate_revenue_forecast()
