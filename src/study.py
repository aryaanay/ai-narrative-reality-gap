"""Download, clean, and evaluate the AACUW filing pilot."""
import hashlib
from html import escape, unescape
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time
from urllib.request import Request, urlopen

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
OUT = ROOT / "results"
FIRMS = dict(AAPL=320193, MSFT=789019, NVDA=1045810, AMD=2488,
             GOOG=1652044, META=1326801, AMZN=1018724, IBM=51143,
             ORCL=1341439, CRM=1108524, ADBE=796343, INTU=896878,
             JPM=19617, BAC=70858, WMT=104169, TGT=27419,
             KO=21344, PEP=77476, HD=354950, UPS=1090727)
AI = re.compile(r"\b(?:AI|artificial intelligence|machine learning|large language models?|generative AI)\b", re.I)
ACTION = re.compile(r"\b(?:launched|released|deployed|implemented|introduced|integrated|acquired|invested|rolled out)\b", re.I)
DETAIL = re.compile(r"\$\s?\d|\d\s?%|\b(?:customers|users|platform|product|service|application|software|tool|model|assistant)s?\b", re.I)


def fetch(url, name):
    path = RAW / name
    if not path.exists():
        agent = os.environ.get("SEC_USER_AGENT") if ".sec.gov/" in url else "Mozilla/5.0"
        if not agent:
            raise ValueError("Set SEC_USER_AGENT to a name and contact email for SEC requests.")
        time.sleep(0.25)
        with urlopen(Request(url, headers={"User-Agent": agent}), timeout=30) as response:
            data = response.read(24_000_001)
        if not data or len(data) > 24_000_000:
            raise ValueError(f"Unexpected response size for {name}")
        path.write_bytes(data)
    return path.read_bytes()


def prices(ticker):
    start = int(datetime(2022, 1, 1, tzinfo=timezone.utc).timestamp())
    end = int(datetime(2026, 7, 1, tzinfo=timezone.utc).timestamp())
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?period1={start}&period2={end}&interval=1d"
    result = json.loads(fetch(url, f"{ticker}-prices-to-202606.json"))["chart"]["result"][0]
    dates = pd.to_datetime(result["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    return pd.Series(result["indicators"]["adjclose"][0]["adjclose"], index=dates, dtype=float).dropna()


def passages(raw):
    html = raw.decode("utf-8", errors="replace")
    html = re.sub(r"<(ix:hidden|script|style|table)\b[^>]*>.*?</\1\s*>", " ", html, flags=re.I | re.S)
    html = re.sub(r"</(?:p|div|li|h[1-6])\s*>|<br\s*/?>", "\n", html, flags=re.I)
    clean = unescape(re.sub(r"<[^>]*>", "", html))
    words = len(re.findall(r"\b\w+\b", clean))
    seen = set()
    for line in clean.splitlines():
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", " ".join(line.split())):
            key = sentence.casefold()
            if 45 <= len(sentence) <= 1800 and AI.search(sentence) and key not in seen:
                seen.add(key)
                yield sentence, bool(ACTION.search(sentence) and DETAIL.search(sentence)), words


def collect():
    market = prices("SPY")
    rows, evidence = [], []
    for ticker, cik in FIRMS.items():
        print(ticker, flush=True)
        stock = prices(ticker)
        joined = pd.concat([stock, market], axis=1, join="inner")
        sec = json.loads(fetch(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", f"{ticker}-submissions.json"))
        filings = pd.DataFrame(sec["filings"]["recent"])
        for archive in sec["filings"]["files"]:
            if archive["filingTo"] >= "2022-01-01" and archive["filingFrom"] <= "2025-12-31":
                name = archive["name"]
                if not re.fullmatch(r"CIK\d{10}-submissions-\d+\.json", name):
                    raise ValueError("Unexpected SEC archive name")
                historical = json.loads(fetch(f"https://data.sec.gov/submissions/{name}", name))
                filings = pd.concat([filings, pd.DataFrame(historical)], ignore_index=True)
        filings = filings[(filings.form == "10-K") & filings.filingDate.str[:4].isin(["2022", "2023", "2024", "2025"])]
        for rec in filings.itertuples():
            accession = rec.accessionNumber.replace("-", "")
            if not re.fullmatch(r"\d{18}", accession) or not re.fullmatch(r"[\w.-]+\.html?", rec.primaryDocument):
                raise ValueError("Unexpected SEC accession or document name")
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{rec.primaryDocument}"
            raw = fetch(url, f"{accession}.html")
            hits = list(passages(raw))
            day = pd.Timestamp(rec.filingDate)
            forward = joined.loc[joined.index > day].iloc[:64]
            if len(forward) != 64:
                raise ValueError(f"Missing 63-session forward window for {ticker} {day}")
            change = forward.iloc[-1] / forward.iloc[0] - 1
            count = len(hits)
            backing = sum(flag for _, flag, _ in hits)
            rows.append(dict(ticker=ticker, cik=cik, filed=rec.filingDate,
                             year=day.year, accession=rec.accessionNumber, url=url,
                             sha256=hashlib.sha256(raw).hexdigest(),
                             ai_passages=count, backed=backing,
                             density=count * 10000 / hits[0][2] if hits else 0,
                             gap=(count-backing)/count if count else np.nan,
                             entry=str(forward.index[0].date()), exit=str(forward.index[-1].date()),
                             excess_return=float(change.iloc[0]-change.iloc[1])))
            evidence.extend(dict(accession=rec.accessionNumber, text=s, backed=flag) for s, flag, _ in hits)
    panel = pd.DataFrame(rows).sort_values(["filed", "ticker"])
    assert len(panel) == len(FIRMS)*4 and not panel.duplicated(["ticker","year"]).any()
    assert (panel.entry > panel.filed).all() and panel.excess_return.notna().all()
    panel.to_csv(OUT / "filings.csv", index=False)
    pd.DataFrame(evidence).to_csv(OUT / "evidence.csv", index=False)


def analyze():
    panel = pd.read_csv(OUT / "filings.csv")
    # Exclude late training labels that would still be unknown at the first test filing.
    first_test = panel.loc[panel.year == 2025, "filed"].min()
    train = panel[(panel.year < 2025) & (panel.exit < first_test)]
    test = panel[panel.year == 2025].copy()
    metrics = {}
    for label, features in {"Historical mean": [], "Keyword baseline": ["density"],
                            "Evidence model": ["density", "gap", "has_mentions"]}.items():
        def design(frame):
            frame = frame.assign(has_mentions=frame.ai_passages.gt(0).astype(int))
            return np.column_stack([np.ones(len(frame)), frame[features].fillna(0)])
        coef = np.linalg.lstsq(design(train), train.excess_return, rcond=None)[0]
        prediction = design(test) @ coef
        test[label] = prediction
        metrics[label] = float(np.mean(np.abs(test.excess_return-prediction))*100)
    yearly = panel.groupby("year").agg(filings=("ticker","size"), median_passages=("ai_passages","median"),
                                       any_mentions=("ai_passages",lambda x: int(x.gt(0).sum())), backed=("backed","sum"),
                                       passages=("ai_passages","sum"))
    yearly.to_csv(OUT / "eda.csv")
    test.to_csv(OUT / "holdout.csv", index=False)
    summary = dict(filings=len(panel), firms=panel.ticker.nunique(), passages=int(panel.ai_passages.sum()),
                   backed=int(panel.backed.sum()), train=len(train), test=len(test), mae_pp=metrics,
                   test_gap_observed=int(test.gap.notna().sum()))
    observed = test.dropna(subset=["gap"])
    summary["test_gap_return_spearman"] = float(observed.gap.rank().corr(observed.excess_return.rank()))
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].bar(yearly.index, yearly.median_passages, color="#216b75")
    axes[0].set(xticks=yearly.index, title="Median AI passages per filing", xlabel="Filing year")
    axes[1].hist(panel.ai_passages, bins=15, color="#6958a8")
    axes[1].set(title="AI mentions vary by filing", xlabel="Distinct AI passages", ylabel="Filings")
    fig.tight_layout()
    fig.savefig(OUT / "eda.png", dpi=170)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(list(metrics), list(metrics.values()), color=["#64748b","#216b75","#6958a8"])
    ax.bar_label(bars, fmt="%.2f", padding=4)
    ax.set(title="2025 holdout: lower error is better", ylabel="Mean absolute error (percentage points)", ylim=(0,max(metrics.values())*1.2))
    fig.tight_layout()
    fig.savefig(OUT / "holdout.png", dpi=170)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.scatter(observed.gap * 100, observed.excess_return * 100, color="#216b75", alpha=.75)
    ax.axhline(0, color="#64748b", lw=1)
    ax.set(title="Disclosure gap and subsequent returns in 2025",
           xlabel="AI passages without an action and detail match (%)",
           ylabel="63-session return relative to SPY (pp)")
    fig.tight_layout()
    fig.savefig(OUT / "gap_returns.png", dpi=170)
    plt.close(fig)
    evidence = pd.read_csv(OUT / "evidence.csv", keep_default_na=False)
    sections = []
    for ticker, filings in panel.groupby("ticker"):
        cards = []
        for row in filings.sort_values("year", ascending=False).itertuples():
            excerpts = evidence[evidence.accession == row.accession]
            items = "".join(
                f'<li data-index="{idx}" data-flagged="{int(item.backed)}">'
                f"<b>{'Action and detail' if item.backed else 'Other AI mention'}</b> "
                f"<span>{escape(item.text)}</span></li>" for idx, item in enumerate(excerpts.itertuples())
            )
            cards.append(f'<details data-accession="{row.accession}" data-ticker="{ticker}">'
                         f'<summary>{row.year} filing | {row.ai_passages} passages | '
                         f'{row.backed} action and detail matches</summary><p>'
                         f'<a href="{escape(row.url, quote=True)}">Read the SEC filing</a>. '
                         f'63-session return relative to SPY: {row.excess_return:+.1%}.</p>'
                         f'<ul>{items}</ul></details>')
        sections.append(f'<details><summary><strong>{ticker}</strong></summary>{"".join(cards)}</details>')
    (OUT / "explorer.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        '<title>AI filing explorer</title><style>body{font:17px/1.6 system-ui;max-width:850px;'
        'margin:3rem auto;padding:0 1rem;color:#16252b}details{padding:.4rem .65rem;border-bottom:1px solid #ccd7da}'
        'summary{cursor:pointer}li{margin:.5rem 0}img{max-width:100%;height:auto}a{color:#145965}'
        'button,select{font:inherit;padding:.35rem .6rem;margin:.2rem;border:1px solid #637e81;border-radius:.3rem}'
        'button:not(:disabled){cursor:pointer;background:#eaf5f4;color:#16252b}'
        'button:focus-visible,select:focus-visible{outline:3px solid #216b75;outline-offset:2px}'
        '#review-text{margin:1rem 0;padding:1rem;background:#edf4f4;overflow-wrap:anywhere}'
        '</style><main><h1>AI deployment review</h1>'
        '<p>Build a sourced list of AI deployments reported in SEC filings. Mark a passage as a deployment '
        'when the company describes putting AI into use or shipping an AI product. Mark plans, risks, and competitor references as other.</p>'
        '<label for="review-ticker">Company</label> <select id="review-ticker"></select>'
        '<p id="review-status" role="status"></p><blockquote id="review-text"></blockquote>'
        '<p><a id="review-source" hidden>Open the SEC filing</a></p>'
        '<button id="review-yes">Mark deployment</button><button id="review-no">Mark other</button>'
        '<button id="review-skip">Skip</button><button id="review-revisit">Revisit skipped</button>'
        '<button id="review-export">Export reviewed passages</button><p id="review-storage" role="status"></p>'
        '<h2>Browse the filings</h2><p>Open a ticker and filing year to see the original passages. '
        'The action and detail tag comes from a text rule and represents a disclosure signal.</p>'
        + "".join(sections) + '<h2>Study results</h2><img src="eda.png" alt="AI passage trends and distribution">'
        '<img src="holdout.png" alt="Holdout prediction error for three models"></main><script>'
        + (Path(__file__).with_name("review.js")).read_text(encoding="utf-8") + "</script></html>",
        encoding="utf-8")


if __name__ == "__main__":
    import sys
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    if "--cached-panel" not in sys.argv:
        collect()
    analyze()
