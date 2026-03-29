from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")  # needed for server use

import matplotlib.pyplot as plt


PROCESSED_DIR = Path("backend/app/data/processed")
CHARTS_DIR = PROCESSED_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)


def load_model(ticker: str) -> dict:
    file_path = PROCESSED_DIR / f"{ticker.lower()}_model.json"

    if not file_path.exists():
        raise FileNotFoundError("Run /model/{ticker} first.")

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_revenue_chart(ticker: str) -> str:
    model_data = load_model(ticker)

    historicals = model_data.get("historicals", [])
    scenarios = model_data.get("scenarios", [])

    historical_years = [int(item["year"]) for item in historicals]
    historical_revenues = [item["revenue"] / 1_000_000 for item in historicals]

    plt.figure(figsize=(10, 6))
    plt.plot(historical_years, historical_revenues, marker="o", label="Historical")

    for scenario in scenarios:
        scenario_name = scenario["scenario"]
        forecast = scenario["forecast"]

        years = [item["year"] for item in forecast]
        revenues = [item["revenue"] / 1_000_000 for item in forecast]

        plt.plot(years, revenues, marker="o", linestyle="--", label=scenario_name)

    plt.title(f"{ticker} Revenue History and Forecast")
    plt.xlabel("Year")
    plt.ylabel("Revenue (USD millions)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    file_path = CHARTS_DIR / f"{ticker.lower()}_revenue_chart.png"
    plt.savefig(file_path, dpi=150)
    plt.close()

    return str(file_path)


def build_valuation_chart(ticker: str) -> str:
    model_data = load_model(ticker)
    scenarios = model_data.get("scenarios", [])

    scenario_names = []
    terminal_values = []

    for scenario in scenarios:
        scenario_names.append(scenario["scenario"])
        last_year = scenario["forecast"][-1]
        terminal_values.append(last_year["implied_valuation"] / 1_000_000_000)

    plt.figure(figsize=(8, 5))
    bars = plt.bar(scenario_names, terminal_values)

    plt.title(f"{ticker} 2028 Implied Valuation by Scenario")
    plt.xlabel("Scenario")
    plt.ylabel("Implied Valuation (USD billions)")
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()

    for bar, value in zip(bars, terminal_values):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:.1f}B",
            ha="center",
            va="bottom"
        )

    file_path = CHARTS_DIR / f"{ticker.lower()}_valuation_chart.png"
    plt.savefig(file_path, dpi=150)
    plt.close()

    return str(file_path)


def build_all_charts(ticker: str) -> dict:
    revenue_chart = build_revenue_chart(ticker)
    valuation_chart = build_valuation_chart(ticker)

    return {
        "ticker": ticker,
        "status": "charts_ready",
        "charts": {
            "revenue_chart": revenue_chart,
            "valuation_chart": valuation_chart
        }
    }