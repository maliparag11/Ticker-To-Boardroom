from pathlib import Path
import json

from backend.app.services.fetch_duolingo import fetch_duolingo_data
from backend.app.services.build_company_db import build_company_database


RAW_DIR = Path("backend/app/data/raw")
PROCESSED_DIR = Path("backend/app/data/processed")

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def ingest_company_data(ticker: str) -> dict:
    print(f"[1/4] Ingesting real public data for {ticker}...")

    if ticker.upper() == "DUOL":
        raw_data = fetch_duolingo_data()
    else:
        raise ValueError("For now, this demo only supports DUOL.")

    with open(RAW_DIR / f"{ticker.lower()}_raw.json", "w", encoding="utf-8") as f:
        json.dump(raw_data, f, indent=2, ensure_ascii=False)

    return raw_data


def transform_data(raw_data: dict) -> dict:
    print(f"[2/4] Building company database for {raw_data['company']['ticker']}...")

    processed_data = build_company_database(raw_data)

    with open(PROCESSED_DIR / f"{raw_data['company']['ticker'].lower()}_processed.json", "w", encoding="utf-8") as f:
        json.dump(processed_data, f, indent=2, ensure_ascii=False)

    return processed_data


def validate_data(processed_data: dict) -> dict:
    print(f"[3/4] Validating data for {processed_data['ticker']}...")

    validation = {
        "has_company_name": bool(processed_data["company_name"]),
        "has_brand_summary": bool(processed_data["brand_summary"]),
        "has_sources": len(processed_data["sources"]) > 0,
        "has_evidence": len(processed_data["evidence_locker"]) > 0,
        "is_valid": True
    }

    if not validation["has_company_name"]:
        validation["is_valid"] = False

    if not validation["has_sources"]:
        validation["is_valid"] = False

    processed_data["validation"] = validation
    return processed_data


def export_outputs(validated_data: dict) -> None:
    print(f"[4/4] Exporting outputs for {validated_data['ticker']}...")

    output_file = PROCESSED_DIR / f"{validated_data['ticker'].lower()}_final.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(validated_data, f, indent=2, ensure_ascii=False)

    print(f"Saved final file to: {output_file}")


def run_pipeline(ticker: str):
    raw_data = ingest_company_data(ticker)
    processed_data = transform_data(raw_data)
    validated_data = validate_data(processed_data)
    export_outputs(validated_data)
    print("Pipeline finished successfully.")

