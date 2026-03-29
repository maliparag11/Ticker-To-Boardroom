from pathlib import Path
import json

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from backend.app.pipeline import run_pipeline
from backend.app.services.build_model import build_three_case_model
from backend.app.services.build_charts import build_all_charts
from backend.app.services.export_reports import export_reports
from backend.app.services.ai_reasoning import run_reasoning_agent
from backend.app.services.boardroom_stress_test import run_boardroom_stress_test


app = FastAPI(title="Ticker to Boardroom API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "API is running"}


@app.post("/run/{ticker}")
def run_company_pipeline(ticker: str):
    try:
        run_pipeline(ticker.upper())
        return {"message": f"Pipeline finished for {ticker.upper()}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/company/{ticker}")
def get_company_data(ticker: str):
    file_path = Path("backend/app/data/processed") / f"{ticker.lower()}_final.json"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Run the pipeline first.")

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


@app.post("/model/{ticker}")
def run_financial_model(ticker: str):
    try:
        return build_three_case_model(ticker.upper())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/model/{ticker}")
def get_financial_model(ticker: str):
    file_path = Path("backend/app/data/processed") / f"{ticker.lower()}_model.json"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Run /model/{ticker} first.")

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


@app.post("/charts/{ticker}")
def generate_charts(ticker: str):
    try:
        return build_all_charts(ticker.upper())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/chart/revenue/{ticker}")
def get_revenue_chart(ticker: str):
    file_path = Path("backend/app/data/processed/charts") / f"{ticker.lower()}_revenue_chart.png"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Run /charts/{ticker} first.")

    return FileResponse(file_path, media_type="image/png")


@app.get("/chart/valuation/{ticker}")
def get_valuation_chart(ticker: str):
    file_path = Path("backend/app/data/processed/charts") / f"{ticker.lower()}_valuation_chart.png"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Run /charts/{ticker} first.")

    return FileResponse(file_path, media_type="image/png")


@app.post("/reports/{ticker}")
def generate_reports(ticker: str):
    try:
        return export_reports(ticker.upper())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/report/memo/{ticker}")
def get_investment_memo(ticker: str):
    file_path = Path("backend/app/data/processed/reports") / f"{ticker.lower()}_investment_memo.html"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Run /reports/{ticker} first.")

    return FileResponse(file_path, media_type="text/html")


@app.get("/report/shareholder/{ticker}")
def get_shareholder_report(ticker: str):
    file_path = Path("backend/app/data/processed/reports") / f"{ticker.lower()}_shareholder_report.html"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Run /reports/{ticker} first.")

    return FileResponse(file_path, media_type="text/html")


@app.post("/reason/{ticker}")
def run_reasoning(ticker: str):
    try:
        return run_reasoning_agent(ticker.upper())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reason/{ticker}")
def get_reasoning(ticker: str):
    file_path = Path("backend/app/data/processed/reasoning") / f"{ticker.lower()}_reasoning.json"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Run /reason/{ticker} first.")

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/dashboard/{ticker}")
def dashboard_summary(ticker: str):
    company_file = Path("backend/app/data/processed") / f"{ticker.lower()}_final.json"
    model_file = Path("backend/app/data/processed") / f"{ticker.lower()}_model.json"
    reason_file = Path("backend/app/data/processed/reasoning") / f"{ticker.lower()}_reasoning.json"

    if not company_file.exists() or not model_file.exists() or not reason_file.exists():
        raise HTTPException(status_code=404, detail="Run pipeline, model, and reasoning first.")

    with open(company_file, "r", encoding="utf-8") as f:
        company_data = json.load(f)

    with open(model_file, "r", encoding="utf-8") as f:
        model_data = json.load(f)

    with open(reason_file, "r", encoding="utf-8") as f:
        reason_data = json.load(f)

    latest = model_data.get("historicals", [])[-1]
    base_case = next((s for s in model_data.get("scenarios", []) if s["scenario"] == "Base"), {})
    base_2028 = base_case.get("forecast", [{}])[-1]

    return {
        "ticker": ticker.upper(),
        "company_name": company_data.get("company_name"),
        "brand_summary": company_data.get("brand_summary"),
        "latest_revenue": latest.get("revenue"),
        "latest_operating_margin": latest.get("operating_margin"),
        "base_2028_revenue": base_2028.get("revenue"),
        "base_2028_valuation": base_2028.get("implied_valuation"),
        "investment_thesis": reason_data.get("reasoning", {}).get("investment_thesis", []),
        "risks": reason_data.get("reasoning", {}).get("risks", []),
        "strategic_options": reason_data.get("reasoning", {}).get("strategic_options", [])
    }

@app.post("/stress/{ticker}")
def run_stress_test(ticker: str):
    try:
        return run_boardroom_stress_test(ticker.upper())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stress/{ticker}")
def get_stress_test(ticker: str):
    file_path = Path("backend/app/data/processed/stress_test") / f"{ticker.lower()}_stress_test.json"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Run /stress/{ticker} first.")

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)