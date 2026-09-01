/**
 * LeadGenIQ - Google Apps Script Integration
 * Paste this script into Extensions > Apps Script in Google Sheets to fetch live lead intelligence.
 */

function FETCH_LEAD_SCORES() {
  var url = "http://localhost:8050/leads"; // Or deployed public URL / raw GitHub CSV link
  
  try {
    var response = UrlFetchApp.fetch(url);
    var csvData = Utilities.parseCsv(response.getContentText());
    
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
    sheet.clear();
    
    sheet.getRange(1, 1, csvData.length, csvData[0].length).setValues(csvData);
    
    // Format Header Row
    var headerRange = sheet.getRange(1, 1, 1, csvData[0].length);
    headerRange.setBackground("#1F4E79");
    headerRange.setFontColor("#FFFFFF");
    headerRange.setFontWeight("bold");
    
    SpreadsheetApp.getUi().alert("LeadGenIQ Data Successfully Refreshed!");
  } catch (e) {
    Logger.log("Error fetching LeadGenIQ data: " + e.toString());
  }
}

function onOpen() {
  var ui = SpreadsheetApp.getUi();
  ui.createMenu('LeadGenIQ')
    .addItem('Refresh Lead Scores', 'FETCH_LEAD_SCORES')
    .addToUi();
}
