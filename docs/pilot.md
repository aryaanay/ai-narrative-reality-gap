# AACUW filing pilot

Can details in corporate AI disclosures improve forecasts of 63-session stock returns relative to SPY? The pilot uses a fixed list of 20 large U.S. issuers and their 10-Ks filed from 2022 through 2025. The fixed list makes the experiment reproducible and limits what we can infer about other firms.

## Run the study

Use Python 3.13. Install dependencies with `python -m pip install -r requirements.txt`. To download fresh data, set `SEC_USER_AGENT` to your name and contact email, then run `python -m src.study` from the repository root. For a run from the processed snapshot, use `python -m src.study --cached-panel`.

Open `results/explorer.html` in a browser. Expand any ticker and filing year to see the text behind its counts and a link to EDGAR.

The deployment review queue starts with rule matches. Mark passages describing a reported AI deployment or shipped AI product as deployments. Mark risks, plans, and competitor references as other. Once both classes have examples, the browser uses smoothed word frequencies to prioritize unread passages. Labels stay in browser storage when supported and can be exported as JSON with quotes and SEC links. The queue ranks passages for review. It has no independent accuracy estimate.

## Raw and processed data

- [SEC EDGAR submissions and filing archives](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) supply filing metadata and inline XBRL HTML. The program saves accession numbers, filing dates, document links, and source hashes.
- [Yahoo Finance historical data](https://finance.yahoo.com/quote/SPY/history/) supplies adjusted daily closes through its chart endpoint. Raw price data stays in the local cache.
- Python removes markup and selected non-prose blocks, normalizes whitespace, filters for AI-related terms, and deduplicates matching passages within each filing. pandas joins adjusted closes by trading date and produces a filing-level CSV and a passage-level CSV.

The action-and-detail rule requires a completed-action verb, such as “deployed,” together with a product or usage term or a numeric detail. Its complement among AI passages is the measured disclosure gap. The rule can miss genuine deployment or match details that refer to something else. A filing without an AI passage has no gap value, and the regression carries a separate indicator for whether it has passages.

## Evaluation

The outcome subtracts SPY’s cumulative return from the company’s cumulative adjusted-close return over 63 intervals starting at the first trading close strictly after filing. This conservative entry convention also covers filings released after market close. The keyword baseline uses distinct AI passages per 10,000 words. The evidence regression adds the disclosure gap and the indicator for whether any passages were present. Both use ordinary least squares. The historical mean predicts the same training-set average for every filing.

The 2025 holdout is excluded from training. Any pre-2025 observation whose outcome window runs into the holdout is also excluded. Compare mean absolute errors in percentage points. The study measures predictive performance in one historical window. It cannot establish causation, confirm AI spending, or determine whether a company misled investors. Future work could add blinded passage labels, an independently sourced implementation dataset, a larger point-in-time sample, and more holdout years.
