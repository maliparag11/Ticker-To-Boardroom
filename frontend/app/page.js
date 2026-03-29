"use client";

import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8000";

export default function Home() {
  const [ticker, setTicker] = useState("DUOL");
  const [status, setStatus] = useState("Ready");
  const [loading, setLoading] = useState(false);
  const [companyData, setCompanyData] = useState(null);
  const [modelData, setModelData] = useState(null);
  const [reasonData, setReasonData] = useState(null);
  const [stressData, setStressData] = useState(null);
  const [error, setError] = useState("");

  async function callPost(path, successMessage) {
    try {
      setLoading(true);
      setError("");
      setStatus(`Running ${path}...`);

      const response = await fetch(`${API_BASE}${path}`, {
        method: "POST",
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
      }

      setStatus(successMessage);
      return data;
    } catch (err) {
      setError(err.message);
      setStatus("Failed");
      return null;
    } finally {
      setLoading(false);
    }
  }

  async function callGet(path, setter, successMessage) {
    try {
      setLoading(true);
      setError("");
      setStatus(`Loading ${path}...`);

      const response = await fetch(`${API_BASE}${path}`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
      }

      setter(data);
      setStatus(successMessage);
      return data;
    } catch (err) {
      setError(err.message);
      setStatus("Failed");
      return null;
    } finally {
      setLoading(false);
    }
  }

  async function runPipeline() {
    const result = await callPost(`/run/${ticker}`, "Pipeline completed");
    if (result) {
      await callGet(
        `/company/${ticker}`,
        setCompanyData,
        "Company data loaded",
      );
    }
  }

  async function runModel() {
    const result = await callPost(`/model/${ticker}`, "Model completed");
    if (result) setModelData(result);
  }

  async function runReasoning() {
    const result = await callPost(`/reason/${ticker}`, "Reasoning completed");
    if (result) setReasonData(result);
  }

  async function runStressTest() {
    const result = await callPost(
      `/stress/${ticker}`,
      "Boardroom stress test completed",
    );
    if (result) setStressData(result);
  }

  async function loadCompany() {
    await callGet(`/company/${ticker}`, setCompanyData, "Company data loaded");
  }

  async function loadModel() {
    await callGet(`/model/${ticker}`, setModelData, "Model loaded");
  }

  async function loadReasoning() {
    await callGet(`/reason/${ticker}`, setReasonData, "Reasoning loaded");
  }

  async function loadStressTest() {
    await callGet(
      `/stress/${ticker}`,
      setStressData,
      "Boardroom stress test loaded",
    );
  }

  async function buildCharts() {
    await callPost(`/charts/${ticker}`, "Charts generated");
  }

  async function buildReports() {
    await callPost(`/reports/${ticker}`, "Reports generated");
  }

  const baseCase =
    modelData?.scenarios?.find((item) => item.scenario === "Base") || null;
  const upsideCase =
    modelData?.scenarios?.find((item) => item.scenario === "Upside") || null;
  const downsideCase =
    modelData?.scenarios?.find((item) => item.scenario === "Downside") || null;

  const base2028 = baseCase?.forecast?.[2] || null;
  const upside2028 = upsideCase?.forecast?.[2] || null;
  const downside2028 = downsideCase?.forecast?.[2] || null;

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-800 text-white">
      <div className="max-w-7xl mx-auto px-6 py-8 space-y-6">
        <section className="rounded-3xl border border-white/10 bg-white/10 backdrop-blur-md shadow-2xl p-6 md:p-8">
          <div className="flex flex-col xl:flex-row xl:items-center xl:justify-between gap-6">
            <div>
              <p className="text-sm uppercase tracking-[0.25em] text-cyan-300">
                Hackathon Project
              </p>
              <h1 className="text-4xl md:text-5xl font-bold mt-2">
                Corporate Finance Autopilot
              </h1>
              <p className="text-slate-200 mt-3 max-w-3xl leading-7">
                A simple dashboard that ingests public company data, builds a
                three-case model, generates reports, and shows reasoning with
                logs. As a demo it only supports Duolingo (DUOL) but can be easily extended to other tickers with more time.
              </p>
            </div>

            <div className="rounded-2xl bg-slate-900/70 border border-white/10 p-4 min-w-[280px]">
              <p className="text-sm text-slate-300">Ticker</p>
              <input
                value={ticker}
                onChange={(e) => setTicker(e.target.value.toUpperCase())}
                className="mt-2 w-full rounded-xl border border-white/10 bg-slate-800 px-4 py-3 text-white outline-none focus:ring-2 focus:ring-cyan-400"
                placeholder="DUOL"
              />

              <div className="mt-4 flex items-center gap-2 flex-wrap">
                <StatusBadge label={status} loading={loading} />
                {companyData?.company_name && (
                  <span className="rounded-full bg-emerald-500/20 text-emerald-300 px-3 py-1 text-xs font-medium">
                    {companyData.company_name}
                  </span>
                )}
              </div>
            </div>
          </div>

          {error && (
            <div className="mt-5 rounded-2xl border border-red-400/30 bg-red-500/10 px-4 py-3 text-red-200">
              {error}
            </div>
          )}
        </section>

        <section className="rounded-3xl border border-white/10 bg-white/10 backdrop-blur-md shadow-xl p-6">
          <h2 className="text-2xl font-semibold mb-4">Actions</h2>

          <div className="grid sm:grid-cols-2 xl:grid-cols-5 gap-3">
            <ActionButton
              label="Run Pipeline"
              description="Fetch and structure company data"
              onClick={runPipeline}
              loading={loading}
            />
            <ActionButton
              label="Build Model"
              description="Create base, upside and downside cases"
              onClick={runModel}
              loading={loading}
            />
            <ActionButton
              label="Build Charts"
              description="Generate revenue and valuation charts"
              onClick={buildCharts}
              loading={loading}
            />
            <ActionButton
              label="Build Reports"
              description="Create memo and shareholder report"
              onClick={buildReports}
              loading={loading}
            />
            <ActionButton
              label="Run Reasoning"
              description="Generate thesis, risks and strategy"
              onClick={runReasoning}
              loading={loading}
            />
            <ActionButton
              label="Boardroom Stress Test"
              description="Score funding readiness and challenge the case"
              onClick={runStressTest}
              loading={loading}
            />
          </div>

          {/* <div className="mt-5 grid sm:grid-cols-3 gap-3">
            <SecondaryButton
              label="Load Company"
              onClick={loadCompany}
              loading={loading}
            />
            <SecondaryButton
              label="Load Model"
              onClick={loadModel}
              loading={loading}
            />
            <SecondaryButton
              label="Load Reasoning"
              onClick={loadReasoning}
              loading={loading}
            />
            <SecondaryButton
              label="Load Stress Test"
              onClick={loadStressTest}
              loading={loading}
            />
          </div> */}
        </section>

        <section className="grid md:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard
            title="Company"
            value={companyData?.company_name || "Not loaded"}
            subtitle={companyData?.ticker || "Load company data"}
          />
          <StatCard
            title="Market Cap"
            value={formatCurrency(companyData?.market_snapshot?.market_cap)}
            subtitle="Current market value"
          />
          <StatCard
            title="Current Price"
            value={formatCurrency(companyData?.market_snapshot?.current_price)}
            subtitle="Latest market price"
          />
          <StatCard
            title="Base 2028 Revenue"
            value={formatCurrency(base2028?.revenue)}
            subtitle="Forward scenario value"
          />
          <StatCard
            title="Readiness Score"
            value={
              stressData?.scorecard?.total_score !== undefined
                ? `${stressData.scorecard.total_score}/100`
                : "Not run"
            }
            subtitle={stressData?.scorecard?.verdict || "Boardroom result"}
          />
        </section>

        <section className="grid md:grid-cols-2 xl:grid-cols-2 gap-4">
          <Panel title="Company Summary">
            <p className="text-slate-200 leading-7">
              {companyData?.brand_summary || "No company data loaded yet."}
            </p>

            <div className="grid md:grid-cols-2 gap-3 mt-5">
              <MiniInfo
                label="Sector"
                value={companyData?.market_snapshot?.sector || "N/A"}
              />
              <MiniInfo
                label="Industry"
                value={companyData?.market_snapshot?.industry || "N/A"}
              />
              <MiniInfo
                label="Business Model"
                value={companyData?.business_model || "N/A"}
              />
              <MiniInfo label="CIK" value={companyData?.cik || "N/A"} />
            </div>
          </Panel>

          <Panel title="Reasoning Output">
            {!reasonData ? (
              <p className="text-slate-300">No reasoning loaded yet.</p>
            ) : (
              <div className="space-y-5">
                <ListBlock
                  title="Investment Thesis"
                  items={reasonData?.reasoning?.investment_thesis}
                />
                <ListBlock title="Risks" items={reasonData?.reasoning?.risks} />
                <ListBlock
                  title="Strategic Options"
                  items={reasonData?.reasoning?.strategic_options}
                />
              </div>
            )}
          </Panel>
        </section>

        <section className="grid md:grid-cols-2 xl:grid-cols-2 gap-4">
          <Panel title="Scenario View">
            {!modelData ? (
              <p className="text-slate-300">No model loaded yet.</p>
            ) : (
              <div className="grid gap-4">
                <ScenarioCard
                  title="Base"
                  revenue={base2028?.revenue}
                  margin={base2028?.operating_margin}
                  valuation={base2028?.implied_valuation}
                />
                <ScenarioCard
                  title="Upside"
                  revenue={upside2028?.revenue}
                  margin={upside2028?.operating_margin}
                  valuation={upside2028?.implied_valuation}
                />
                <ScenarioCard
                  title="Downside"
                  revenue={downside2028?.revenue}
                  margin={downside2028?.operating_margin}
                  valuation={downside2028?.implied_valuation}
                />
              </div>
            )}
          </Panel>

          <Panel title="Open Outputs">
            <div className="grid sm:grid-cols-2 gap-3">
              <LinkButton
                label="Revenue Chart"
                href={`${API_BASE}/chart/revenue/${ticker}`}
              />
              <LinkButton
                label="Valuation Chart"
                href={`${API_BASE}/chart/valuation/${ticker}`}
              />
              <LinkButton
                label="Investment Memo"
                href={`${API_BASE}/report/memo/${ticker}`}
              />
              <LinkButton
                label="Shareholder Report"
                href={`${API_BASE}/report/shareholder/${ticker}`}
              />
            </div>

            <h3 className="text-lg font-semibold mt-6 mb-3">Reasoning Logs</h3>
            <div className="space-y-3 max-h-80 overflow-auto pr-1">
              {reasonData?.logs?.length ? (
                reasonData.logs.map((log, index) => (
                  <div
                    key={index}
                    className="rounded-2xl border border-white/10 bg-slate-900/60 p-3"
                  >
                    <p className="font-semibold text-cyan-300">{log.step}</p>
                    <p className="text-sm text-slate-300 mt-1">{log.detail}</p>
                    <p className="text-xs text-slate-500 mt-2">{log.time}</p>
                  </div>
                ))
              ) : (
                <p className="text-slate-300">No logs loaded yet.</p>
              )}
            </div>
          </Panel>
        </section>
        <section className="rounded-3xl border border-white/10 bg-white/10 backdrop-blur-md shadow-xl p-6">
          <h2 className="text-2xl font-semibold mb-4">Boardroom Stress Test</h2>

          {!stressData ? (
            <p className="text-slate-300">
              No boardroom stress test loaded yet.
            </p>
          ) : (
            <div className="space-y-6">
              <div className="grid md:grid-cols-3 gap-4">
                <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
                  <p className="text-sm text-slate-400">
                    Funding Readiness Score
                  </p>
                  <p className="text-3xl font-bold mt-2">
                    {stressData?.scorecard?.total_score}/100
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
                  <p className="text-sm text-slate-400">Verdict</p>
                  <p className="text-3xl font-bold mt-2 text-cyan-300">
                    {stressData?.scorecard?.verdict}
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
                  <p className="text-sm text-slate-400">Disclaimer</p>
                  <p className="text-sm mt-2 text-slate-200">
                    {stressData?.disclaimer}
                  </p>
                </div>
              </div>

              <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
                <h3 className="text-lg font-semibold text-cyan-300 mb-2">
                  Summary
                </h3>
                <p className="text-slate-200 leading-7">
                  {stressData?.summary}
                </p>
              </div>

              <div className="grid xl:grid-cols-2 gap-6">
                <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
                  <h3 className="text-lg font-semibold text-cyan-300 mb-3">
                    Investment Committee Questions
                  </h3>
                  <ul className="list-disc pl-5 space-y-2 text-slate-200">
                    {stressData?.committee_questions?.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>

                <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
                  <h3 className="text-lg font-semibold text-cyan-300 mb-3">
                    Next Best Actions
                  </h3>
                  <ul className="list-disc pl-5 space-y-2 text-slate-200">
                    {stressData?.next_actions?.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
                <h3 className="text-lg font-semibold text-cyan-300 mb-3">
                  Red Flags
                </h3>

                <div className="space-y-3">
                  {stressData?.red_flags?.map((flag, index) => (
                    <div
                      key={index}
                      className="rounded-2xl border border-red-400/20 bg-red-500/5 p-4"
                    >
                      <p className="font-semibold text-red-300">{flag.issue}</p>
                      <p className="text-sm text-slate-300 mt-2">
                        <span className="font-semibold">Severity:</span>{" "}
                        {flag.severity}
                      </p>
                      <p className="text-sm text-slate-300 mt-1">
                        <span className="font-semibold">Why it matters:</span>{" "}
                        {flag.why_it_matters}
                      </p>
                      <p className="text-sm text-slate-300 mt-1">
                        <span className="font-semibold">Fix:</span> {flag.fix}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </section>
      </div>
      <footer className="py-6 px-4 text-center text-sm text-muted-foreground">
        &copy; 2026 Finance Dashboard. All rights reserved.
        <p>Created by{" Parag Mali"}</p>
      </footer>
    </main>
  );
}

function StatusBadge({ label, loading }) {
  return (
    <span
      className={`rounded-full px-3 py-1 text-xs font-semibold ${
        loading
          ? "bg-yellow-400/20 text-yellow-300"
          : "bg-cyan-400/20 text-cyan-300"
      }`}
    >
      {loading ? "Working..." : label}
    </span>
  );
}

function ActionButton({ label, description, onClick, loading }) {
  return (
    <button
      onClick={onClick}
      disabled={loading}
      className="group rounded-2xl bg-gradient-to-br from-cyan-500 to-blue-600 p-[1px] text-left transition hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed"
    >
      <div className="h-full rounded-2xl bg-slate-900 px-4 py-4">
        <p className="font-semibold text-white">{label}</p>
        <p className="text-sm text-slate-300 mt-1">{description}</p>
      </div>
    </button>
  );
}

function LinkButton({ label, href }) {
  return (
    <a
      href={href}
      target="_blank"
      rel="noreferrer"
      className="rounded-2xl border border-white/10 bg-emerald-500/15 px-4 py-4 font-medium text-emerald-300 transition hover:bg-emerald-500/25"
    >
      {label}
    </a>
  );
}

function StatCard({ title, value, subtitle }) {
  return (
    <div className="rounded-3xl border border-white/10 bg-white/10 backdrop-blur-md p-5 shadow-lg">
      <p className="text-sm text-slate-300">{title}</p>
      <p className="text-2xl font-bold mt-2">{value || "N/A"}</p>
      <p className="text-xs text-slate-400 mt-2">{subtitle || ""}</p>
    </div>
  );
}

function Panel({ title, children }) {
  return (
    <section className="rounded-3xl border border-white/10 bg-white/10 backdrop-blur-md shadow-xl p-6">
      <h2 className="text-2xl font-semibold mb-4">{title}</h2>
      {children}
    </section>
  );
}

function MiniInfo({ label, value }) {
  return (
    <div className="rounded-2xl bg-slate-900/60 border border-white/10 p-4">
      <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
      <p className="mt-2 text-sm text-white">{value}</p>
    </div>
  );
}

function ScenarioCard({ title, revenue, margin, valuation }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
      <h3 className="text-lg font-semibold text-cyan-300">{title}</h3>
      <div className="mt-3 space-y-2 text-sm text-slate-200">
        <p>2028 Revenue: {formatCurrency(revenue)}</p>
        <p>2028 Operating Margin: {formatPercent(margin)}</p>
        <p>2028 Implied Valuation: {formatCurrency(valuation)}</p>
      </div>
    </div>
  );
}

function ListBlock({ title, items }) {
  return (
    <div>
      <h3 className="font-semibold text-cyan-300 mb-2">{title}</h3>
      <ul className="list-disc pl-5 space-y-2 text-slate-200">
        {items?.length ? (
          items.map((item, index) => <li key={index}>{item}</li>)
        ) : (
          <li>No data yet.</li>
        )}
      </ul>
    </div>
  );
}

function formatCurrency(value) {
  if (value === null || value === undefined) return "N/A";

  const num = Number(value);

  if (num >= 1_000_000_000) {
    return `$${(num / 1_000_000_000).toFixed(2)}B`;
  }

  if (num >= 1_000_000) {
    return `$${(num / 1_000_000).toFixed(2)}M`;
  }

  return `$${num.toFixed(2)}`;
}

function formatPercent(value) {
  if (value === null || value === undefined) return "N/A";
  return `${(Number(value) * 100).toFixed(1)}%`;
}
