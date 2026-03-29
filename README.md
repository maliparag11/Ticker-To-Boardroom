# Ticker to Boardroom

A small **Corporate Finance Autopilot** demo for a public company.

This project takes public company information, turns it into structured data, builds a simple **Base / Upside / Downside** financial model, makes charts, and creates investor-style outputs.

**Demo company:** Duolingo (`DUOL`)  
**Project type:** Student hackathon demo  
**Important:** This project is for learning only. It is **not investment advice**.

---

## What this project does

The app follows a simple pipeline:

1. **Ingest data** from public sources
   - investor relations pages
   - company strategy page
   - SEC filing page
   - Yahoo Finance market data

2. **Transform the data** into a structured company database
   - company identity
   - brand summary
   - business model
   - market snapshot
   - risks and opportunities
   - evidence locker with linked sources

3. **Build a financial model**
   - historical financials
   - Base case
   - Upside case
   - Downside case

4. **Create outputs**
   - revenue chart
   - valuation chart
   - investment memo
   - monthly shareholder report
   - boardroom stress test

5. **Show everything in one dashboard**
   - run each step from the UI
   - view charts and reports
   - review score, risks, and next actions

---

## Why I built this

The goal was to show a finance workflow that looks closer to a real product than a single prompt.

Instead of only generating text, the system:
- collects public data,
- structures it,
- validates it,
- builds a reusable model,
- creates visible outputs,
- and exposes the steps through an app.

This matches the idea of a small finance copilot for investor, lending, or advisory work.

---

## Tech stack

### Backend
- FastAPI
- Pydantic
- pandas
- requests
- BeautifulSoup
- yfinance
- matplotlib
- Jinja2
- python-dotenv

### Frontend
- Next.js
- React
- Tailwind CSS

### Dev / Run
- Docker
- Docker Compose

---

## Environment Variables

Create a `.env` file in the project root using `.env.example`.

Example:

OPENAI_API_KEY=your_openai_api_key_here

---

## Project structure

```text
ticker-to-boardroom/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── pipeline.py
│   │   ├── schemas.py
│   │   ├── data/
│   │   └── services/
│   │       ├── fetch_duolingo.py
│   │       ├── build_company_db.py
│   │       ├── build_model.py
│   │       ├── build_charts.py
│   │       ├── export_reports.py
│   │       └── boardroom_stress_test.py
├── frontend/
│   ├── app/
│   └── package.json
├── requirements.txt
├── docker-compose.yml
└── README.md
```

---

## How to run

### Option 1: Run with Docker

```bash
docker compose up --build
```

Then open:
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000`

### Option 2: Run locally

#### Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

#### Frontend

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

---

## Main API routes

### Pipeline
- `POST /run/DUOL` - fetch and build company data
- `GET /company/DUOL` - load processed company data

### Model
- `POST /model/DUOL` - build three-case model
- `GET /model/DUOL` - load saved model

### Charts
- `POST /charts/DUOL` - build charts
- `GET /chart/revenue/DUOL` - revenue chart
- `GET /chart/valuation/DUOL` - valuation chart

### Reports
- `POST /reports/DUOL` - build reports
- `GET /report/memo/DUOL` - investment memo
- `GET /report/shareholder/DUOL` - shareholder report

### Stress test
- `POST /stress/DUOL` - run boardroom stress test
- `GET /stress/DUOL` - load saved stress test

---

## Example workflow

Use this order in the dashboard:

1. Run Pipeline  
2. Build Model  
3. Build Charts  
4. Build Reports  
5. Run Stress Test

This gives you a full company package from ingestion to output.

---

## What is inside the outputs

### Company database
Contains:
- company name
- ticker
- CIK
- brand summary
- business model
- key metrics
- market snapshot
- risks
- opportunities
- evidence locker
- source list

### Financial model
Contains:
- historical revenue and margin data
- assumptions
- Base / Upside / Downside forecasts
- implied valuation by scenario

### Reports
Creates:
- **Investment Memo**
- **Monthly Shareholder Report**

### Boardroom stress test
Creates:
- readiness score out of 100
- verdict
- red flags
- committee questions
- next best actions

---

## Public data sources used

This demo uses public information only:
- Duolingo Investor Relations website
- Duolingo strategy page
- Duolingo SEC filing page
- Yahoo Finance via `yfinance`

Please use scraping carefully and respectfully.

---

## Limitations

This is a hackathon demo, so there are important limits:
- right now the demo is focused on **one company**: `DUOL`
- the financial model is **simple** and uses a revenue-multiple approach
- source extraction is still lightweight and does not parse every filing deeply
- some data points depend on public page structure and can break if the source page changes
- outputs are educational and should not be used for real investing decisions

---

## What I would do next with more time

- support many tickers, not only DUOL
- add deeper SEC filing parsing
- add caching and retry logic for failed fetches
- add tests for pipeline and API routes
- add stronger source validation and freshness tracking
- add true assumption sensitivity controls in the UI
- export to PowerPoint or PDF automatically
- improve the reasoning layer with clearer traces and evaluation

---

## Notes for submission

In the final hackathon submission I would also include:
- a short demo video
- a one-page write-up
- key design decisions and trade-offs
- the main libraries, APIs, and AI tools used

---

## Disclaimer

This project is a student hackathon demo made with public information.  
It is **not investment advice**.
