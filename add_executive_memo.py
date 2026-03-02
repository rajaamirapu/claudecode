from openpyxl import load_workbook


WORKBOOK_PATH = "vendors_with_recommendations.xlsx"
SHEET_NAME = "Recommendations"

MEMO_LINES = [
    "To: CEO and CFO",
    "From: FP&A / Strategy",
    "Subject: Vendor Portfolio – Savings Opportunities and Execution Plan",
    "",
    "Overview",
    "Our review of the current vendor portfolio identifies meaningful savings opportunities without impairing core operations. By focusing on three levers—(1) rationalizing the CRM and go-to-market (GTM) stack, (2) optimizing office space and facilities spend, and (3) tightening travel and accommodation policies—we estimate a combined annual savings potential in the low-to-mid six figures.",
    "",
    "Key Opportunities",
    "1) CRM & GTM Tool Consolidation (est. ~$500k/year)",
    "- We maintain multiple overlapping SaaS tools across CRM, marketing, and sales intelligence (e.g., Salesforce, HubSpot, LinkedIn, Cognism, Outreach, Uberflip, SEMrush, Lusha).",
    "- Consolidating onto a smaller core stack, eliminating low-usage tools, and right-sizing licenses can materially reduce run-rate SaaS spend while simplifying the go-to-market tooling landscape.",
    "",
    "2) Office Space & Facilities Optimization (est. ~$110k/year)",
    "- We currently use several office-space and facilities vendors (e.g., TOG UK Properties, Zagrebtower, Innovent Spaces, WeWork, GPT Space & Co, Weking, plus multiple catering and utilities providers).",
    "- Rationalizing locations, exiting underutilized space, and standardizing on a smaller set of providers can lower fixed facilities costs and variable catering/ancillary spend.",
    "",
    "3) Travel & Accommodation Policy Tightening (est. ~$90k/year)",
    "- Travel and lodging spend is fragmented across airlines, hotels, and restaurants despite the availability of a central platform (Navan).",
    "- Enforcing booking through a primary platform, tightening policy on cabin class, hotel category, and non-essential trips can deliver immediate savings while preserving business-critical travel.",
    "",
    "Implementation Approach and Timeline",
    "- Phase 1 (0–30 days):",
    "  * Confirm executive sponsorship and savings targets.",
    "  * Lock in consolidation principles for CRM/GTM, travel, and facilities (e.g., preferred platforms, minimum utilization thresholds).",
    "  * Freeze new tool additions in the affected categories except for approved exceptions.",
    "- Phase 2 (30–90 days):",
    "  * Complete detailed vendor-by-vendor review within the three focus areas, including usage, contract terms, and renewal dates.",
    "  * Negotiate with strategic vendors on license reductions and revised pricing based on consolidated volumes.",
    "  * Exit or non-renew identified overlapping and low-value tools; implement revised travel and office-space policies.",
    "- Phase 3 (90–180 days):",
    "  * Track realized savings against plan and adjust where adoption or operational impact is different than expected.",
    "  * Institutionalize new policies (playbooks, approvals, dashboards) and schedule periodic vendor portfolio reviews.",

    "",
    "Risks and Mitigations",
    "- Change management risk: Teams may resist removal of familiar tools or perks. Mitigation: involve functional leaders early, provide clear rationale and timelines, and ensure that critical capabilities are preserved in the consolidated stack.",
    "- Operational disruption risk: Aggressive consolidation could impact sales productivity or service delivery. Mitigation: sequence tool decommissioning after migration, run pilots where appropriate, and maintain temporary overlap for critical systems.",
    "- Contractual / timing risk: Some contracts may limit near-term savings due to renewal dates or termination clauses. Mitigation: prioritize vendors with imminent renewals, use upcoming renewals as negotiation leverage, and bake savings targets into the next fiscal planning cycle.",
    "",
    "Decision Ask",
    "We recommend approving this three-lever optimization program with a target of achieving low-to-mid six-figure annual savings over the next 6–12 months, with clear executive sponsorship and monthly progress reviews.",
]


def main() -> None:
    wb = load_workbook(WORKBOOK_PATH)
    if SHEET_NAME not in wb.sheetnames:
        raise SystemExit(f"Sheet '{SHEET_NAME}' not found in workbook.")

    ws = wb[SHEET_NAME]

    # Find first empty row after existing table
    last_row = ws.max_row
    start_row = last_row + 2  # leave one blank row as a spacer

    for offset, line in enumerate(MEMO_LINES):
        ws.cell(row=start_row + offset, column=1, value=line)

    wb.save(WORKBOOK_PATH)


if __name__ == "__main__":
    main()

