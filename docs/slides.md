# AACUW presentation notes

Anay Arya and Tim Fong. The [Canva presentation](https://canva.link/mjgvbha46o78u14) has 11 main slides and three appendix slides.

## 1. What can AI disclosures tell us about stock returns?

The AI Narrative Reality Gap project pairs a stock-return forecasting study with an interactive tool for reviewing AI deployment claims in SEC filings.

## 2. Research question

Can details in annual-report AI disclosures improve forecasts beyond counting AI mentions? The target is each stock's return relative to SPY over roughly three months. SPY is a fund that tracks the S&P 500. The hypothesis was that descriptions of concrete actions might carry more information than mention frequency alone.

## 3. Raw and processed data

A 10-K is a company's annual SEC filing. Python cleaned the filing HTML and removed repeated passages. pandas aligned trading dates, NumPy fit the regressions, and Matplotlib plotted the results. The data came from SEC EDGAR and Yahoo Finance adjusted closes.

| Field | Microsoft example |
|---|---|
| Form and filing date | 10-K, July 30, 2025 |
| Accession and document | `0000950170-25-100235`, `msft-20250630.htm` |
| Distinct AI passages | 89 |
| Action-and-detail matches | 3 |
| Observed return relative to SPY | −7.38 percentage points |

## 4. Median AI passages rose from 7 to 22

The sample covers 20 companies and 80 filings from 2022 to 2025. Median AI passages per filing were 7, 7.5, 12, and 22 in those years. Of 2,066 AI passages, 79 (about 3.8%) met both the action and detail checks. [Exploratory chart](../results/eda.png)

## 5. Investigation methodology

| Forecast | Inputs |
|---|---|
| Historical mean | Average return relative to SPY in the training set |
| Keyword regression | AI passages per 10,000 words |
| Expanded disclosure regression | Passage density, disclosure gap, and whether any AI passages appeared |

The disclosure gap is the share of AI passages that failed the action-and-detail rule. If two of ten pass, the gap is 80%. The study fit on 59 earlier filings and tested on 20 filings from 2025. It excluded one earlier filing whose return window overlapped the test period. Each return window starts at the first shared trading close strictly after filing and spans 63 close-to-close intervals.

## 6. More disclosure detail did not improve forecasts

| Forecast | Mean absolute error |
|---|---:|
| Historical mean | **7.67 percentage points** |
| Keyword regression | 9.13 percentage points |
| Expanded disclosure regression | 9.70 percentage points |

Mean absolute error is the average size of the forecast miss. Lower is better. Using unrounded values, the expanded forecast's error was 0.56 percentage points higher than the keyword forecast's. [Holdout chart](../results/holdout.png)

## 7. Error analysis

The Spearman rank correlation was approximately −0.15 across the 20 test filings. Filings with larger disclosure gaps tended to rank slightly lower on returns relative to SPY. A Microsoft passage about competitors matched the rule because it contained words such as “integrated” and “products.” The example shows why the identity of the actor matters when reading a filing. [Gap-versus-return scatterplot](../results/gap_returns.png)

## 8. Product demo sequence

1. Mark a competitor passage **Other**.
2. Switch to NVIDIA and mark a reported AI launch **Deployment**.
3. Show **Ranked by your labels**. After one example of each label, the browser uses word frequencies to reorder unread passages.
4. Export the reviewed labels, passages, and SEC links as JSON.

The workflow was tested. Ranking accuracy still needs an independent test. [Filing explorer](../results/explorer.html)

## 9. Conclusion

Disclosure features did not improve forecasts in this pilot. The test covers 20 filings from one year. Filing language measures what companies report, and earnings and industry moves can also drive returns.

## 10. Next steps

Define reported deployment and have multiple reviewers label the same sample. On unseen companies, compare how many useful passages each method puts near the top of the queue. Verify selected reports against dated independent evidence, then repeat the finance study on additional holdout periods.

## 11. Sources and GitHub

- [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- [Microsoft's 2025 10-K, accession 0000950170-25-100235](https://www.sec.gov/Archives/edgar/data/789019/000095017025100235/msft-20250630.htm)
- [Yahoo Finance historical prices](https://finance.yahoo.com/quote/SPY/history/)
- [Project repository](https://github.com/aryaanay/ai-narrative-reality-gap) and [research paper](paper.md)

## 12. Appendix A: From filings to features

The sample contains 80 annual SEC filings from 20 U.S. companies, filed from 2022 to 2025. Python removed markup and selected tables and hidden blocks, normalized whitespace, and deduplicated passages within each report.

A passage counted as an action-and-detail match when it met all three checks:

1. Mentions AI, artificial intelligence, machine learning, or a related term.
2. Uses a completed-action word such as “launched” or “deployed.”
3. Includes a detail such as a product term, dollar amount, or percentage.

79 of 2,066 AI passages met all three checks.

## 13. Appendix B: Return and error arithmetic

Start at the first shared trading close after filing and measure the stock and SPY over the same 63 close-to-close intervals. Subtract SPY's return from the stock's return.

| Microsoft worked example | Percentage points relative to SPY |
|---|---:|
| Observed return | −7.38 |
| Illustrative forecast | +2.00 |
| Absolute miss | 9.38 |

The absolute miss is the size of the difference between +2.00 and −7.38. The study averages such misses across the 20 test filings to calculate mean absolute error.

## 14. Appendix C: What the two models learn

**Finance forecasts.** Fit on 59 earlier filings and test on 20 filings from 2025. Exclude the earlier filing with an overlapping return window. The keyword model uses AI passages per 10,000 words. The expanded model adds the disclosure gap and whether any AI passages appeared.

**Browser review queue.** With both labels present, the queue compares smoothed word frequencies and reorders unread passages. The export keeps the reviewer label, passage, and SEC link. A follow-up test could compare the number of relevant passages in the first ten results for each ranking method.
