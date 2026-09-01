# LeadGenIQ ⚡ | Enterprise Predictive Lead Scoring & Sales Pipeline Dashboard

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![SQLite Data Warehouse](https://img.shields.io/badge/SQL-Data_Warehouse-orange.svg)](https://www.sqlite.org/)
[![Scikit-Learn ML](https://img.shields.io/badge/ML-Scikit--Learn-green.svg)](https://scikit-learn.org/)
[![Streamlit Interactive Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-ff4b4b.svg)](https://streamlit.io/)
[![Microsoft Excel Dashboard](https://img.shields.io/badge/Excel-Executive_Workbook-1f4e79.svg)](https://www.microsoft.com/excel)
[![Power BI Integration](https://img.shields.io/badge/Power_BI-DAX_%26_M-yellow.svg)](https://powerbi.microsoft.com/)
[![Google Sheets Link](https://img.shields.io/badge/Google_Sheets-Live_Sync-34a853.svg)](https://workspace.google.com/products/sheets/)

**LeadGenIQ** is an enterprise-grade Lead Scoring and Sales Pipeline Intelligence platform designed to solve the real-world problem of **inefficient prospect prioritization**. By leveraging predictive machine learning models, structured SQL data pipelines, and multi-platform executive reporting (Web, Power BI, Excel, Google Sheets), LeadGenIQ empowers revenue teams to focus on high-propensity opportunities, accelerate sales velocity, and improve conversion rates.

---

## 🚀 Key Highlights & Business Value

- **Predictive Lead Scoring**: Machine learning classification algorithms (Logistic Regression, Random Forest, Gradient Boosting) that score leads on a standardized 0–100 scale and segment prospects into `Hot (80-100)`, `Warm (50-79)`, and `Cold (0-49)` priority tiers.
- **SQL Data Warehouse & Analytics Engine**: Automated Python ETL pipeline ingesting high-dimensional CRM data into an SQLite database with analytical SQL views (`vw_pipeline_health`, `vw_lead_prioritization`, `vw_sales_rep_performance`, `vw_market_intelligence`).
- **Interactive Multi-Platform Reporting**:
  - **Streamlit Web Application**: Live conversion funnels, real-time ML lead scoring calculator, and lead prioritization worktables.
  - **Microsoft Excel Executive Dashboard**: Programmatically generated `.xlsx` workbook featuring KPI highlight cards, pivot structures, and formatted financials.
  - **Power BI Package**: Pre-built Power Query M scripts and DAX measures for pipeline velocity, weighted forecast value, and quota attainment.
  - **Google Sheets Integration**: Live CSV feed endpoint compatible with `=IMPORTDATA()` and Google Apps Script functions.
- **Real-Time CRM Lead Simulator**: Live event streaming module simulating incoming leads with real-time ML inference.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Data Generation & Streaming
        A1[Realistic CRM Lead Generator] --> RAW[data/leadgen_raw.csv]
        A2[Real-Time CRM Simulator] --> DB
    end

    subgraph Machine Learning Engine
        RAW --> ML[models/predictive_scoring.py]
        ML -->|Score 0-100 & Tiering| SCORED[data/leadgen_scored.csv]
        ML --> MODEL[models/lead_scoring_model.pkl]
    end

    subgraph SQL Data Warehouse
        SCORED --> ETL[pipeline/etl_pipeline.py]
        ETL --> SCHEMA[sql/schema.sql]
        SCHEMA --> DB[(leadgeniq.db)]
        VIEWS[sql/views_and_queries.sql] --> DB
    end

    subgraph Executive Analytics & Reporting
        DB --> APP[dashboard/app.py - Streamlit Web App]
        DB --> XL[excel/generate_excel_dashboard.py - Excel .xlsx]
        DB --> PBI[powerbi/ - Power BI DAX & M Queries]
        DB --> GSF[sheets/ - Google Sheets Live CSV Feed & Apps Script]
    end
```

---

## 📁 Repository Directory Structure

```text
LeadGenIQ/
├── data/
│   ├── generate_dataset.py       # Realistic B2B/B2C CRM data generator (5,000+ records)
│   ├── leadgen_raw.csv           # Base synthetic CRM raw dataset
│   └── leadgen_scored.csv        # Processed dataset with ML scores & probability
├── sql/
│   ├── schema.sql                # SQL relational tables, constraints, and indexes
│   └── views_and_queries.sql     # High-performance analytical views and SQL queries
├── models/
│   ├── predictive_scoring.py     # Scikit-Learn predictive lead scoring ML pipeline
│   ├── revenue_forecasting.py    # Revenue forecast model weighted by stage & propensity
│   └── lead_scoring_model.pkl    # Serialized ML model pipeline artifact
├── pipeline/
│   ├── etl_pipeline.py           # Automated ETL script populating SQLite database
│   └── realtime_simulator.py     # Real-time event streaming lead simulator
├── dashboard/
│   └── app.py                    # Interactive Streamlit Web Dashboard with Plotly visuals
├── excel/
│   ├── generate_excel_dashboard.py # OpenPyXL script creating formatted .xlsx workbook
│   └── LeadGenIQ_Executive_Dashboard.xlsx # Generated executive Excel dashboard
├── powerbi/
│   ├── powerbi_queries.m         # Power Query M scripts for SQLite connection
│   └── powerbi_integration_guide.md # Setup guide with DAX measures
├── sheets/
│   ├── google_sheets_integration.py # Live HTTP CSV feed server for IMPORTDATA
│   ├── AppsScript.js             # Google Apps Script custom menu macro
│   └── google_sheets_instructions.md # Step-by-step Google Sheets guide
├── main.py                       # Master CLI & one-click pipeline runner
├── requirements.txt              # Python package dependencies
├── .gitignore                    # Python & local OS git exclusion rules
└── README.md                     # Project documentation
```

---

## 💻 Installation & Quick Start

### 1. Prerequisites & Installation

Clone the repository and install required packages:
```bash
git clone https://github.com/vinay-attili/LeadGenIQ.git
cd LeadGenIQ
pip install -r requirements.txt
```

### 2. Run End-to-End Pipeline in One Command

Execute data generation, model training, database ETL, and Excel report generation:
```bash
python main.py --all
```

### 3. Launch Interactive Web Dashboard

Start the Streamlit dashboard in your web browser:
```bash
streamlit run dashboard/app.py
```

### 4. Run Real-Time Lead Event Streaming

Simulate live CRM incoming leads with real-time ML scoring:
```bash
python pipeline/realtime_simulator.py
```

### 5. Start Google Sheets Live CSV Feed

Launch local CSV server for `=IMPORTDATA("http://localhost:8050/leads")`:
```bash
python sheets/google_sheets_integration.py
```

---

## 📈 ML Predictive Model Performance

The predictive lead scoring pipeline evaluates multiple algorithms to optimize conversion accuracy:

| Model Algorithm | ROC-AUC | Accuracy | Precision | Recall |
| :--- | :---: | :---: | :---: | :---: |
| **Logistic Regression (Selected)** | **0.7452** | **67.3%** | **70.0%** | **66.7%** |
| Gradient Boosting Classifier | 0.7292 | 67.3% | 69.1% | 69.0% |
| Random Forest Classifier | 0.7192 | 65.3% | 67.6% | 66.2% |

### Key Predictive Features:
- **Pricing Page Visits** (High Intent Signal)
- **Demo Request Status**
- **Engagement Velocity Score** (`Visits + Pricing Visits * 3 + Content Downloads * 2`)
- **Decision Maker Involvement** (Seniority Alignment)
- **Email Click & Open Rate Index**

---

## 📊 Multi-Platform Dashboard Visuals

### 1. Streamlit Web Dashboard
Includes live conversion funnel charts, sales quota leaderboards, and an interactive **ML Lead Calculator** for sales reps to evaluate prospect intent in real time.

### 2. Microsoft Excel Executive Dashboard (`.xlsx`)
Multi-tab formatted workbook with KPI highlight cards (`Total Pipeline`, `Weighted Forecast`, `Qualified Leads`), pipeline stage distribution, and prioritized lead worktables.

### 3. Power BI Integration
Includes DAX measures for `Lead Conversion Rate %`, `Weighted Pipeline Value`, and `Quota Attainment %`.

---

## 🌐 GitHub Repository

Target Repository: [https://github.com/vinay-attili/LeadGenIQ](https://github.com/vinay-attili/LeadGenIQ)
