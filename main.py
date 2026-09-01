import sys
import os
import argparse

def main():
    parser = argparse.ArgumentParser(description="LeadGenIQ Master Command Execution")
    parser.add_argument("--generate-data", action="store_true", help="Generate synthetic lead dataset")
    parser.add_argument("--train-model", action="store_true", help="Train predictive ML lead scoring model")
    parser.add_argument("--run-etl", action="store_true", help="Execute SQL ETL database pipeline")
    parser.add_argument("--build-excel", action="store_true", help="Generate Excel Executive Dashboard")
    parser.add_argument("--all", action="store_true", help="Execute full end-to-end workflow")

    args = parser.parse_args()

    # If no flags passed, run full workflow
    run_all = args.all or not (args.generate_data or args.train_model or args.run_etl or args.build_excel)

    print("==========================================================================")
    print(" LeadGenIQ - Enterprise Predictive Lead Scoring & Pipeline Platform")
    print("==========================================================================")

    if args.generate_data or run_all:
        from data.generate_dataset import generate_leadgen_dataset
        generate_leadgen_dataset(num_records=5000)

    if args.train_model or run_all:
        from models.predictive_scoring import build_predictive_lead_scoring_model
        build_predictive_lead_scoring_model()

    if args.run_etl or run_all:
        from pipeline.etl_pipeline import run_etl_pipeline
        run_etl_pipeline()

    if args.build_excel or run_all:
        from excel.generate_excel_dashboard import create_excel_executive_dashboard
        create_excel_executive_dashboard()

    print("\n[LeadGenIQ] All pipeline stages completed successfully!")
    print("  - SQLite Database: leadgeniq.db")
    print("  - Excel Dashboard: excel/LeadGenIQ_Executive_Dashboard.xlsx")
    print("  - Launch Web Dashboard: streamlit run dashboard/app.py")
    print("==========================================================================\n")

if __name__ == '__main__':
    main()
