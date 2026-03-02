import csv
from openpyxl import Workbook


def add_csv_to_sheet(wb: Workbook, csv_path: str, sheet_name: str) -> None:
    ws = wb.create_sheet(title=sheet_name)
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        for row in reader:
            ws.append(row)


def main() -> None:
    wb = Workbook()
    # Remove the default empty sheet
    default_sheet = wb.active
    wb.remove(default_sheet)

    add_csv_to_sheet(wb, "vendor_updated.csv", "Vendors")
    add_csv_to_sheet(wb, "vendor_recommendations.csv", "Recommendations")

    wb.save("vendors_with_recommendations.xlsx")


if __name__ == "__main__":
    main()

