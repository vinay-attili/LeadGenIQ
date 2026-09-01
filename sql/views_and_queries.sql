-- ============================================================
-- LeadGenIQ - Business Intelligence Views & Analytical Queries
-- ============================================================

-- 1. View: Executive Pipeline Health & Conversion Overview
CREATE VIEW IF NOT EXISTS vw_pipeline_health AS
SELECT 
    sp.pipeline_stage,
    COUNT(l.lead_id) AS total_leads,
    SUM(sp.deal_value_usd) AS gross_pipeline_value_usd,
    ROUND(AVG(sp.win_probability), 4) AS avg_win_probability,
    ROUND(SUM(sp.deal_value_usd * sp.win_probability), 2) AS weighted_pipeline_value_usd,
    ROUND(100.0 * COUNT(l.lead_id) / (SELECT COUNT(*) FROM leads), 2) AS stage_share_pct
FROM sales_pipeline sp
JOIN leads l ON sp.lead_id = l.lead_id
GROUP BY sp.pipeline_stage
ORDER BY gross_pipeline_value_usd DESC;

-- 2. View: Lead Prioritization & Scoring Matrix for Sales Reps
CREATE VIEW IF NOT EXISTS vw_lead_prioritization AS
SELECT 
    l.lead_id,
    l.company_name,
    l.industry,
    l.company_size,
    l.contact_job_title,
    l.lead_source,
    ls.lead_score,
    ls.priority_tier,
    ROUND(ls.conversion_probability * 100, 1) AS conversion_probability_pct,
    sp.pipeline_stage,
    sp.deal_value_usd,
    l.assigned_sales_rep,
    lm.pricing_page_visits,
    lm.demo_requested,
    lm.decision_maker_involved
FROM leads l
JOIN lead_scores ls ON l.lead_id = ls.lead_id
JOIN sales_pipeline sp ON l.lead_id = sp.lead_id
JOIN lead_metrics lm ON l.lead_id = lm.lead_id
ORDER BY ls.lead_score DESC;

-- 3. View: Sales Rep Performance & Quota Attainment
CREATE VIEW IF NOT EXISTS vw_sales_rep_performance AS
SELECT 
    r.rep_name,
    r.region,
    r.quarterly_quota_usd,
    COUNT(l.lead_id) AS total_assigned_leads,
    SUM(CASE WHEN sp.pipeline_stage = 'Closed Won' THEN 1 ELSE 0 END) AS won_deals,
    ROUND(100.0 * SUM(CASE WHEN sp.pipeline_stage = 'Closed Won' THEN 1 ELSE 0 END) / COUNT(l.lead_id), 2) AS win_rate_pct,
    SUM(CASE WHEN sp.pipeline_stage = 'Closed Won' THEN sp.deal_value_usd ELSE 0 END) AS closed_won_revenue_usd,
    ROUND(100.0 * SUM(CASE WHEN sp.pipeline_stage = 'Closed Won' THEN sp.deal_value_usd ELSE 0 END) / r.quarterly_quota_usd, 2) AS quota_attainment_pct,
    SUM(sp.deal_value_usd * sp.win_probability) AS weighted_pipeline_usd
FROM sales_reps r
LEFT JOIN leads l ON r.rep_name = l.assigned_sales_rep
LEFT JOIN sales_pipeline sp ON l.lead_id = sp.lead_id
GROUP BY r.rep_name, r.region, r.quarterly_quota_usd
ORDER BY closed_won_revenue_usd DESC;

-- 4. View: Industry & Lead Source Yield Analysis
CREATE VIEW IF NOT EXISTS vw_market_intelligence AS
SELECT 
    l.industry,
    l.lead_source,
    COUNT(l.lead_id) AS lead_count,
    ROUND(AVG(ls.lead_score), 1) AS avg_lead_score,
    SUM(CASE WHEN sp.converted = 1 THEN 1 ELSE 0 END) AS converted_leads,
    ROUND(100.0 * SUM(CASE WHEN sp.converted = 1 THEN 1 ELSE 0 END) / COUNT(l.lead_id), 2) AS conversion_rate_pct,
    SUM(sp.deal_value_usd) AS total_deal_value_usd
FROM leads l
JOIN lead_scores ls ON l.lead_id = ls.lead_id
JOIN sales_pipeline sp ON l.lead_id = sp.lead_id
GROUP BY l.industry, l.lead_source
ORDER BY total_deal_value_usd DESC;

-- 5. Analytical Query: Predictive Revenue Forecast by Priority Tier
SELECT 
    ls.priority_tier,
    COUNT(l.lead_id) AS lead_count,
    SUM(sp.deal_value_usd) AS total_pipeline_usd,
    ROUND(AVG(ls.conversion_probability), 4) AS avg_model_propensity,
    ROUND(SUM(sp.deal_value_usd * ls.conversion_probability), 2) AS ML_forecasted_revenue_usd
FROM lead_scores ls
JOIN leads l ON ls.lead_id = l.lead_id
JOIN sales_pipeline sp ON l.lead_id = sp.lead_id
GROUP BY ls.priority_tier
ORDER BY ML_forecasted_revenue_usd DESC;
