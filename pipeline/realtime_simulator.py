import os
import time
import random
import sqlite3
import joblib
import pandas as pd
from datetime import datetime

def simulate_realtime_leads(num_events=5, delay_seconds=1.0):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    model_path = os.path.join(base_dir, 'models', 'lead_scoring_model.pkl')
    db_path = os.path.join(base_dir, 'leadgeniq.db')

    if not os.path.exists(model_path):
        print(f"[LeadGenIQ Stream] Error: Model file {model_path} not found. Run model training first.")
        return

    pipeline = joblib.load(model_path)
    print(f"[LeadGenIQ Stream] Streaming real-time incoming leads simulator (Events: {num_events})...")

    industries = ['SaaS', 'Finance', 'Healthcare', 'E-commerce', 'Manufacturing']
    sources = ['Inbound Organic', 'LinkedIn Ads', 'Cold Email Outbound', 'Webinar Signup']
    reps = ['Alex Morgan', 'Sarah Chen', 'Marcus Vance', 'Elena Rostova', 'David Miller', 'Priya Sharma']
    sizes = ['Startup (1-50)', 'SMB (51-200)', 'Mid-Market (201-1000)', 'Enterprise (1000+)']

    conn = sqlite3.connect(db_path)

    for i in range(1, num_events + 1):
        lead_id = f"LIVE-{random.randint(1000, 9999)}"
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        company = f"LiveCorp-{random.randint(100, 999)}"
        industry = random.choice(industries)
        company_size = random.choice(sizes)
        annual_revenue = random.choice([500000, 2500000, 15000000, 80000000])
        lead_source = random.choice(sources)
        rep = random.choice(reps)
        
        visits = random.randint(1, 20)
        pricing_visits = random.randint(0, min(visits, 8))
        downloads = random.randint(0, 5)
        open_rate = round(random.uniform(0.1, 0.9), 2)
        click_rate = round(random.uniform(0.0, open_rate), 2)
        demo = 1 if pricing_visits > 3 or random.random() < 0.2 else 0
        webinar = 1 if random.random() < 0.3 else 0
        decision_maker = 1 if random.random() < 0.5 else 0

        # Feature dataframe for model inference
        sample_df = pd.DataFrame([{
            'annual_revenue_usd': annual_revenue,
            'website_visits': visits,
            'pricing_page_visits': pricing_visits,
            'content_downloads': downloads,
            'email_open_rate': open_rate,
            'email_click_rate': click_rate,
            'demo_requested': demo,
            'webinar_attended': webinar,
            'decision_maker_involved': decision_maker,
            'engagement_velocity': visits + (pricing_visits * 3) + (downloads * 2),
            'email_intent_score': open_rate * 0.4 + click_rate * 0.6,
            'industry': industry,
            'company_size': company_size,
            'lead_source': lead_source
        }])

        prob = pipeline.predict_proba(sample_df)[0, 1]
        score = int(round(prob * 100))
        tier = 'Hot (80-100)' if score >= 80 else ('Warm (50-79)' if score >= 50 else 'Cold (0-49)')
        deal_val = float(random.choice([15000, 35000, 75000, 150000]))

        # Insert live lead into SQLite
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO leads (lead_id, created_at, company_name, industry, company_size, annual_revenue_usd, contact_job_title, lead_source, assigned_sales_rep) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (lead_id, created_at, company, industry, company_size, annual_revenue, 'VP of Operations', lead_source, rep)
        )
        cursor.execute(
            "INSERT INTO lead_metrics (lead_id, website_visits, pricing_page_visits, content_downloads, email_open_rate, email_click_rate, demo_requested, webinar_attended, decision_maker_involved) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (lead_id, visits, pricing_visits, downloads, open_rate, click_rate, demo, webinar, decision_maker)
        )
        cursor.execute(
            "INSERT INTO lead_scores (lead_id, conversion_probability, lead_score, priority_tier, key_drivers, scored_at) VALUES (?, ?, ?, ?, ?, ?)",
            (lead_id, float(prob), score, tier, 'Live Streamed Intent', created_at)
        )
        cursor.execute(
            "INSERT INTO sales_pipeline (lead_id, pipeline_stage, deal_value_usd, win_probability, converted, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (lead_id, 'Qualified' if score >= 70 else 'Prospect', deal_val, float(prob), 1 if score >= 75 else 0, created_at)
        )
        conn.commit()

        print(f"  [STREAM #{i}] {lead_id} | {company} ({industry}) -> Score: {score}/100 [{tier}] | Deal: ${deal_val:,.0f} | Rep: {rep}")
        time.sleep(delay_seconds)

    conn.close()
    print("[LeadGenIQ Stream] Real-time event streaming simulation complete.")

if __name__ == '__main__':
    simulate_realtime_leads(num_events=3, delay_seconds=0.5)
