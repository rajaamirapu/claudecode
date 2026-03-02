import csv

IN_PATH = "vendor.csv"
OUT_PATH = "vendor_updated.csv"


def main() -> None:
    with open(IN_PATH, newline="", encoding="utf-8-sig") as f_in, open(
        OUT_PATH, "w", newline="", encoding="utf-8"
    ) as f_out:
        reader = csv.DictReader(f_in)
        fieldnames = reader.fieldnames
        if not fieldnames:
            raise SystemExit("No headers found in CSV.")

        writer = csv.DictWriter(f_out, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:
            row["Suggestions (Consolidate / Terminate / Optimize costs)"] = "Optimize"
            writer.writerow(row)


if __name__ == "__main__":
    main()

