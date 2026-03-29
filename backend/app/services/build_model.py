from pathlib import Path
import json
import yfinance as yf


PROCESSED_DIR = Path("backend/app/data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def safe_float(value):
    try:
        if value is None:
            return None
        return float(value)
    except Exception:
        return None


def load_company_database(ticker: str) -> dict:
    file_path = PROCESSED_DIR / f"{ticker.lower()}_final.json"

    if not file_path.exists():
        raise FileNotFoundError("Run /run/{ticker} first before building the model.")

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_row_from_income_statement(df, possible_names: list):
    for name in possible_names:
        if name in df.index:
            return df.loc[name]
    return None


def extract_historical_financials(ticker: str) -> dict:
    stock = yf.Ticker(ticker)

    try:
        income_stmt = stock.income_stmt
    except Exception:
        income_stmt = None

    if income_stmt is None or income_stmt.empty:
        try:
            income_stmt = stock.financials
        except Exception:
            income_stmt = None

    if income_stmt is None or income_stmt.empty:
        return {
            "historicals": [],
            "error": "Could not fetch income statement data from yfinance."
        }

    revenue_row = get_row_from_income_statement(
        income_stmt,
        ["Total Revenue", "Revenue"]
    )

    operating_income_row = get_row_from_income_statement(
        income_stmt,
        ["Operating Income", "EBIT"]
    )

    net_income_row = get_row_from_income_statement(
        income_stmt,
        ["Net Income", "Net Income Common Stockholders"]
    )

    if revenue_row is None:
        return {
            "historicals": [],
            "error": "Revenue row not found in income statement."
        }

    historicals = []

    columns_sorted = sorted(income_stmt.columns)

    for col in columns_sorted:
        year = str(col.year) if hasattr(col, "year") else str(col)

        revenue = safe_float(revenue_row.get(col)) if revenue_row is not None else None
        operating_income = safe_float(operating_income_row.get(col)) if operating_income_row is not None else None
        net_income = safe_float(net_income_row.get(col)) if net_income_row is not None else None

        operating_margin = None
        if revenue and operating_income is not None and revenue != 0:
            operating_margin = operating_income / revenue

        historicals.append({
            "year": year,
            "revenue": revenue,
            "operating_income": operating_income,
            "net_income": net_income,
            "operating_margin": operating_margin
        })

    historicals = [item for item in historicals if item["revenue"] is not None]

    return {
        "historicals": historicals,
        "error": None
    }


def forecast_scenario(
    scenario_name: str,
    start_year: int,
    latest_revenue: float,
    latest_operating_margin: float,
    revenue_growth_rates: list,
    margin_changes: list,
    revenue_multiple: float
) -> dict:
    years = [start_year + 1, start_year + 2, start_year + 3]

    forecast = []
    revenue = latest_revenue
    margin = latest_operating_margin

    for i in range(3):
        growth = revenue_growth_rates[i]
        margin = margin + margin_changes[i]
        revenue = revenue * (1 + growth)
        operating_income = revenue * margin
        valuation = revenue * revenue_multiple

        forecast.append({
            "year": years[i],
            "revenue": round(revenue, 2),
            "operating_margin": round(margin, 4),
            "operating_income": round(operating_income, 2),
            "implied_valuation": round(valuation, 2)
        })

    return {
        "scenario": scenario_name,
        "forecast": forecast
    }


def build_three_case_model(ticker: str) -> dict:
    company_db = load_company_database(ticker)
    financial_data = extract_historical_financials(ticker)

    historicals = financial_data["historicals"]
    errors = []

    if financial_data["error"]:
        errors.append(financial_data["error"])

    if not historicals:
        model_output = {
            "ticker": ticker,
            "status": "model_failed",
            "historicals": [],
            "assumptions": {},
            "scenarios": [],
            "errors": errors
        }

        output_file = PROCESSED_DIR / f"{ticker.lower()}_model.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(model_output, f, indent=2, ensure_ascii=False)

        return model_output

    latest = historicals[-1]
    latest_year = int(latest["year"])
    latest_revenue = latest["revenue"]
    latest_operating_margin = latest["operating_margin"]

    if latest_operating_margin is None:
        latest_operating_margin = 0.10

    market_cap = company_db.get("market_snapshot", {}).get("market_cap")
    implied_revenue_multiple = 4.0

    if market_cap and latest_revenue and latest_revenue != 0:
        implied_revenue_multiple = market_cap / latest_revenue

    assumptions = {
        "latest_historical_year": latest_year,
        "latest_revenue": latest_revenue,
        "latest_operating_margin": latest_operating_margin,
        "implied_revenue_multiple": implied_revenue_multiple,
        "note": "This model is simplified for demo use and not investment advice."
    }

    base_case = forecast_scenario(
        scenario_name="Base",
        start_year=latest_year,
        latest_revenue=latest_revenue,
        latest_operating_margin=latest_operating_margin,
        revenue_growth_rates=[0.20, 0.18, 0.15],
        margin_changes=[0.01, 0.01, 0.01],
        revenue_multiple=implied_revenue_multiple
    )

    upside_case = forecast_scenario(
        scenario_name="Upside",
        start_year=latest_year,
        latest_revenue=latest_revenue,
        latest_operating_margin=latest_operating_margin,
        revenue_growth_rates=[0.28, 0.24, 0.20],
        margin_changes=[0.02, 0.015, 0.015],
        revenue_multiple=implied_revenue_multiple * 1.15
    )

    downside_case = forecast_scenario(
        scenario_name="Downside",
        start_year=latest_year,
        latest_revenue=latest_revenue,
        latest_operating_margin=latest_operating_margin,
        revenue_growth_rates=[0.12, 0.10, 0.08],
        margin_changes=[-0.01, 0.0, 0.005],
        revenue_multiple=implied_revenue_multiple * 0.80
    )

    model_output = {
        "ticker": ticker,
        "company_name": company_db.get("company_name"),
        "status": "three_case_model_ready",
        "historicals": historicals,
        "assumptions": assumptions,
        "scenarios": [
            base_case,
            upside_case,
            downside_case
        ],
        "errors": errors,
        "sources": [
            {
                "type": "financial_model_data",
                "name": "Yahoo Finance via yfinance income statement",
                "url": f"https://finance.yahoo.com/quote/{ticker}/financials"
            }
        ]
    }

    output_file = PROCESSED_DIR / f"{ticker.lower()}_model.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(model_output, f, indent=2, ensure_ascii=False)

    return model_output