import csv


IN_PATH = "vendor_updated.csv"
OUT_PATH = "vendor_updated.csv"


def parse_cost(raw: str) -> float:
    raw = (raw or "").strip().replace("$", "").replace(",", "")
    try:
        return float(raw) if raw else 0.0
    except ValueError:
        return 0.0


def choose_suggestion(name: str, dept: str, desc: str, cost: float) -> str:
    n = (name or "").lower()
    d = (dept or "").lower()
    t = (desc or "").lower()

    # 1) Clear consolidation clusters (overlapping tools / suppliers)
    crm_keywords = ["salesforce", "hubspot", "cognism", "linkedin", "semrush", "outreach", "uberflip"]
    travel_platforms = ["navan", "tripactions"]
    office_space_keywords = ["wework", "cowork", "office", "spaces", "workspace", "properties", "tower", "center", "centre"]

    if any(k in n for k in crm_keywords) and cost > 50000:
        return "Consolidate"

    if any(k in n for k in travel_platforms) and cost > 20000:
        return "Consolidate"

    if "facilities" in d or "real estate" in d:
        if any(k in n for k in office_space_keywords) and cost > 50000:
            return "Consolidate"

    # 2) Likely non-core / discretionary – candidates to terminate when small
    entertainment_keywords = [
        "restaurant",
        "cafe",
        "bakery",
        "wine",
        "cinestar",
        "comedy",
        "axe",
        "sports club",
        "escape",
    ]
    if any(k in n or k in t for k in entertainment_keywords) and cost < 1000:
        return "Terminate"

    if ("hr/engagement" in d or "engagement" in t) and cost < 500:
        return "Terminate"

    # 3) Core infra / people costs – default to optimize
    core_depts = ["engineering", "it/operations", "finance", "hr/benefits", "legal"]
    if any(cd in d for cd in core_depts):
        return "Optimize"

    # 4) Everything else: optimize by default
    return "Optimize"


def main() -> None:
    with open(IN_PATH, newline="", encoding="utf-8-sig") as f_in:
        reader = csv.DictReader(f_in)
        fieldnames = reader.fieldnames
        if not fieldnames:
            raise SystemExit("No headers found in CSV.")

        rows = list(reader)

    for row in rows:
        name = row.get("Vendor Name ", "") or row.get("Vendor Name", "")
        dept = row.get(" Department ", "") or row.get("Department", "")
        desc = row.get("1-line Description on what the Vendor does", "")
        cost_raw = row.get("Last 12 months Cost (USD)", "")
        cost = parse_cost(cost_raw)
        suggestion = choose_suggestion(name, dept, desc, cost)
        row["Suggestions (Consolidate / Terminate / Optimize costs)"] = suggestion

    with open(OUT_PATH, "w", newline="", encoding="utf-8") as f_out:
        writer = csv.DictWriter(f_out, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()

