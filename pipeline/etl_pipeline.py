import os
import sqlite3
import pandas as pd
from datetime import datetime

def run_etl_pipeline(db_path=None, scored_csv_path=None):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    if db_path is None:
        db_path = os.path.join(base_dir, 'leadgeniq.db')
        
    if scored_csv_path is None:
        scored_csv_path = os.path.join(base_dir, 'data', 'leadgen_scored.csv')
        
    print(f"[LeadGenIQ ETL] Ingesting scored lead data from {scored_csv_path}...")
    df = pd.read_csv(scored_csv_path)

    # Initialize Database Schema
    schema_file = os.path.join(base_dir, 'sql', 'schema.sql')
    views_file = os.path.join(base_dir, 'sql', 'views_and_queries.sql')

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print(f"[LeadGenIQ ETL] Applying database schema from {schema_file}...")
    with open(schema_file, 'r') as f:
        schema_sql = f.read()
    cursor.executescript(schema_sql)

    # 1. Populate sales_reps
    unique_reps = df['assigned_sales_rep'].unique()
    reps_data = []
    regions = ['North America', 'EMEA', 'APAC', 'LATAM', 'North America', 'EMEA']
    for idx, rep in enumerate(unique_reps):
        reps_data.append((rep, regions[idx % len(regions)], 250000.00))
    
    cursor.executemany(
        "INSERT INTO sales_reps (rep_name, region, quarterly_quota_usd) VALUES (?, ?, ?)",
        reps_data
    )

    # 2. Populate leads
    leads_df = df[[
        'lead_id', 'created_at', 'company_name', 'industry', 
        'company_size', 'annual_revenue_usd', 'contact_job_title', 
        'lead_source', 'assigned_sales_rep'
    ]]
    leads_df.to_sql('leads', conn, if_exists='append', index=False)

    # 3. Populate lead_metrics
    metrics_df = df[[
        'lead_id', 'website_visits', 'pricing_page_visits', 'content_downloads',
        'email_open_rate', 'email_click_rate', 'demo_requested', 
        'webinar_attended', 'decision_maker_involved'
    ]]
    metrics_df.to_sql('lead_metrics', conn, if_exists='append', index=False)

    # 4. Populate lead_scores
    scores_df = df[[
        'lead_id', 'conversion_probability', 'lead_score', 'priority_tier'
    ]].copy()
    scores_df['key_drivers'] = "Web Visits, Pricing Intent, Demo Request, Job Title Seniority"
    scores_df['scored_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    scores_df.to_sql('lead_scores', conn, if_exists='append', index=False)

    # 5. Populate sales_pipeline
    stage_probs = {
        'Prospect': 0.10, 'Contacted': 0.20, 'Qualified': 0.40,
        'Proposal Sent': 0.65, 'Negotiation': 0.85, 'Closed Won': 1.00, 'Closed Lost': 0.00
    }
    
    pipeline_df = df[['lead_id', 'pipeline_stage', 'deal_value_usd', 'converted']].copy()
    pipeline_df['win_probability'] = pipeline_df['pipeline_stage'].map(stage_probs)
    pipeline_df['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    pipeline_df.to_sql('sales_pipeline', conn, if_exists='append', index=False)

    # 6. Apply Business Intelligence Views
    print(f"[LeadGenIQ ETL] Creating analytical views from {views_file}...")
    with open(views_file, 'r') as f:
        views_sql = f.read()
    cursor.executescript(views_sql)

    conn.commit()
    
    # Print statistics
    cursor.execute("SELECT COUNT(*) FROM leads")
    total_leads = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM sales_pipeline WHERE pipeline_stage = 'Closed Won'")
    won_deals = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(deal_value_usd) FROM sales_pipeline")
    total_pipeline = cursor.fetchone()[0]

    conn.close()

    print(f"[LeadGenIQ ETL] Pipeline execution completed successfully!")
    print(f"  - Database: {db_path}")
    print(f"  - Total Ingested Leads: {total_leads:,}")
    print(f"  - Closed Won Deals: {won_deals:,}")
    print(f"  - Total Gross Pipeline Value: ${total_pipeline:,.2f}")

    return db_path

if __name__ == '__main__':
    run_etl_pipeline()
