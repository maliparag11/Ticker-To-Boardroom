# from backend.app.schemas import (
#     CompanyDatabase,
#     EvidenceItem,
#     MarketSnapshot,
#     SourceItem,
# )


# def get_source_by_type(sources: list, source_type: str) -> dict:
#     for source in sources:
#         if source.get("type") == source_type:
#             return source
#     return {}


# def build_brand_summary(raw_data: dict) -> str:
#     ir_summary = raw_data.get("brand", {}).get("ir_summary", "")
#     strategy_summary = raw_data.get("brand", {}).get("strategy_summary", "")

#     summary = f"{ir_summary} {strategy_summary}".strip()

#     if not summary:
#         summary = (
#             "Duolingo is a digital education platform focused on mobile-first learning, "
#             "with recurring monetisation and global user reach."
#         )

#     return summary


# def build_business_model(raw_data: dict) -> str:
#     summary = build_brand_summary(raw_data)

#     if summary and summary != "No brand summary found.":
#         return summary

#     return "Public company with app-based digital product and recurring monetisation."


# def build_risks(raw_data: dict) -> list:
#     risks = []

#     brand_text = build_brand_summary(raw_data).lower()

#     if "learn" in brand_text or "education" in brand_text:
#         risks.append("User growth may slow if learner engagement becomes weaker.")

#     if raw_data.get("market", {}).get("current_price") is not None:
#         risks.append("Public market sentiment can change valuation quickly after results.")

#     if not risks:
#         risks.append("Need deeper filing analysis to identify more company-specific risks.")

#     return risks


# def build_opportunities(raw_data: dict) -> list:
#     opportunities = []

#     opportunities.append("The company can grow revenue through continued user growth and paid conversion.")
#     opportunities.append("Margin expansion is possible as scale increases.")
#     opportunities.append("The platform can expand through new products, subscriptions, or adjacent education tools.")

#     return opportunities

# def build_evidence_locker(raw_data: dict) -> list:
#     evidence_items = []
#     sources = raw_data.get("sources", [])

#     brand_source = get_source_by_type(sources, "brand")
#     positioning_source = get_source_by_type(sources, "positioning")
#     results_source = get_source_by_type(sources, "results")
#     filing_source = get_source_by_type(sources, "filing")

#     brand_summary = raw_data.get("brand", {}).get("ir_summary", "")
#     strategy_summary = raw_data.get("brand", {}).get("strategy_summary", "")
#     metrics = raw_data.get("results", {}).get("metrics", {})

#     if brand_summary:
#         evidence_items.append(
#             EvidenceItem(
#                 label="Brand summary",
#                 detail=brand_summary[:250],
#                 source_name=brand_source.get("name", "Unknown source"),
#                 source_url=brand_source.get("url", "")
#             )
#         )

#     if strategy_summary:
#         evidence_items.append(
#             EvidenceItem(
#                 label="Strategy summary",
#                 detail=strategy_summary[:250],
#                 source_name=positioning_source.get("name", "Unknown source"),
#                 source_url=positioning_source.get("url", "")
#             )
#         )

#     for key, value in metrics.items():
#         evidence_items.append(
#             EvidenceItem(
#                 label=f"Metric: {key}",
#                 detail=str(value),
#                 source_name=results_source.get("name", "Unknown source"),
#                 source_url=results_source.get("url", "")
#             )
#         )

#     filing_ref = raw_data.get("filings", {}).get("latest_10k_reference", {})
#     if filing_ref:
#         evidence_items.append(
#             EvidenceItem(
#                 label="Latest filing reference",
#                 detail=f"{filing_ref.get('form_type', '')} - {filing_ref.get('title', '')}",
#                 source_name=filling_source_name(filing_source),
#                 source_url=filling_source_url(filing_source)
#             )
#         )

#     return [item.model_dump() for item in evidence_items]


# def filling_source_name(filing_source: dict) -> str:
#     return filing_source.get("name", "Unknown source")


# def filling_source_url(filing_source: dict) -> str:
#     return filing_source.get("url", "")


# def build_company_database(raw_data: dict) -> dict:
#     database = CompanyDatabase(
#         ticker=raw_data["company"]["ticker"],
#         company_name=raw_data["company"]["name"],
#         cik=raw_data["company"]["cik"],
#         brand_summary=build_brand_summary(raw_data),
#         business_model=build_business_model(raw_data),
#         key_metrics=raw_data.get("results", {}).get("metrics", {}),
#         market_snapshot=MarketSnapshot(
#             market_cap=raw_data.get("market", {}).get("market_cap"),
#             current_price=raw_data.get("market", {}).get("current_price"),
#             sector=raw_data.get("market", {}).get("sector"),
#             industry=raw_data.get("market", {}).get("industry"),
#         ),
#         risks=build_risks(raw_data),
#         opportunities=build_opportunities(raw_data),
#         evidence_locker=build_evidence_locker(raw_data),
#         filings=raw_data.get("filings", {}),
#         sources=[SourceItem(**source) for source in raw_data.get("sources", [])],
#         errors=raw_data.get("errors", []),
#         status="company_database_ready",
#     )

#     return database.model_dump()

import re

from backend.app.schemas import (
    CompanyDatabase,
    EvidenceItem,
    MarketSnapshot,
    SourceItem,
)


def get_source_by_type(sources: list, source_type: str) -> dict:
    for source in sources:
        if source.get("type") == source_type:
            return source
    return {}


def clean_text(text: str) -> str:
    return " ".join((text or "").split())


def first_sentences(text: str, count: int = 2) -> str:
    text = clean_text(text)
    if not text:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", text)
    return " ".join(parts[:count]).strip()


def find_keyword_snippet(text: str, keywords: list[str], window: int = 260) -> str:
    text = clean_text(text)
    if not text:
        return ""

    lowered = text.lower()

    for keyword in keywords:
        idx = lowered.find(keyword.lower())
        if idx != -1:
            start = max(0, idx - 60)
            end = min(len(text), idx + window)
            snippet = text[start:end].strip()

            if start > 0:
                snippet = "..." + snippet
            if end < len(text):
                snippet = snippet + "..."

            return snippet

    return ""


def get_metric_value(raw_data: dict, key: str):
    return raw_data.get("results", {}).get("metrics", {}).get(key)


def build_brand_summary(raw_data: dict) -> str:
    ir_summary = raw_data.get("brand", {}).get("ir_summary", "")
    strategy_summary = raw_data.get("brand", {}).get("strategy_summary", "")

    raw_ir_text = raw_data.get("raw_text", {}).get("ir_home", "")
    raw_strategy_text = raw_data.get("raw_text", {}).get("strategy", "")
    raw_results_text = raw_data.get("raw_text", {}).get("results", "")
    raw_filing_text = raw_data.get("raw_text", {}).get("filing", "")

    summary_parts = []

    if ir_summary:
        summary_parts.append(ir_summary)

    if strategy_summary and strategy_summary not in summary_parts:
        summary_parts.append(strategy_summary)

    if not summary_parts:
        strategy_snippet = find_keyword_snippet(
            raw_strategy_text,
            [
                "mission",
                "strategy",
                "subscription",
                "learner",
                "education",
                "language",
                "mobile",
                "app",
            ],
        )
        if strategy_snippet:
            summary_parts.append(strategy_snippet)

    if not summary_parts:
        ir_snippet = find_keyword_snippet(
            raw_ir_text,
            [
                "investor",
                "growth",
                "subscription",
                "learner",
                "mobile",
                "education",
            ],
        )
        if ir_snippet:
            summary_parts.append(ir_snippet)

    if len(summary_parts) < 2:
        results_snippet = find_keyword_snippet(
            raw_results_text,
            [
                "daily active users",
                "paid subscribers",
                "bookings",
                "revenue",
            ],
        )
        if results_snippet:
            summary_parts.append(results_snippet)

    if len(summary_parts) < 2:
        filing_snippet = find_keyword_snippet(
            raw_filing_text,
            [
                "subscription",
                "advertising",
                "learner",
                "education",
                "revenue",
            ],
        )
        if filing_snippet:
            summary_parts.append(filing_snippet)

    summary = " ".join([part for part in summary_parts if part]).strip()

    if not summary:
        summary = (
            "Duolingo is a digital education platform focused on mobile-first learning, "
            "with recurring monetisation and global user reach."
        )

    return summary


def build_business_model(raw_data: dict) -> str:
    metrics = raw_data.get("results", {}).get("metrics", {})
    market = raw_data.get("market", {})
    brand_summary = build_brand_summary(raw_data)

    revenue_parts = []

    if metrics.get("paid_subscribers_2025"):
        revenue_parts.append(
            f"paid subscription scale is supported by {metrics['paid_subscribers_2025']} paid subscribers"
        )

    if metrics.get("bookings_2025"):
        revenue_parts.append(f"bookings reached {metrics['bookings_2025']}")

    if metrics.get("revenue_2025"):
        revenue_parts.append(f"reported revenue reached {metrics['revenue_2025']}")

    model_text = (
        "Duolingo operates a mobile-first digital education platform with freemium user acquisition, "
        "subscription monetisation, and platform expansion into adjacent learning products."
    )

    if revenue_parts:
        model_text += " In the latest public materials, " + "; ".join(revenue_parts) + "."

    if market.get("sector") or market.get("industry"):
        model_text += (
            f" Market classification places the company in "
            f"{market.get('sector') or 'its sector'} / {market.get('industry') or 'its industry'}."
        )

    if brand_summary and brand_summary not in model_text:
        model_text += f" Brand and positioning context: {brand_summary[:320]}"

    return model_text.strip()


def build_risks(raw_data: dict) -> list:
    risks = []

    brand_text = build_brand_summary(raw_data).lower()
    metrics = raw_data.get("results", {}).get("metrics", {})
    market = raw_data.get("market", {})
    errors = raw_data.get("errors", [])

    if "education" in brand_text or "learner" in brand_text or "daily active users" in brand_text:
        risks.append("Growth may slow if user engagement, retention, or paid conversion weakens.")

    if metrics.get("daily_active_users_2025") or metrics.get("monthly_active_users_2025"):
        risks.append("A large user base helps scale, but any slowdown in active user growth can pressure future revenue expectations.")

    if metrics.get("paid_subscribers_2025"):
        risks.append("Subscription businesses depend on keeping paid subscribers engaged and limiting churn.")

    if market.get("current_price") is not None or market.get("market_cap") is not None:
        risks.append("As a public company, valuation can move sharply after earnings, guidance changes, or broader market repricing.")

    if errors:
        risks.append("Some source fetches failed or returned limited text, so parts of the investment case still need stronger evidence coverage.")

    if not risks:
        risks.append("Need deeper filing and operating metric analysis to identify more company-specific risks.")

    return risks[:5]


def build_opportunities(raw_data: dict) -> list:
    opportunities = []

    metrics = raw_data.get("results", {}).get("metrics", {})
    brand_text = build_brand_summary(raw_data).lower()

    if metrics.get("daily_active_users_2025") or metrics.get("monthly_active_users_2025"):
        opportunities.append("Large active user scale gives the company room to improve monetisation and paid conversion over time.")

    if metrics.get("paid_subscribers_2025"):
        opportunities.append("The paid subscriber base creates a strong foundation for recurring revenue growth and upsell opportunities.")

    if metrics.get("bookings_2025") or metrics.get("revenue_2025"):
        opportunities.append("Strong recent bookings and revenue performance can support reinvestment, product launches, and strategic flexibility.")

    if "education" in brand_text or "language" in brand_text or "learning" in brand_text:
        opportunities.append("The platform can expand into adjacent education products, new subjects, and deeper learner workflows.")

    opportunities.append("Operational scale can support margin expansion if revenue grows faster than fixed platform costs.")

    return opportunities[:5]


def build_evidence_locker(raw_data: dict) -> list:
    evidence_items = []
    sources = raw_data.get("sources", [])

    brand_source = get_source_by_type(sources, "brand")
    positioning_source = get_source_by_type(sources, "positioning")
    results_source = get_source_by_type(sources, "results")
    filing_source = get_source_by_type(sources, "filing")
    market_source = get_source_by_type(sources, "market_data")

    brand_summary = raw_data.get("brand", {}).get("ir_summary", "")
    strategy_summary = raw_data.get("brand", {}).get("strategy_summary", "")
    results_summary = raw_data.get("results", {}).get("results_summary", "")
    metrics = raw_data.get("results", {}).get("metrics", {})
    filing_ref = raw_data.get("filings", {}).get("latest_10k_reference", {})
    market = raw_data.get("market", {})

    raw_ir_text = raw_data.get("raw_text", {}).get("ir_home", "")
    raw_strategy_text = raw_data.get("raw_text", {}).get("strategy", "")
    raw_results_text = raw_data.get("raw_text", {}).get("results", "")
    raw_filing_text = raw_data.get("raw_text", {}).get("filing", "")

    if brand_summary:
        evidence_items.append(
            EvidenceItem(
                label="Brand summary",
                detail=brand_summary[:280],
                source_name=brand_source.get("name", "Unknown source"),
                source_url=brand_source.get("url", ""),
            )
        )

    strategy_snippet = strategy_summary or find_keyword_snippet(
        raw_strategy_text,
        ["mission", "strategy", "subscription", "education", "learner", "mobile"],
    )
    if strategy_snippet:
        evidence_items.append(
            EvidenceItem(
                label="Positioning claim",
                detail=strategy_snippet[:280],
                source_name=positioning_source.get("name", "Unknown source"),
                source_url=positioning_source.get("url", ""),
            )
        )

    ir_snippet = find_keyword_snippet(
        raw_ir_text,
        ["investor", "growth", "subscription", "learner", "education"],
    )
    if ir_snippet:
        evidence_items.append(
            EvidenceItem(
                label="Investor relations snippet",
                detail=ir_snippet[:280],
                source_name=brand_source.get("name", "Unknown source"),
                source_url=brand_source.get("url", ""),
            )
        )

    if results_summary:
        evidence_items.append(
            EvidenceItem(
                label="Results summary",
                detail=results_summary[:280],
                source_name=results_source.get("name", "Unknown source"),
                source_url=results_source.get("url", ""),
            )
        )

    results_snippet = find_keyword_snippet(
        raw_results_text,
        ["daily active users", "paid subscribers", "bookings", "revenue", "adjusted ebitda"],
    )
    if results_snippet:
        evidence_items.append(
            EvidenceItem(
                label="Results release snippet",
                detail=results_snippet[:280],
                source_name=results_source.get("name", "Unknown source"),
                source_url=results_source.get("url", ""),
            )
        )

    for key, value in metrics.items():
        evidence_items.append(
            EvidenceItem(
                label=f"Metric: {key}",
                detail=str(value),
                source_name=results_source.get("name", "Unknown source"),
                source_url=results_source.get("url", ""),
            )
        )

    if market.get("current_price") is not None:
        evidence_items.append(
            EvidenceItem(
                label="Market price snapshot",
                detail=f"Current price: {market.get('current_price')}",
                source_name=market_source.get("name", "Unknown source"),
                source_url=market_source.get("url", ""),
            )
        )

    if market.get("market_cap") is not None:
        evidence_items.append(
            EvidenceItem(
                label="Market capitalisation snapshot",
                detail=f"Market cap: {market.get('market_cap')}",
                source_name=market_source.get("name", "Unknown source"),
                source_url=market_source.get("url", ""),
            )
        )

    if market.get("sector") or market.get("industry"):
        evidence_items.append(
            EvidenceItem(
                label="Sector and industry classification",
                detail=f"Sector: {market.get('sector') or 'N/A'} | Industry: {market.get('industry') or 'N/A'}",
                source_name=market_source.get("name", "Unknown source"),
                source_url=market_source.get("url", ""),
            )
        )

    filing_snippet = find_keyword_snippet(
        raw_filing_text,
        ["risk factors", "subscription", "revenue", "competition", "advertising"],
    )
    if filing_snippet:
        evidence_items.append(
            EvidenceItem(
                label="Filing snippet",
                detail=filing_snippet[:280],
                source_name=filing_source.get("name", "Unknown source"),
                source_url=filing_source.get("url", ""),
            )
        )

    if filing_ref:
        evidence_items.append(
            EvidenceItem(
                label="Latest filing reference",
                detail=f"{filing_ref.get('form_type', '')} - {filing_ref.get('title', '')}",
                source_name=filing_source.get("name", "Unknown source"),
                source_url=filing_source.get("url", ""),
            )
        )

    return [item.model_dump() for item in evidence_items]


def build_company_database(raw_data: dict) -> dict:
    database = CompanyDatabase(
        ticker=raw_data["company"]["ticker"],
        company_name=raw_data["company"]["name"],
        cik=raw_data["company"]["cik"],
        brand_summary=build_brand_summary(raw_data),
        business_model=build_business_model(raw_data),
        key_metrics=raw_data.get("results", {}).get("metrics", {}),
        market_snapshot=MarketSnapshot(
            market_cap=raw_data.get("market", {}).get("market_cap"),
            current_price=raw_data.get("market", {}).get("current_price"),
            sector=raw_data.get("market", {}).get("sector"),
            industry=raw_data.get("market", {}).get("industry"),
        ),
        risks=build_risks(raw_data),
        opportunities=build_opportunities(raw_data),
        evidence_locker=build_evidence_locker(raw_data),
        filings=raw_data.get("filings", {}),
        sources=[SourceItem(**source) for source in raw_data.get("sources", [])],
        errors=raw_data.get("errors", []),
        status="company_database_ready",
    )

    return database.model_dump()