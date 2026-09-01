// ============================================================
// LeadGenIQ - Power BI Power Query M Scripts
// ============================================================

// 1. Pipeline Health Query
let
    Source = SQLite.Database("C:\Users\attil\OneDrive\Documents\PROJECTS\LeadGenIQ\leadgeniq.db"),
    vw_pipeline_health_Table = Source{[Schema="main",Item="vw_pipeline_health"]}[Data]
in
    vw_pipeline_health_Table

// 2. Lead Prioritization Matrix Query
let
    Source = SQLite.Database("C:\Users\attil\OneDrive\Documents\PROJECTS\LeadGenIQ\leadgeniq.db"),
    vw_lead_prioritization_Table = Source{[Schema="main",Item="vw_lead_prioritization"]}[Data]
in
    vw_lead_prioritization_Table

// 3. Sales Rep Performance Query
let
    Source = SQLite.Database("C:\Users\attil\OneDrive\Documents\PROJECTS\LeadGenIQ\leadgeniq.db"),
    vw_sales_rep_performance_Table = Source{[Schema="main",Item="vw_sales_rep_performance"]}[Data]
in
    vw_sales_rep_performance_Table
