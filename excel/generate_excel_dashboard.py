import os
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def create_excel_executive_dashboard(db_path=None, output_path=None):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if db_path is None:
        db_path = os.path.join(base_dir, 'leadgeniq.db')
    if output_path is None:
        excel_dir = os.path.join(base_dir, 'excel')
        os.makedirs(excel_dir, exist_ok=True)
        output_path = os.path.join(excel_dir, 'LeadGenIQ_Executive_Dashboard.xlsx')

    print(f"[LeadGenIQ Excel] Exporting Executive Dashboard to {output_path}...")

    conn = sqlite3.connect(db_path)

    # Fetch data from SQL views
    df_pipeline = pd.read_sql_query("SELECT * FROM vw_pipeline_health", conn)
    df_top_leads = pd.read_sql_query("SELECT * FROM vw_lead_prioritization LIMIT 50", conn)
    df_reps = pd.read_sql_query("SELECT * FROM vw_sales_rep_performance", conn)
    df_market = pd.read_sql_query("SELECT * FROM vw_market_intelligence", conn)
    conn.close()

    wb = Workbook()
    
    # Styles Definition
    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid") # Dark Navy Blue
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    
    kpi_title_font = Font(name="Calibri", size=9, bold=True, color="595959")
    kpi_val_font = Font(name="Calibri", size=18, bold=True, color="1F4E79")
    kpi_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

    title_font = Font(name="Calibri", size=16, bold=True, color="1F4E79")
    subtitle_font = Font(name="Calibri", size=10, italic=True, color="595959")
    section_font = Font(name="Calibri", size=12, bold=True, color="1F4E79")

    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )

    # Sheet 1: Executive Summary
    ws1 = wb.active
    ws1.title = "Executive Summary"
    ws1.views.sheetView[0].showGridLines = True

    ws1.cell(row=2, column=2, value="LeadGenIQ - Enterprise Executive Sales Pipeline Dashboard").font = title_font
    ws1.cell(row=3, column=2, value="Predictive Lead Scoring, Pipeline Health & Revenue Forecasts").font = subtitle_font

    # KPI Block setup
    total_pipeline = df_pipeline['gross_pipeline_value_usd'].sum()
    weighted_forecast = df_pipeline['weighted_pipeline_value_usd'].sum()
    total_leads = df_top_leads.shape[0]

    kpis = [
        ("TOTAL PIPELINE VALUE", f"${total_pipeline:,.0f}", 2),
        ("WEIGHTED REVENUE FORECAST", f"${weighted_forecast:,.0f}", 5),
        ("TOP QUALIFIED LEADS", f"{total_leads}", 8),
        ("ACTIVE SALES REPS", f"{df_reps.shape[0]}", 11)
    ]

    for title, val, col_idx in kpis:
        ws1.merge_cells(start_row=5, start_column=col_idx, end_row=5, end_column=col_idx+2)
        ws1.merge_cells(start_row=6, start_column=col_idx, end_row=7, end_column=col_idx+2)
        
        c_title = ws1.cell(row=5, column=col_idx, value=title)
        c_title.font = kpi_title_font
        c_title.alignment = Alignment(horizontal="center", vertical="center")
        
        c_val = ws1.cell(row=6, column=col_idx, value=val)
        c_val.font = kpi_val_font
        c_val.alignment = Alignment(horizontal="center", vertical="center")

        for r in range(5, 8):
            for c in range(col_idx, col_idx+3):
                cell = ws1.cell(row=r, column=c)
                cell.fill = kpi_fill
                cell.border = thin_border

    # Table 1: Pipeline Health
    ws1.cell(row=9, column=2, value="1. Sales Pipeline Health & Stage Summary").font = section_font
    
    headers_p = ["Pipeline Stage", "Total Leads", "Gross Value ($)", "Avg Win Prob (%)", "Weighted Value ($)", "Share (%)"]
    for c_idx, h in enumerate(headers_p, start=2):
        cell = ws1.cell(row=10, column=c_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for r_idx, row in df_pipeline.iterrows():
        r = 11 + r_idx
        ws1.cell(row=r, column=2, value=row['pipeline_stage'])
        ws1.cell(row=r, column=3, value=row['total_leads'])
        ws1.cell(row=r, column=4, value=row['gross_pipeline_value_usd']).number_format = '$#,##0'
        ws1.cell(row=r, column=5, value=row['avg_win_probability']).number_format = '0.0%'
        ws1.cell(row=r, column=6, value=row['weighted_pipeline_value_usd']).number_format = '$#,##0'
        ws1.cell(row=r, column=7, value=row['stage_share_pct'] / 100).number_format = '0.0%'
        
        for c in range(2, 8):
            ws1.cell(row=r, column=c).border = thin_border

    # Table 2: Sales Rep Leaderboard
    start_r_reps = 13 + len(df_pipeline)
    ws1.cell(row=start_r_reps, column=2, value="2. Sales Representative Quota & Performance Leaderboard").font = section_font

    headers_r = ["Sales Rep", "Region", "Quarterly Quota ($)", "Assigned Leads", "Won Deals", "Win Rate (%)", "Closed Revenue ($)", "Quota Attainment (%)"]
    for c_idx, h in enumerate(headers_r, start=2):
        cell = ws1.cell(row=start_r_reps+1, column=c_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for r_idx, row in df_reps.iterrows():
        r = start_r_reps + 2 + r_idx
        ws1.cell(row=r, column=2, value=row['rep_name'])
        ws1.cell(row=r, column=3, value=row['region'])
        ws1.cell(row=r, column=4, value=row['quarterly_quota_usd']).number_format = '$#,##0'
        ws1.cell(row=r, column=5, value=row['total_assigned_leads'])
        ws1.cell(row=r, column=6, value=row['won_deals'])
        ws1.cell(row=r, column=7, value=row['win_rate_pct'] / 100).number_format = '0.0%'
        ws1.cell(row=r, column=8, value=row['closed_won_revenue_usd']).number_format = '$#,##0'
        ws1.cell(row=r, column=9, value=row['quota_attainment_pct'] / 100).number_format = '0.0%'

        for c in range(2, 10):
            ws1.cell(row=r, column=c).border = thin_border

    # Sheet 2: Top Prioritized Leads Matrix
    ws2 = wb.create_sheet(title="Predictive Lead Prioritization")
    ws2.views.sheetView[0].showGridLines = True
    ws2.cell(row=2, column=2, value="Predictive Machine Learning Lead Prioritization Matrix").font = title_font

    headers_l = ["Lead ID", "Company Name", "Industry", "Company Size", "Job Title", "Source", "Lead Score (0-100)", "Priority Tier", "Conversion Prob", "Stage", "Deal Value ($)", "Sales Rep"]
    for c_idx, h in enumerate(headers_l, start=2):
        cell = ws2.cell(row=4, column=c_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    hot_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid") # Soft Green

    for r_idx, row in df_top_leads.iterrows():
        r = 5 + r_idx
        ws2.cell(row=r, column=2, value=row['lead_id'])
        ws2.cell(row=r, column=3, value=row['company_name'])
        ws2.cell(row=r, column=4, value=row['industry'])
        ws2.cell(row=r, column=5, value=row['company_size'])
        ws2.cell(row=r, column=6, value=row['contact_job_title'])
        ws2.cell(row=r, column=7, value=row['lead_source'])
        
        c_score = ws2.cell(row=r, column=8, value=row['lead_score'])
        c_score.font = Font(bold=True)
        if row['lead_score'] >= 80:
            c_score.fill = hot_fill
            
        ws2.cell(row=r, column=9, value=row['priority_tier'])
        ws2.cell(row=r, column=10, value=row['conversion_probability_pct'] / 100).number_format = '0.0%'
        ws2.cell(row=r, column=11, value=row['pipeline_stage'])
        ws2.cell(row=r, column=12, value=row['deal_value_usd']).number_format = '$#,##0'
        ws2.cell(row=r, column=13, value=row['assigned_sales_rep'])

        for c in range(2, 14):
            ws2.cell(row=r, column=c).border = thin_border

    # Auto-adjust column widths across sheets
    for ws in [ws1, ws2]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                if cell.value:
                    val_str = str(cell.value)
                    if len(val_str) > max_len:
                        max_len = len(val_str)
            ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    wb.save(output_path)
    print(f"[LeadGenIQ Excel] Successfully generated Executive Dashboard: {output_path}")

    return output_path

if __name__ == '__main__':
    create_excel_executive_dashboard()
