# Do AI disclosures improve stock-return forecasts?

*AACUW Fall Projects | Research report and product case study*

## Abstract

This study tests whether the language companies use to describe AI helps forecast stock returns relative to SPY. The sample contains 80 annual filings from 20 large U.S. companies, with filing dates from 2022 through 2025. A text pipeline extracted 2,066 distinct AI passages within filings and flagged 79 that contained both an action verb and a detail. On the 20-filing 2025 holdout, the historical-mean forecast had a mean absolute error of 7.67 percentage points. The keyword baseline had an error of 9.13, and the model with additional disclosure features had an error of 9.70. The added features therefore did not improve forecasts in this sample. Inspection of a false positive motivated a separate product, an interactive SEC filing review queue that learns from the reader’s labels and exports cited evidence.

## 1. Research question and motivation

The shared topic, submitted under **Other**, is corporate AI disclosures and financial-market performance. The specific question is whether an action-and-detail measure adds value beyond the frequency of AI mentions when forecasting 63-trading-session stock returns relative to SPY.

The working hypothesis was that concrete statements about products or deployments might carry more information than generic AI mentions. The study operationalizes this distinction using public filing language. Evidence of independent deployment, spending, or intent would require other sources. The product asks a narrower document question: can a reviewer use examples to prioritize passages where a company reports shipping an AI product or putting AI into use?

## 2. Sources, sample, and unit of analysis

| Input | Raw format | Role |
|---|---|---|
| SEC submissions and historical submission pages | JSON with form types, filing dates, accession numbers, and document names | Identify original 10-Ks filed in 2022 through 2025 |
| SEC filing archive | Inline XBRL HTML with prose, markup, tables, and structured facts | Extract AI passages and retain their filing references |
| Yahoo Finance chart responses | JSON with timestamps and adjusted daily closes | Calculate each stock’s return and SPY’s return over matching dates |

The sample is a fixed list of 20 issuers: AAPL, MSFT, NVDA, AMD, GOOG, META, AMZN, IBM, ORCL, CRM, ADBE, INTU, JPM, BAC, WMT, TGT, KO, PEP, HD, and UPS. This is a convenience sample with coverage across several industries. The unit of analysis is one 10-K per issuer per **filing year**, which can differ from its fiscal year. The processed panel contains 20 rows per year. A separate table preserves the filing accession and normalized text for each extracted passage.

## 3. Data engineering and quality checks

1. Use each issuer’s SEC CIK to retrieve submissions, including archived pages that cover the study period. Keep original 10-K entries and record each source URL, accession number, and SHA-256 hash.
2. Remove markup and selected non-prose blocks using Python. Normalize whitespace, split text into candidate passages, and retain passages between 45 and 1,800 characters that match an AI term. Deduplicate case-insensitively within the filing.
3. Convert price timestamps to U.S. Eastern trading dates and align each security’s adjusted closes with SPY using pandas. Require a complete forward window.
4. Save the analytical panel, passage table, holdout predictions, and annual summaries as CSV. Use NumPy for ordinary least squares and Matplotlib for charts.

The collection checks the expected panel size, checks for duplicate issuer-years, and confirms that outcome entry dates follow filing dates. The parser test covers hidden content, duplicates, and positive and negative pattern matches. For example, Microsoft’s July 30, 2025 filing (accession `0000950170-25-100235`) becomes one panel row with 89 AI passages, three rule matches, and a forward return 7.38 percentage points below SPY.

## 4. Exploratory analysis

| Filing year | Filings | Filings with AI passages | Median passages | Total passages | Action-and-detail matches |
|---|---:|---:|---:|---:|---:|
| 2022 | 20 | 15 | 7 | 211 | 2 |
| 2023 | 20 | 15 | 7.5 | 328 | 8 |
| 2024 | 20 | 20 | 12 | 660 | 35 |
| 2025 | 20 | 20 | 22 | 867 | 34 |

The median more than tripled, and mentions appeared in every sampled filing by 2024. Only 3.8% of extracted passages matched both rule components across all years. This made the disclosure measure sensitive to a small number of matches. The histogram shows the variation in passage counts across filings, motivating a length-normalized keyword baseline.

![Annual median AI passage counts and the distribution across filings](../results/eda.png)

## 5. Features, outcome, and evaluation

**Keyword density.** Count distinct passages matching terms such as AI, artificial intelligence, or machine learning and normalize per 10,000 cleaned words.

**Disclosure features.** Flag a passage when it contains a completed-action word, such as “deployed” or “introduced,” plus a detail, such as a product term, dollar amount, or percentage. The disclosure gap is the share of matched AI passages that lack this combination. A filing with no passages has an undefined gap. The regression fills that value with zero and carries a separate indicator for whether AI passages exist.

**Outcome.** Start at the first shared trading close strictly after the filing date. Take 63 close-to-close intervals and subtract SPY’s cumulative adjusted-close return from the company’s cumulative adjusted-close return over the same dates. This approach accommodates filings released after the market close and yields a benchmark-relative return in percentage points.

**Forecasts.** Compare a constant historical mean, a regression using keyword density, and a regression adding the disclosure gap and the presence indicator. Train on 59 pre-2025 filings with outcomes available before the earliest 2025 test filing. One pre-2025 filing was excluded because its forward window overlapped the holdout. Evaluate on all 20 filings from 2025 using mean absolute error (MAE), reported in percentage points. Spearman rank correlation provides a descriptive check of the gap and outcome in the holdout.

## 6. Results and interpretation

| Forecast | 2025 MAE | Difference from historical mean |
|---|---:|---:|
| Historical mean | 7.67 pp | +0.00 pp |
| Keyword baseline | 9.13 pp | +1.46 pp |
| Disclosure features | 9.70 pp | +2.02 pp |

Differences use unrounded values. Adding disclosure features increased error by about 0.56 percentage points relative to the keyword baseline. The gap had a Spearman correlation of approximately −0.15 with subsequent returns in the 2025 sample. These are descriptive estimates from one test year, with no statistical significance claim.

![Holdout MAE comparison](../results/holdout.png)

![Filing-level disclosure gap and subsequent benchmark-relative returns in 2025](../results/gap_returns.png)

The rule can pick up words that describe a competitor or a hypothetical action. Microsoft’s 2025 filing contains a passage about competitors distributing open-source software and using AI models. It met the original action-and-detail rule because words such as “integrated” and “products” appeared in the passage. The surrounding sentence places the activity with competitors. This example explains why a textual match is too weak to treat as a verified deployment. It does not establish how much misclassification contributed to the forecast errors.

## 7. Product and verification

The [AI deployment review queue](../results/explorer.html) turns that error into a review task. Readers mark a company-reported deployment or shipped AI product as **Deployment**. Plans, risks, and competitor descriptions go under **Other**. The queue starts with original rule matches. Once both classes have examples, the browser compares smoothed word frequencies between the two groups and uses the resulting scores to sort unread passages for the selected company. Labels can carry across company queues. The JSON export includes the issuer, filing-linked identifier, original passage, SEC URL, and judgment.

The product runs locally with no account or API key. Browser checks exercised labeling, ranking activation, persistence after reload, evidence export, and opening the filing list at desktop and phone widths. The tests verify product behavior. Ranking accuracy and reviewer time savings still need an independent evaluation.

## 8. Limitations and alternatives

- **Coverage.** Twenty selected firms and one holdout year limit generalization. The sample does not use historical index membership or a delisting-complete universe.
- **Measurement.** HTML parsing and keyword selection can omit disclosures, retain boilerplate, or conflate risk language with company action. Both presence and count reflect disclosures, which vary by industry and reporting style.
- **Market attribution.** Relative returns can reflect earnings, sector moves, and macroeconomic developments. Subtracting SPY does not isolate the effect of AI disclosures or adjust for every risk factor.
- **Evaluation.** The study compares three simple forecasts on a small holdout. It does not quantify sampling uncertainty or test stability across additional years.
- **Product.** The review model can learn from very few examples, so its ordering may be unstable and reflect an individual reviewer’s judgment. A reported deployment can still require external verification.

## 9. Conclusion and next steps

In this sample, the historical mean forecast beat the keyword and disclosure models. The test does not rule out forecast value from better evidence or other samples. The product provides a way to build that evidence by turning reviewer judgments into an exportable set of cited claims.

The next study should label passages using a written rubric and multiple reviewers, then hold out entire companies or later years. Measure precision among the first passages surfaced, compare the learned queue with the original rule, and record review time. For a later finance study, verify selected disclosures against dated product launches or partner announcements, expand the issuer universe, and repeat the return comparison across multiple chronological holdouts.

## 10. Sources and reproducibility

- U.S. Securities and Exchange Commission. [EDGAR Application Programming Interfaces (APIs)](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), last reviewed or updated April 8, 2025.
- U.S. Securities and Exchange Commission. [Accessing EDGAR Data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data), March 23, 2021.
- Microsoft Corporation. [Form 10-K, accession 0000950170-25-100235](https://www.sec.gov/Archives/edgar/data/950170/000095017025100235/0000950170-25-100235-index.htm), filed July 30, 2025.
- Yahoo Finance. Adjusted daily closes retrieved through the chart endpoint. [SPY Historical Prices & Data](https://finance.yahoo.com/quote/SPY/history/?ltr=1), accessed December 28, 2026. Live reference page for the series, with no claim about the original retrieval date or raw snapshot.
- Project artifacts at public commit [`b3028d094a92`](https://github.com/aryaanay/ai-narrative-reality-gap/commit/b3028d094a924a36f12c2067b2ae3059f847e650). [Filing panel](https://github.com/aryaanay/ai-narrative-reality-gap/blob/b3028d094a924a36f12c2067b2ae3059f847e650/results/filings.csv), [passages](https://github.com/aryaanay/ai-narrative-reality-gap/blob/b3028d094a924a36f12c2067b2ae3059f847e650/results/evidence.csv), [annual EDA](https://github.com/aryaanay/ai-narrative-reality-gap/blob/b3028d094a924a36f12c2067b2ae3059f847e650/results/eda.csv), [holdout predictions](https://github.com/aryaanay/ai-narrative-reality-gap/blob/b3028d094a924a36f12c2067b2ae3059f847e650/results/holdout.csv), [metrics](https://github.com/aryaanay/ai-narrative-reality-gap/blob/b3028d094a924a36f12c2067b2ae3059f847e650/results/summary.json), [study code](https://github.com/aryaanay/ai-narrative-reality-gap/blob/b3028d094a924a36f12c2067b2ae3059f847e650/src/study.py), [review code](https://github.com/aryaanay/ai-narrative-reality-gap/blob/b3028d094a924a36f12c2067b2ae3059f847e650/src/review.js).

See the [run instructions](pilot.md) to regenerate results using the processed snapshot or source downloads. Demo instructions and chart cues are in the [presentation copy](slides.md).
