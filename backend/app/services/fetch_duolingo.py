import re
import requests
import yfinance as yf
from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

DUOLINGO_SOURCES = {
    "ir_home": "https://investors.duolingo.com/",
    "strategy": "https://duolingo.gcs-web.com/company-strategy-overview-0",
    "results": "https://investors.duolingo.com/static-files/762ee063-4fda-4eb8-9331-3b940f00889e",
    "sec_10k": "https://investors.duolingo.com/sec-filings/sec-filing/10-k/0001628280-26-012494"
}


def clean_text(text: str) -> str:
    return " ".join(text.split())


def safe_fetch_page_text(url: str) -> dict:
    try:
        response = requests.get(url, headers=HEADERS, timeout=20)
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "").lower()

        # If PDF or non-html, just keep plain text safely
        if "pdf" in content_type:
            return {
                "url": url,
                "title": "PDF Document",
                "text": f"Fetched PDF successfully from {url}",
                "error": None
            }

        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        title = clean_text(soup.title.get_text()) if soup.title else ""
        text = clean_text(soup.get_text(" ", strip=True))

        return {
            "url": url,
            "title": title,
            "text": text[:15000],
            "error": None
        }

    except Exception as e:
        return {
            "url": url,
            "title": "",
            "text": "",
            "error": str(e)
        }


def first_sentences(text: str, count: int = 3) -> str:
    if not text:
        return ""
    parts = re.split(r'(?<=[.!?])\s+', text)
    return " ".join(parts[:count])


def extract_simple_metrics(results_text: str) -> dict:
    metrics = {}

    if not results_text:
        return metrics

    dau_match = re.search(
        r"surpassing?\s+([0-9]+ million)\s+daily active users|surpass(?:ed|ing)\s+([0-9]+ million)\s+daily active users",
        results_text,
        re.IGNORECASE
    )

    bookings_match = re.search(
        r"more than\s+\$([0-9]+ billion)\s+in bookings",
        results_text,
        re.IGNORECASE
    )

    if dau_match:
        metrics["daily_active_users_2025"] = dau_match.group(1) or dau_match.group(2)

    if bookings_match:
        metrics["bookings_2025"] = f"${bookings_match.group(1)}"

    return metrics


def fetch_brand_data() -> dict:
    ir_home = safe_fetch_page_text(DUOLINGO_SOURCES["ir_home"])
    strategy_page = safe_fetch_page_text(DUOLINGO_SOURCES["strategy"])

    return {
        "ir_summary": first_sentences(ir_home["text"], 2),
        "strategy_summary": first_sentences(strategy_page["text"], 3),
        "raw_ir_text": ir_home["text"],
        "raw_strategy_text": strategy_page["text"],
        "errors": [x for x in [ir_home["error"], strategy_page["error"]] if x],
        "sources": [
            {
                "type": "brand",
                "name": "Duolingo Investor Relations Home",
                "url": ir_home["url"],
                "title": ir_home["title"]
            },
            {
                "type": "positioning",
                "name": "Duolingo Company Strategy Overview",
                "url": strategy_page["url"],
                "title": strategy_page["title"]
            }
        ]
    }


def fetch_results_data() -> dict:
    results_page = safe_fetch_page_text(DUOLINGO_SOURCES["results"])
    metrics = extract_simple_metrics(results_page["text"])

    return {
        "results_summary": first_sentences(results_page["text"], 4),
        "metrics": metrics,
        "raw_results_text": results_page["text"],
        "errors": [x for x in [results_page["error"]] if x],
        "sources": [
            {
                "type": "results",
                "name": "Duolingo FY2025 Results Release",
                "url": results_page["url"],
                "title": results_page["title"]
            }
        ]
    }


def fetch_filings_data() -> dict:
    filing_page = safe_fetch_page_text(DUOLINGO_SOURCES["sec_10k"])

    return {
        "latest_10k_reference": {
            "form_type": "10-K",
            "url": filing_page["url"],
            "title": filing_page["title"]
        },
        "raw_filing_text": filing_page["text"],
        "errors": [x for x in [filing_page["error"]] if x],
        "sources": [
            {
                "type": "filing",
                "name": "Duolingo 10-K Filing Page",
                "url": filing_page["url"],
                "title": filing_page["title"]
            }
        ]
    }


def fetch_market_data(ticker_symbol: str = "DUOL") -> dict:
    try:
        ticker = yf.Ticker(ticker_symbol)

        company_name = None
        current_price = None
        market_cap = None
        sector = None
        industry = None
        fifty_two_week_high = None
        fifty_two_week_low = None
        history_records = []

        try:
            fast_info = ticker.fast_info
            current_price = fast_info.get("lastPrice")
            market_cap = fast_info.get("marketCap")
            fifty_two_week_high = fast_info.get("yearHigh")
            fifty_two_week_low = fast_info.get("yearLow")
        except Exception:
            pass

        try:
            info = ticker.info
            company_name = info.get("longName")
            sector = info.get("sector")
            industry = info.get("industry")
            current_price = current_price or info.get("currentPrice")
            market_cap = market_cap or info.get("marketCap")
            fifty_two_week_high = fifty_two_week_high or info.get("fiftyTwoWeekHigh")
            fifty_two_week_low = fifty_two_week_low or info.get("fiftyTwoWeekLow")
        except Exception:
            pass

        try:
            history = ticker.history(period="6mo")
            if not history.empty:
                history = history.reset_index()

                for _, row in history.iterrows():
                    history_records.append({
                        "date": str(row["Date"].date()),
                        "open": float(row["Open"]),
                        "high": float(row["High"]),
                        "low": float(row["Low"]),
                        "close": float(row["Close"]),
                        "volume": int(row["Volume"])
                    })
        except Exception:
            pass

        return {
            "ticker": ticker_symbol,
            "company_name_from_market": company_name,
            "sector": sector,
            "industry": industry,
            "market_cap": market_cap,
            "current_price": current_price,
            "fifty_two_week_high": fifty_two_week_high,
            "fifty_two_week_low": fifty_two_week_low,
            "price_history_6m": history_records,
            "error": None,
            "sources": [
                {
                    "type": "market_data",
                    "name": "Yahoo Finance via yfinance",
                    "url": f"https://finance.yahoo.com/quote/{ticker_symbol}"
                }
            ]
        }

    except Exception as e:
        return {
            "ticker": ticker_symbol,
            "company_name_from_market": None,
            "sector": None,
            "industry": None,
            "market_cap": None,
            "current_price": None,
            "fifty_two_week_high": None,
            "fifty_two_week_low": None,
            "price_history_6m": [],
            "error": str(e),
            "sources": [
                {
                    "type": "market_data",
                    "name": "Yahoo Finance via yfinance",
                    "url": f"https://finance.yahoo.com/quote/{ticker_symbol}"
                }
            ]
        }


def fetch_duolingo_data() -> dict:
    brand = fetch_brand_data()
    results = fetch_results_data()
    filings = fetch_filings_data()
    market = fetch_market_data("DUOL")

    all_sources = []
    all_sources.extend(brand["sources"])
    all_sources.extend(results["sources"])
    all_sources.extend(filings["sources"])
    all_sources.extend(market["sources"])

    all_errors = []
    all_errors.extend(brand.get("errors", []))
    all_errors.extend(results.get("errors", []))
    all_errors.extend(filings.get("errors", []))
    if market.get("error"):
        all_errors.append(market["error"])

    return {
        "company": {
            "name": "Duolingo, Inc.",
            "ticker": "DUOL",
            "cik": "0001562088"
        },
        "brand": {
            "ir_summary": brand["ir_summary"],
            "strategy_summary": brand["strategy_summary"]
        },
        "results": {
            "results_summary": results["results_summary"],
            "metrics": results["metrics"]
        },
        "market": market,
        "filings": {
            "latest_10k_reference": filings["latest_10k_reference"]
        },
        "raw_text": {
            "ir_home": brand["raw_ir_text"],
            "strategy": brand["raw_strategy_text"],
            "results": results["raw_results_text"],
            "filing": filings["raw_filing_text"]
        },
        "sources": all_sources,
        "errors": all_errors
    }