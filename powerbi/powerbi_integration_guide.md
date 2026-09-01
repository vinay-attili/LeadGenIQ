# LeadGenIQ - Power BI Integration & DAX Modeling Guide

This guide details how to import the LeadGenIQ SQLite Data Warehouse into Microsoft Power BI and implement DAX measures for executive sales pipeline intelligence.

## 1. Connecting Power BI to SQLite Data Warehouse

1. Open **Power BI Desktop**.
2. Click **Get Data** -> **More...** -> **ODBC** or **SQLite / Python / CSV**.
3. Point the data source to:
   - SQLite DB: `leadgeniq.db`
   - Scored CSV: `data/leadgen_scored.csv`
4. Load the pre-built analytical views:
   - `vw_pipeline_health`
   - `vw_lead_prioritization`
   - `vw_sales_rep_performance`
   - `vw_market_intelligence`

---

## 2. Recommended DAX Measures

### `[Lead Conversion Rate %]`
```dax
Lead Conversion Rate % = 
DIVIDE(
    CALCULATE(COUNT(leads[lead_id]), sales_pipeline[pipeline_stage] = "Closed Won"),
    COUNT(leads[lead_id]),
    0
)
```

### `[Weighted Pipeline Value]`
```dax
Weighted Pipeline Value = 
SUMX(
    sales_pipeline,
    sales_pipeline[deal_value_usd] * sales_pipeline[win_probability]
)
```

### `[Quota Attainment %]`
```dax
Quota Attainment % = 
DIVIDE(
    SUM(vw_sales_rep_performance[closed_won_revenue_usd]),
    SUM(vw_sales_rep_performance[quarterly_quota_usd]),
    0
)
```

### `[Hot Leads Propensity Share]`
```dax
Hot Leads Propensity Share = 
DIVIDE(
    CALCULATE(COUNT(lead_scores[lead_id]), lead_scores[priority_tier] = "Hot (80-100)"),
    COUNT(lead_scores[lead_id]),
    0
)
```
