from pathlib import Path
import json


PROCESSED_DIR = Path("backend/app/data/processed")
REPORTS_DIR = PROCESSED_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def load_json_file(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_company_data(ticker: str) -> dict:
    return load_json_file(PROCESSED_DIR / f"{ticker.lower()}_final.json")


def load_model_data(ticker: str) -> dict:
    return load_json_file(PROCESSED_DIR / f"{ticker.lower()}_model.json")


def format_currency(value):
    if value is None:
        return "N/A"

    value = float(value)

    if value >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    return f"${value:,.2f}"


def format_percent(value):
    if value is None:
        return "N/A"
    return f"{value * 100:.1f}%"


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


def build_advisory_section(company_data: dict, model_data: dict) -> list:
    advice = []

    latest = get_latest_historical(model_data)
    latest_margin = latest.get("operating_margin")

    if latest_margin is not None and latest_margin > 0:
        advice.append("The company is now operating profitably, which supports a stronger equity story.")
        advice.append("Management could prioritise growth investment while preserving profitability discipline.")
    else:
        advice.append("The company should focus on improving margins before pursuing aggressive funding options.")

    advice.append("A public company like this could consider follow-on equity, convertible debt, or strategic acquisitions.")
    advice.append("The main investor debate is likely to be growth durability versus valuation risk.")
    advice.append("Any funding recommendation should be treated as educational analysis, not investment advice.")

    return advice


def build_investment_memo_html(ticker: str, company_data: dict, model_data: dict) -> str:
    latest = get_latest_historical(model_data)
    base_case = get_scenario(model_data, "Base")
    upside_case = get_scenario(model_data, "Upside")
    downside_case = get_scenario(model_data, "Downside")

    base_last = base_case.get("forecast", [{}])[-1]
    upside_last = upside_case.get("forecast", [{}])[-1]
    downside_last = downside_case.get("forecast", [{}])[-1]

    evidence_items = company_data.get("evidence_locker", [])[:5]
    advisory_items = build_advisory_section(company_data, model_data)

    evidence_html = "".join(
        f"<li><b>{item['label']}:</b> {item['detail']} "
        f"(<a href='{item['source_url']}' target='_blank'>{item['source_name']}</a>)</li>"
        for item in evidence_items
    )

    advisory_html = "".join(f"<li>{item}</li>" for item in advisory_items)

    return f"""
    <html>
    <head>
        <title>{ticker} Investment Memo</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
            h1, h2 {{ color: #1f2937; }}
            .box {{ border: 1px solid #ddd; padding: 16px; margin-bottom: 20px; border-radius: 8px; }}
            .small {{ color: #555; font-size: 14px; }}
        </style>
    </head>
    <body>
        <h1>{company_data.get("company_name")} - Investment Memo</h1>
        <p class="small">Educational demo output. Not investment advice.</p>

        <div class="box">
            <h2>1. Company Overview</h2>
            <p><b>Ticker:</b> {company_data.get("ticker")}</p>
            <p><b>CIK:</b> {company_data.get("cik")}</p>
            <p><b>Brand Summary:</b> {company_data.get("brand_summary")}</p>
            <p><b>Business Model:</b> {company_data.get("business_model")}</p>
        </div>

        <div class="box">
            <h2>2. Current Snapshot</h2>
            <p><b>Market Cap:</b> {format_currency(company_data.get("market_snapshot", {}).get("market_cap"))}</p>
            <p><b>Current Price:</b> {format_currency(company_data.get("market_snapshot", {}).get("current_price"))}</p>
            <p><b>Sector:</b> {company_data.get("market_snapshot", {}).get("sector")}</p>
            <p><b>Industry:</b> {company_data.get("market_snapshot", {}).get("industry")}</p>
        </div>

        <div class="box">
            <h2>3. Historical Financials</h2>
            <p><b>Latest Revenue:</b> {format_currency(latest.get("revenue"))}</p>
            <p><b>Latest Operating Income:</b> {format_currency(latest.get("operating_income"))}</p>
            <p><b>Latest Operating Margin:</b> {format_percent(latest.get("operating_margin"))}</p>
        </div>

        <div class="box">
            <h2>4. Scenario Summary</h2>
            <p><b>Base Case 2028 Revenue:</b> {format_currency(base_last.get("revenue"))}</p>
            <p><b>Upside Case 2028 Revenue:</b> {format_currency(upside_last.get("revenue"))}</p>
            <p><b>Downside Case 2028 Revenue:</b> {format_currency(downside_last.get("revenue"))}</p>
            <p><b>Base Case 2028 Implied Valuation:</b> {format_currency(base_last.get("implied_valuation"))}</p>
            <p><b>Upside Case 2028 Implied Valuation:</b> {format_currency(upside_last.get("implied_valuation"))}</p>
            <p><b>Downside Case 2028 Implied Valuation:</b> {format_currency(downside_last.get("implied_valuation"))}</p>
        </div>

        <div class="box">
            <h2>5. Risks</h2>
            <ul>
                {''.join(f"<li>{risk}</li>" for risk in company_data.get("risks", []))}
            </ul>
        </div>

        <div class="box">
            <h2>6. Opportunities</h2>
            <ul>
                {''.join(f"<li>{item}</li>" for item in company_data.get("opportunities", []))}
            </ul>
        </div>

        <div class="box">
            <h2>7. Advisory View</h2>
            <ul>{advisory_html}</ul>
        </div>

        <div class="box">
            <h2>8. Evidence Locker</h2>
            <ul>{evidence_html}</ul>
        </div>
    </body>
    </html>
    """


def build_shareholder_report_html(ticker: str, company_data: dict, model_data: dict) -> str:
    latest = get_latest_historical(model_data)
    base_case = get_scenario(model_data, "Base")
    base_forecast = base_case.get("forecast", [])

    base_forecast_html = "".join(
        f"<tr>"
        f"<td>{row['year']}</td>"
        f"<td>{format_currency(row['revenue'])}</td>"
        f"<td>{format_percent(row['operating_margin'])}</td>"
        f"<td>{format_currency(row['operating_income'])}</td>"
        f"<td>{format_currency(row['implied_valuation'])}</td>"
        f"</tr>"
        for row in base_forecast
    )

    return f"""
    <html>
    <head>
        <title>{ticker} Monthly Shareholder Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
            h1, h2 {{ color: #1f2937; }}
            .box {{ border: 1px solid #ddd; padding: 16px; margin-bottom: 20px; border-radius: 8px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background: #f3f4f6; }}
            .small {{ color: #555; font-size: 14px; }}
        </style>
    </head>
    <body>
        <h1>{company_data.get("company_name")} - Monthly Shareholder Report</h1>
        <p class="small">Educational demo output. Not investment advice.</p>

        <div class="box">
            <h2>1. Executive Summary</h2>
            <p>
                {company_data.get("company_name")} currently has a market capitalisation of
                {format_currency(company_data.get("market_snapshot", {}).get("market_cap"))}
                and latest reported revenue of {format_currency(latest.get("revenue"))}.
                The business is currently modelled under Base, Upside and Downside scenarios.
            </p>
        </div>

        <div class="box">
            <h2>2. Current Position</h2>
            <p><b>Current Price:</b> {format_currency(company_data.get("market_snapshot", {}).get("current_price"))}</p>
            <p><b>Sector:</b> {company_data.get("market_snapshot", {}).get("sector")}</p>
            <p><b>Industry:</b> {company_data.get("market_snapshot", {}).get("industry")}</p>
            <p><b>Latest Operating Margin:</b> {format_percent(latest.get("operating_margin"))}</p>
        </div>

        <div class="box">
            <h2>3. Base Case Forecast</h2>
            <table>
                <tr>
                    <th>Year</th>
                    <th>Revenue</th>
                    <th>Operating Margin</th>
                    <th>Operating Income</th>
                    <th>Implied Valuation</th>
                </tr>
                {base_forecast_html}
            </table>
        </div>

        <div class="box">
            <h2>4. Key Risks</h2>
            <ul>
                {''.join(f"<li>{risk}</li>" for risk in company_data.get("risks", []))}
            </ul>
        </div>

        <div class="box">
            <h2>5. Key Opportunities</h2>
            <ul>
                {''.join(f"<li>{item}</li>" for item in company_data.get("opportunities", []))}
            </ul>
        </div>

        <div class="box">
            <h2>6. Source Count</h2>
            <p>This report is linked to {len(company_data.get("sources", []))} collected sources.</p>
        </div>
    </body>
    </html>
    """


def export_reports(ticker: str) -> dict:
    company_data = load_company_data(ticker)
    model_data = load_model_data(ticker)

    memo_html = build_investment_memo_html(ticker, company_data, model_data)
    shareholder_html = build_shareholder_report_html(ticker, company_data, model_data)

    memo_path = REPORTS_DIR / f"{ticker.lower()}_investment_memo.html"
    shareholder_path = REPORTS_DIR / f"{ticker.lower()}_shareholder_report.html"

    with open(memo_path, "w", encoding="utf-8") as f:
        f.write(memo_html)

    with open(shareholder_path, "w", encoding="utf-8") as f:
        f.write(shareholder_html)

    return {
        "ticker": ticker,
        "status": "reports_ready",
        "reports": {
            "investment_memo": str(memo_path),
            "shareholder_report": str(shareholder_path)
        }
    }