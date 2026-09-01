import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_leadgen_dataset(num_records=5000, seed=42):
    np.random.seed(seed)
    random.seed(seed)

    print(f"[LeadGenIQ] Generating {num_records} realistic CRM lead records...")

    industries = ['SaaS', 'Finance', 'Healthcare', 'E-commerce', 'Manufacturing', 'Retail', 'Telecommunications', 'Education']
    industry_weights = [0.25, 0.18, 0.15, 0.12, 0.10, 0.08, 0.07, 0.05]

    company_sizes = ['Startup (1-50)', 'SMB (51-200)', 'Mid-Market (201-1000)', 'Enterprise (1000+)']
    company_size_weights = [0.35, 0.35, 0.20, 0.10]

    job_titles = ['VP of Sales', 'Chief Technology Officer', 'Director of Marketing', 'Head of Revenue Ops', 
                  'Product Lead', 'CEO / Founder', 'Procurement Director', 'Sales Operations Manager']

    lead_sources = ['Inbound Organic', 'LinkedIn Ads', 'Paid Search', 'Cold Email Outbound', 
                    'Webinar Signup', 'Content Download', 'Customer Referral', 'Industry Conference']

    sales_reps = ['Alex Morgan', 'Sarah Chen', 'Marcus Vance', 'Elena Rostova', 'David Miller', 'Priya Sharma']

    company_prefixes = ['Apex', 'Nexus', 'Synergy', 'Vanguard', 'Omni', 'Pulse', 'Hyper', 'Cloud', 'Quantum', 'Starlight', 'Aero', 'Zenith']
    company_suffixes = ['Solutions', 'Technologies', 'Systems', 'Labs', 'Global', 'Networks', 'Analytics', 'Digital', 'Group', 'Dynamics']

    records = []
    base_date = datetime.now() - timedelta(days=180)

    for i in range(1, num_records + 1):
        lead_id = f"LD-{10000 + i}"
        days_offset = random.randint(0, 179)
        seconds_offset = random.randint(0, 86400)
        created_at = base_date + timedelta(days=days_offset, seconds=seconds_offset)
        
        company = f"{random.choice(company_prefixes)} {random.choice(company_suffixes)}"
        industry = np.random.choice(industries, p=industry_weights)
        company_size = np.random.choice(company_sizes, p=company_size_weights)
        
        if company_size == 'Startup (1-50)':
            revenue = round(random.uniform(250000, 2000000), -4)
            deal_value = round(random.uniform(5000, 25000), -3)
        elif company_size == 'SMB (51-200)':
            revenue = round(random.uniform(2000000, 15000000), -4)
            deal_value = round(random.uniform(15000, 60000), -3)
        elif company_size == 'Mid-Market (201-1000)':
            revenue = round(random.uniform(15000000, 75000000), -5)
            deal_value = round(random.uniform(50000, 180000), -3)
        else:
            revenue = round(random.uniform(75000000, 500000000), -6)
            deal_value = round(random.uniform(150000, 600000), -4)

        job_title = random.choice(job_titles)
        lead_source = random.choice(lead_sources)
        sales_rep = random.choice(sales_reps)

        # Engagement metrics
        website_visits = int(np.random.negative_binomial(3, 0.25)) + 1
        pricing_page_visits = int(min(website_visits, np.random.poisson(1.8)))
        content_downloads = int(np.random.poisson(1.2))
        email_open_rate = round(min(1.0, max(0.0, np.random.normal(0.45, 0.20))), 2)
        email_click_rate = round(min(email_open_rate, max(0.0, np.random.normal(0.20, 0.15))), 2)
        
        demo_requested = 1 if (pricing_page_visits > 2 and random.random() < 0.65) or random.random() < 0.12 else 0
        webinar_attended = 1 if (lead_source == 'Webinar Signup' or random.random() < 0.22) else 0
        decision_maker = 1 if any(term in job_title for term in ['VP', 'Chief', 'Director', 'CEO', 'Head']) else 0

        # Calculate a underlying ground-truth propensity logit
        score_logit = (
            -2.5
            + 0.12 * pricing_page_visits
            + 0.08 * website_visits
            + 1.5 * demo_requested
            + 0.8 * decision_maker
            + 0.6 * webinar_attended
            + 1.2 * email_click_rate
            + 0.5 * (1 if lead_source in ['Customer Referral', 'Inbound Organic'] else 0)
            + 0.4 * (1 if company_size in ['Mid-Market (201-1000)', 'Enterprise (1000+)'] else 0)
        )
        
        prob_convert = 1 / (1 + np.exp(-score_logit))
        converted = 1 if random.random() < prob_convert else 0

        # Pipeline stage based on converted flag & recency
        if converted == 1:
            stage_probs = [0.0, 0.0, 0.10, 0.20, 0.30, 0.40] # Qualified, Proposal, Negotiation, Closed Won
            pipeline_stage = np.random.choice(['Qualified', 'Proposal Sent', 'Negotiation', 'Closed Won'], p=[0.10, 0.20, 0.30, 0.40])
        else:
            pipeline_stage = np.random.choice(['Prospect', 'Contacted', 'Qualified', 'Closed Lost'], p=[0.35, 0.30, 0.10, 0.25])

        records.append({
            'lead_id': lead_id,
            'created_at': created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'company_name': company,
            'industry': industry,
            'company_size': company_size,
            'annual_revenue_usd': revenue,
            'contact_job_title': job_title,
            'lead_source': lead_source,
            'assigned_sales_rep': sales_rep,
            'website_visits': website_visits,
            'pricing_page_visits': pricing_page_visits,
            'content_downloads': content_downloads,
            'email_open_rate': email_open_rate,
            'email_click_rate': email_click_rate,
            'demo_requested': demo_requested,
            'webinar_attended': webinar_attended,
            'decision_maker_involved': decision_maker,
            'deal_value_usd': deal_value,
            'pipeline_stage': pipeline_stage,
            'converted': converted
        })

    df = pd.DataFrame(records)
    
    output_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(output_dir, exist_ok=True)
    raw_csv_path = os.path.join(output_dir, 'leadgen_raw.csv')
    df.to_csv(raw_csv_path, index=False)
    print(f"[LeadGenIQ] Successfully generated dataset with {len(df)} records -> {raw_csv_path}")

    return df

if __name__ == '__main__':
    generate_leadgen_dataset()
