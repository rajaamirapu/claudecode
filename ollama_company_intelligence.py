import argparse
import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib import error, request


DEFAULT_INPUT = "vendor_updated.csv"
DEFAULT_REPORT = "company_intelligence_report.md"
DEFAULT_DECISIONS = "vendor_llm_decisions.csv"
DEFAULT_OLLAMA_URL = "http://localhost:11434/api/generate"


@dataclass
class VendorRow:
    name: str
    department: str
    description: str
    spend: float
    suggestion: str


def parse_spend(raw: str) -> float:
    cleaned = (raw or "").strip().replace("$", "").replace(",", "")
    try:
        return float(cleaned) if cleaned else 0.0
    except ValueError:
        return 0.0


def load_vendors(csv_path: str) -> list[VendorRow]:
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows: list[VendorRow] = []
        for row in reader:
            rows.append(
                VendorRow(
                    name=row.get("Vendor Name ", "") or row.get("Vendor Name", ""),
                    department=row.get(" Department ", "") or row.get("Department", ""),
                    description=row.get("1-line Description on what the Vendor does", ""),
                    spend=parse_spend(row.get("Last 12 months Cost (USD)", "")),
                    suggestion=row.get(
                        "Suggestions (Consolidate / Terminate / Optimize costs)", ""
                    ),
                )
            )
    return rows


def compute_context(vendors: list[VendorRow]) -> dict[str, Any]:
    total_spend = sum(v.spend for v in vendors)
    dept_spend: dict[str, float] = defaultdict(float)
    suggestion_spend: dict[str, float] = defaultdict(float)

    for v in vendors:
        dept_spend[v.department or "Unassigned"] += v.spend
        suggestion_spend[v.suggestion or "Unassigned"] += v.spend

    top_vendors = sorted(vendors, key=lambda v: v.spend, reverse=True)[:25]
    return {
        "vendor_count": len(vendors),
        "total_spend": round(total_spend, 2),
        "department_spend": sorted(
            [{"department": k, "spend": round(v, 2)} for k, v in dept_spend.items()],
            key=lambda x: x["spend"],
            reverse=True,
        ),
        "suggestion_spend": sorted(
            [{"suggestion": k, "spend": round(v, 2)} for k, v in suggestion_spend.items()],
            key=lambda x: x["spend"],
            reverse=True,
        ),
        "top_vendors": [
            {
                "vendor": v.name,
                "department": v.department,
                "description": v.description,
                "spend": round(v.spend, 2),
                "current_suggestion": v.suggestion,
            }
            for v in top_vendors
        ],
    }


def ollama_generate(model: str, prompt: str, ollama_url: str) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2},
    }
    req = request.Request(
        ollama_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=120) as response:
            body = json.loads(response.read().decode("utf-8"))
            return body.get("response", "").strip()
    except error.URLError as exc:
        raise SystemExit(
            "Unable to reach Ollama. Ensure it is running locally, e.g. '\n"
            "  ollama serve\n"
            "and that the model is available with '\n"
            f"  ollama pull {model}'.\n"
            f"Original error: {exc}"
        ) from exc


def strip_json_fence(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if len(lines) >= 3:
            return "\n".join(lines[1:-1]).strip()
    return stripped


def build_intelligence_prompt(context: dict[str, Any]) -> str:
    return (
        "You are an enterprise strategy analyst. Using the vendor spend context below, "
        "produce an executive-ready company intelligence memo in Markdown with these sections:\n"
        "1) Executive summary\n"
        "2) Spend intelligence signals (patterns, concentrations, anomalies)\n"
        "3) Decision recommendations (prioritized actions with expected impact and risks)\n"
        "4) 30/60/90 day execution plan\n"
        "5) KPI dashboard to track success\n\n"
        "Use concise bullets and quantify impact where possible.\n\n"
        f"Context JSON:\n{json.dumps(context, indent=2)}"
    )


def build_decision_prompt(context: dict[str, Any]) -> str:
    return (
        "From the context JSON, output ONLY a JSON array with 10 decision items for the highest-impact vendors. "
        "Each item must include keys: vendor, decision, confidence, rationale, risk, owner, next_step. "
        "decision must be one of Consolidate/Terminate/Optimize/Invest. confidence is 0-100 integer.\n\n"
        f"Context JSON:\n{json.dumps(context, indent=2)}"
    )


def write_decisions_csv(path: str, decisions: list[dict[str, Any]]) -> None:
    fieldnames = [
        "vendor",
        "decision",
        "confidence",
        "rationale",
        "risk",
        "owner",
        "next_step",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for item in decisions:
            writer.writerow({key: item.get(key, "") for key in fieldnames})


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate company intelligence and decision support from vendor spend using Ollama"
    )
    parser.add_argument("--input", default=DEFAULT_INPUT, help="Input vendor CSV")
    parser.add_argument("--report", default=DEFAULT_REPORT, help="Output markdown report")
    parser.add_argument("--decisions", default=DEFAULT_DECISIONS, help="Output decisions CSV")
    parser.add_argument("--model", default="llama3.1", help="Ollama model name")
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL, help="Ollama /api/generate URL")
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip Ollama call and only write JSON context for prompt debugging",
    )
    args = parser.parse_args()

    vendors = load_vendors(args.input)
    context = compute_context(vendors)

    if args.offline:
        context_path = Path(args.report).with_suffix(".context.json")
        context_path.write_text(json.dumps(context, indent=2), encoding="utf-8")
        print(f"Wrote offline context to {context_path}")
        return

    intelligence_prompt = build_intelligence_prompt(context)
    report_md = ollama_generate(args.model, intelligence_prompt, args.ollama_url)
    Path(args.report).write_text(report_md + "\n", encoding="utf-8")

    decision_prompt = build_decision_prompt(context)
    decisions_raw = ollama_generate(args.model, decision_prompt, args.ollama_url)

    try:
        decisions = json.loads(strip_json_fence(decisions_raw))
        if not isinstance(decisions, list):
            raise ValueError("Expected a JSON array")
    except (json.JSONDecodeError, ValueError) as exc:
        raise SystemExit(
            "The model did not return valid decision JSON. "
            "Try a stronger instruction-tuned model or rerun with a lower temperature."
        ) from exc

    write_decisions_csv(args.decisions, decisions)
    print(f"Wrote report: {args.report}")
    print(f"Wrote decisions: {args.decisions}")


if __name__ == "__main__":
    main()
