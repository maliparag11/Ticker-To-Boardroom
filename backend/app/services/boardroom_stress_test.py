from pathlib import Path
import json


PROCESSED_DIR = Path("backend/app/data/processed")
STRESS_DIR = PROCESSED_DIR / "stress_test"
STRESS_DIR.mkdir(parents=True, exist_ok=True)


def load_json_file(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_company_data(ticker: str) -> dict:
    return load_json_file(PROCESSED_DIR / f"{ticker.lower()}_final.json")


def load_model_data(ticker: str) -> dict:
    return load_json_file(PROCESSED_DIR / f"{ticker.lower()}_model.json")


def load_reasoning_data(ticker: str) -> dict:
    return load_json_file(PROCESSED_DIR / "reasoning" / f"{ticker.lower()}_reasoning.json")


def get_latest_historical(model_data: dict) -> dict:
    historicals = model_data.get("historicals", [])
    if not historicals:
        return {}
    return historicals[-1]


def get_scenario(model_data: dict, scenario_name: str) -> dict:
    for scenario in model_data.get("scenarios", []):
        if scenario.get("scenario") == scenario_name:
            return scenario
    return {}


def get_last_forecast_row(model_data: dict, scenario_name: str) -> dict:
    scenario = get_scenario(model_data, scenario_name)
    forecast = scenario.get("forecast", [])
    if not forecast:
        return {}
    return forecast[-1]


def is_fallback_brand_summary(summary: str) -> bool:
    if not summary:
        return True

    summary_lower = summary.lower()

    if "no brand summary found" in summary_lower:
        return True

    if "digital education platform focused on mobile-first learning" in summary_lower:
        return True

    if len(summary.strip()) < 50:
        return True

    return False


def build_scorecard(company_data: dict, model_data: dict, reasoning_data: dict) -> dict:
    evidence_count = len(company_data.get("evidence_locker", []))
    source_count = len(company_data.get("sources", []))
    error_count = len(company_data.get("errors", []))
    key_metrics_count = len(company_data.get("key_metrics", {}))
    historical_count = len(model_data.get("historicals", []))
    scenario_count = len(model_data.get("scenarios", []))
    log_count = len(reasoning_data.get("logs", []))

    brand_summary = company_data.get("brand_summary", "")
    latest = get_latest_historical(model_data)
    base_last = get_last_forecast_row(model_data, "Base")

    latest_margin = latest.get("operating_margin")
    latest_revenue = latest.get("revenue")
    base_revenue = base_last.get("revenue")

    evidence_score = 0
    if evidence_count >= 4:
        evidence_score += 18
    elif evidence_count >= 2:
        evidence_score += 12
    else:
        evidence_score += 5

    if not is_fallback_brand_summary(brand_summary):
        evidence_score += 7

    if key_metrics_count >= 2:
        evidence_score += 5

    evidence_score = min(evidence_score, 30)

    model_score = 0
    if historical_count >= 4:
        model_score += 8
    elif historical_count >= 2:
        model_score += 4

    if scenario_count == 3:
        model_score += 8

    if base_last:
        model_score += 5

    if model_data.get("assumptions"):
        model_score += 4

    model_score = min(model_score, 25)

    business_score = 0
    if latest_margin is not None:
        if latest_margin > 0:
            business_score += 8
        elif latest_margin > -0.05:
            business_score += 4

    if latest_revenue and base_revenue and base_revenue > latest_revenue:
        business_score += 8

    if company_data.get("market_snapshot", {}).get("market_cap"):
        business_score += 4

    if company_data.get("market_snapshot", {}).get("sector"):
        business_score += 3

    if company_data.get("market_snapshot", {}).get("industry"):
        business_score += 2

    business_score = min(business_score, 25)

    transparency_score = 0
    if source_count >= 4:
        transparency_score += 8
    elif source_count >= 2:
        transparency_score += 5

    if log_count >= 4:
        transparency_score += 5

    if error_count == 0:
        transparency_score += 7
    elif error_count <= 2:
        transparency_score += 4
    else:
        transparency_score += 1

    transparency_score = min(transparency_score, 20)

    total_score = evidence_score + model_score + business_score + transparency_score

    if total_score >= 75:
        verdict = "Green"
    elif total_score >= 55:
        verdict = "Yellow"
    else:
        verdict = "Red"

    return {
        "total_score": total_score,
        "verdict": verdict,
        "category_scores": {
            "evidence_score": evidence_score,
            "model_score": model_score,
            "business_score": business_score,
            "transparency_score": transparency_score
        }
    }


def build_red_flags(company_data: dict, model_data: dict) -> list:
    red_flags = []

    brand_summary = company_data.get("brand_summary", "")
    evidence_count = len(company_data.get("evidence_locker", []))
    error_count = len(company_data.get("errors", []))
    key_metrics_count = len(company_data.get("key_metrics", {}))
    latest = get_latest_historical(model_data)
    base_last = get_last_forecast_row(model_data, "Base")
    assumptions = model_data.get("assumptions", {})

    if is_fallback_brand_summary(brand_summary):
        red_flags.append({
            "issue": "Brand and positioning evidence is weak",
            "severity": "High",
            "why_it_matters": "Investors need a clear company story, not only market data.",
            "fix": "Extract stronger positioning text from official investor pages and results materials."
        })

    if evidence_count < 3:
        red_flags.append({
            "issue": "Evidence locker is too thin",
            "severity": "High",
            "why_it_matters": "Important claims should be backed by visible sources.",
            "fix": "Store more claim-to-source snippets from filings and investor materials."
        })

    if key_metrics_count == 0:
        red_flags.append({
            "issue": "Few structured KPIs were extracted",
            "severity": "Medium",
            "why_it_matters": "A finance case is stronger when important operating metrics are directly captured.",
            "fix": "Extract DAUs, bookings, revenue growth, and other company KPIs into structured fields."
        })

    if error_count > 0:
        red_flags.append({
            "issue": "Data ingestion had fetch errors",
            "severity": "Medium",
            "why_it_matters": "Failed fetches reduce trust in the final outputs.",
            "fix": "Add retries, fallback URLs, or local cached source snapshots."
        })

    implied_multiple = assumptions.get("implied_revenue_multiple")
    if implied_multiple and implied_multiple > 6:
        red_flags.append({
            "issue": "Valuation relies on a relatively high revenue multiple",
            "severity": "Medium",
            "why_it_matters": "A high multiple can break quickly if growth slows.",
            "fix": "Show sensitivity analysis for valuation multiple compression."
        })

    latest_margin = latest.get("operating_margin")
    if latest_margin is not None and latest_margin < 0.10:
        red_flags.append({
            "issue": "Operating margin is still not deeply mature",
            "severity": "Low",
            "why_it_matters": "The long-term case depends on balancing growth and profitability.",
            "fix": "Explain the margin expansion path more clearly in the model."
        })

    if not base_last:
        red_flags.append({
            "issue": "Base case forecast output is incomplete",
            "severity": "High",
            "why_it_matters": "The investment case needs a visible core scenario.",
            "fix": "Rebuild the three-case model and verify the forecast output."
        })

    return red_flags


def build_committee_questions(company_data: dict, model_data: dict, reasoning_data: dict) -> list:
    questions = []

    brand_summary = company_data.get("brand_summary", "")
    evidence_count = len(company_data.get("evidence_locker", []))
    key_metrics_count = len(company_data.get("key_metrics", {}))
    latest = get_latest_historical(model_data)
    base_last = get_last_forecast_row(model_data, "Base")
    downside_last = get_last_forecast_row(model_data, "Downside")
    assumptions = model_data.get("assumptions", {})

    if is_fallback_brand_summary(brand_summary):
        questions.append("What is the clearest source-backed explanation of the company’s positioning and competitive advantage?")

    if evidence_count < 3:
        questions.append("Which important claims in the memo are not yet supported by visible evidence snippets?")

    if key_metrics_count == 0:
        questions.append("Which operating KPIs matter most for this company, and why were they not extracted into the structured database?")

    latest_margin = latest.get("operating_margin")
    if latest_margin is not None and latest_margin > 0:
        questions.append("How sustainable is profitability if the company continues investing for growth?")
    else:
        questions.append("What is the credible path to sustainable profitability?")

    latest_revenue = latest.get("revenue")
    base_revenue = base_last.get("revenue")
    if latest_revenue and base_revenue:
        questions.append("Which exact assumptions drive the base case revenue increase from the latest historical year to 2028?")

    if downside_last:
        questions.append("What specific events would cause the downside case to happen, and how early would management see warning signs?")

    implied_multiple = assumptions.get("implied_revenue_multiple")
    if implied_multiple:
        questions.append("Why is the chosen revenue multiple reasonable, and what happens if the market rerates the company downward?")

    questions.append("What evidence most strongly supports the growth durability story?")
    questions.append("Which single issue is most likely to make an investor reject this opportunity?")
    questions.append("If management could improve only one area before meeting investors, what should it be?")

    return questions[:10]


def build_next_actions(red_flags: list) -> list:
    actions = []
    for flag in red_flags:
        fix = flag.get("fix")
        if fix and fix not in actions:
            actions.append(fix)
    return actions[:5]


def build_summary(company_data: dict, model_data: dict, scorecard: dict) -> str:
    latest = get_latest_historical(model_data)
    base_last = get_last_forecast_row(model_data, "Base")

    latest_revenue = latest.get("revenue")
    latest_margin = latest.get("operating_margin")
    base_2028_revenue = base_last.get("revenue")

    verdict = scorecard.get("verdict")
    score = scorecard.get("total_score")

    return (
        f"This boardroom stress test gives {company_data.get('company_name')} a "
        f"{verdict} funding-readiness verdict with a score of {score}/100. "
        f"The latest historical revenue is {latest_revenue}, latest operating margin is {latest_margin}, "
        f"and the base case 2028 revenue is {base_2028_revenue}. "
        f"This output is educational and not investment advice."
    )


def run_boardroom_stress_test(ticker: str) -> dict:
    company_data = load_company_data(ticker)
    model_data = load_model_data(ticker)
    reasoning_data = load_reasoning_data(ticker)

    scorecard = build_scorecard(company_data, model_data, reasoning_data)
    red_flags = build_red_flags(company_data, model_data)
    committee_questions = build_committee_questions(company_data, model_data, reasoning_data)
    next_actions = build_next_actions(red_flags)
    summary = build_summary(company_data, model_data, scorecard)

    output = {
        "ticker": ticker,
        "company_name": company_data.get("company_name"),
        "status": "boardroom_stress_test_ready",
        "scorecard": scorecard,
        "summary": summary,
        "committee_questions": committee_questions,
        "red_flags": red_flags,
        "next_actions": next_actions,
        "disclaimer": "Educational demo only. Not investment advice."
    }

    output_file = STRESS_DIR / f"{ticker.lower()}_stress_test.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    return output