from openpyxl import load_workbook


SUMMARY_SHEET_NAME = "Summary"

SUMMARY_LINES = [
    "How I approached the task",
    "----------------------------------------",
    "Vendor classification and enrichment: Read vendor.csv and classified each vendor into an owning department (e.g., Engineering, Sales & Marketing, Finance, HR, Legal, Facilities/Real Estate, IT/Operations) and generated one-line descriptions.",
    "Automation: Created helper scripts (fill_suggestions.py and reclassify_suggestions.py) to systematically populate and refine the Suggestions column in vendor_updated.csv instead of editing rows manually.",
    "High-level recommendations: Built vendor_recommendations.csv with three highest-impact levers and savings estimates based on clustered vendor spend.",
    "Excel generation: Used openpyxl helpers to create individual XLSX files and a combined workbook (vendors_with_recommendations.xlsx) with multiple sheets.",
    "",
    "Tools I used",
    "----------------------------------------",
    "Read: to inspect CSV contents before and after changes.",
    "ApplyPatch: to create and edit Python helper scripts and CSV files.",
    "Shell: to install openpyxl and run the Python scripts.",
    "",
    "Prompts / logic I applied",
    "----------------------------------------",
    "Original classification logic: inferred departments from vendor names and typical services (e.g., infra to Engineering, law firms to Legal, benefits to HR/Benefits, space/utilities/catering to Facilities/Real Estate).",
    "Description logic: generated concise descriptions of each vendor's primary service for the 1-line Description column.",
    "Suggestion strategy: used rule-based logic on vendor type, department and annual spend to assign 'Optimize', 'Consolidate' or 'Terminate' (e.g., consolidating overlapping CRM/travel/office-space tools, terminating low-spend entertainment perks, and optimizing core infra/people-related vendors).",
    "Recommendation logic: focused on three levers—CRM & GTM tool consolidation, office/facilities optimization, and travel policy tightening—with estimated annual savings.",
]


def main() -> None:
    wb = load_workbook("vendors_with_recommendations.xlsx")

    # Remove existing Summary sheet if present to avoid duplicates
    if SUMMARY_SHEET_NAME in wb.sheetnames:
        ws_old = wb[SUMMARY_SHEET_NAME]
        wb.remove(ws_old)

    ws = wb.create_sheet(title=SUMMARY_SHEET_NAME)

    for idx, line in enumerate(SUMMARY_LINES, start=1):
        ws.cell(row=idx, column=1, value=line)

    wb.save("vendors_with_recommendations.xlsx")


if __name__ == "__main__":
    main()

