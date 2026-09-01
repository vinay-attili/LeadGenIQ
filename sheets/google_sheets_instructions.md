# LeadGenIQ - Google Sheets Integration Guide

LeadGenIQ provides seamless live data syncing with Google Sheets using native functions (`IMPORTDATA`) or automated Google Apps Script macro functions.

## Method 1: Using `=IMPORTDATA()` Function (No Code Required)

1. Run the local live CSV feed server:
   ```bash
   python sheets/google_sheets_integration.py
   ```
2. Open your Google Sheet.
3. In cell `A1`, type the formula:
   ```excel
   =IMPORTDATA("http://localhost:8050/leads")
   ```
4. Google Sheets will automatically populate the matrix with the top prioritized leads, machine learning scores, and conversion probabilities.

---

## Method 2: Google Apps Script Extension

1. Open Google Sheets -> Click **Extensions** -> **Apps Script**.
2. Copy and paste the contents of [`sheets/AppsScript.js`](file:///c:/Users/attil/OneDrive/Documents/PROJECTS/LeadGenIQ/sheets/AppsScript.js).
3. Save the project as `LeadGenIQ_Sync`.
4. Refresh your Google Sheet. A new custom menu item **LeadGenIQ -> Refresh Lead Scores** will appear in the top menu bar!
