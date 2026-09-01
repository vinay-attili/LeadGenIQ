-- ============================================================
-- LeadGenIQ - Enterprise SQL Data Warehouse Schema (SQLite/Postgres compatible)
-- ============================================================

DROP TABLE IF EXISTS revenue_forecasts;
DROP TABLE IF EXISTS sales_pipeline;
DROP TABLE IF EXISTS lead_scores;
DROP TABLE IF EXISTS lead_metrics;
DROP TABLE IF EXISTS leads;
DROP TABLE IF EXISTS sales_reps;

-- 1. Sales Representatives Master
CREATE TABLE sales_reps (
    rep_id INTEGER PRIMARY KEY AUTOINCREMENT,
    rep_name TEXT NOT NULL UNIQUE,
    region TEXT NOT NULL,
    quarterly_quota_usd DECIMAL(12,2) NOT NULL DEFAULT 150000.00
);

-- 2. Leads Master Table
CREATE TABLE leads (
    lead_id TEXT PRIMARY KEY,
    created_at TIMESTAMP NOT NULL,
    company_name TEXT NOT NULL,
    industry TEXT NOT NULL,
    company_size TEXT NOT NULL,
    annual_revenue_usd DECIMAL(15,2),
    contact_job_title TEXT NOT NULL,
    lead_source TEXT NOT NULL,
    assigned_sales_rep TEXT,
    FOREIGN KEY (assigned_sales_rep) REFERENCES sales_reps(rep_name)
);

-- 3. Lead Behavioral & Engagement Metrics
CREATE TABLE lead_metrics (
    lead_id TEXT PRIMARY KEY,
    website_visits INTEGER DEFAULT 0,
    pricing_page_visits INTEGER DEFAULT 0,
    content_downloads INTEGER DEFAULT 0,
    email_open_rate REAL DEFAULT 0.0,
    email_click_rate REAL DEFAULT 0.0,
    demo_requested INTEGER DEFAULT 0,
    webinar_attended INTEGER DEFAULT 0,
    decision_maker_involved INTEGER DEFAULT 0,
    FOREIGN KEY (lead_id) REFERENCES leads(lead_id) ON DELETE CASCADE
);

-- 4. Predictive Machine Learning Scores
CREATE TABLE lead_scores (
    lead_id TEXT PRIMARY KEY,
    conversion_probability REAL NOT NULL,
    lead_score INTEGER NOT NULL, -- Standardized 0-100
    priority_tier TEXT NOT NULL, -- 'Hot (80-100)', 'Warm (50-79)', 'Cold (0-49)'
    key_drivers TEXT,
    scored_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lead_id) REFERENCES leads(lead_id) ON DELETE CASCADE
);

-- 5. Sales Pipeline Management
CREATE TABLE sales_pipeline (
    deal_id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id TEXT NOT NULL UNIQUE,
    pipeline_stage TEXT NOT NULL, -- 'Prospect', 'Contacted', 'Qualified', 'Proposal Sent', 'Negotiation', 'Closed Won', 'Closed Lost'
    deal_value_usd DECIMAL(12,2) NOT NULL,
    win_probability REAL NOT NULL,
    converted INTEGER DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lead_id) REFERENCES leads(lead_id) ON DELETE CASCADE
);

-- 6. Revenue Forecasts Summary Table
CREATE TABLE revenue_forecasts (
    forecast_id INTEGER PRIMARY KEY AUTOINCREMENT,
    industry TEXT NOT NULL,
    priority_tier TEXT NOT NULL,
    total_leads INTEGER NOT NULL,
    pipeline_value_usd DECIMAL(15,2) NOT NULL,
    weighted_forecast_usd DECIMAL(15,2) NOT NULL,
    forecast_generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for high-performance querying
CREATE INDEX idx_leads_industry ON leads(industry);
CREATE INDEX idx_leads_source ON leads(lead_source);
CREATE INDEX idx_scores_tier ON lead_scores(priority_tier);
CREATE INDEX idx_pipeline_stage ON sales_pipeline(pipeline_stage);
