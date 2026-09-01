import os
import sqlite3
import pandas as pd
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

class LeadGenIQDataHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'leadgeniq.db')
        
        self.send_response(200)
        self.send_header('Content-type', 'text/csv')
        self.send_header('Content-Disposition', 'attachment; filename="leadgeniq_live_feed.csv"')
        self.end_headers()

        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            if self.path == '/reps':
                df = pd.read_sql_query("SELECT * FROM vw_sales_rep_performance", conn)
            elif self.path == '/pipeline':
                df = pd.read_sql_query("SELECT * FROM vw_pipeline_health", conn)
            else:
                df = pd.read_sql_query("SELECT * FROM vw_lead_prioritization LIMIT 100", conn)
            conn.close()
            csv_data = df.to_csv(index=False)
            self.wfile.write(csv_data.encode('utf-8'))
        else:
            self.wfile.write(b"Error: Database leadgeniq.db not found.")

def start_csv_live_server(port=8050):
    server_address = ('', port)
    httpd = HTTPServer(server_address, LeadGenIQDataHandler)
    print(f"[LeadGenIQ Sheets Feed] Live CSV feed running at http://localhost:{port}/")
    print(f"  - Lead Prioritization Feed: http://localhost:{port}/leads")
    print(f"  - Pipeline Health Feed: http://localhost:{port}/pipeline")
    print(f"  - Sales Rep Feed: http://localhost:{port}/reps")
    httpd.serve_forever()

if __name__ == '__main__':
    start_csv_live_server()
