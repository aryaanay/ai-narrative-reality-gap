# AACUW presentation copy

## 1. Does what companies say about AI tell us anything about their stock returns?

- Shared topic (**Other**) | Corporate AI disclosures and financial-market performance.
- My question | Do details in annual-report AI disclosures improve forecasts of 63-trading-session stock returns relative to SPY, compared with counting AI mentions?
- Hypothesis | A filing that describes concrete actions could carry more information than one that mentions AI frequently.

## 2. From SEC filings to one row per company and year

- **Raw data.** SEC submission JSON lists dates and accession numbers. Each 10-K is inline XBRL HTML with text, tags, and tables. Yahoo Finance’s chart response supplies dates and daily adjusted closes for stocks and SPY.
- **Cleaning.** Python removed markup and selected tables and hidden blocks, normalized whitespace, and deduplicated AI passages. pandas aligned stock and SPY prices by trading day. NumPy fit the regressions and Matplotlib made the charts.
- **Processed data.** 80 filings from 20 large U.S. companies, filed from 2022 through 2025. The filing table stores identifiers, counts, scores, and the return outcome. A second table links each of 2,066 AI passages to its filing.
- **Show this example.** Microsoft’s July 30, 2025 10-K had accession 0000950170-25-100235. The cleaned row has 89 AI passages, 3 action-and-detail matches, and a subsequent return 7.38 percentage points below SPY.

## 3. AI mentions became much more common

- Median AI passages per filing rose from 7 in 2022 to 22 in 2025.
- Fifteen of the 20 companies had an AI passage in 2022. All 20 did in 2025.
- Only 79 of 2,066 passages matched both the action and detail rules. That made the score sensitive to how the rule was written.
- **Show** `results/eda.png`.

## 4. How I tested the idea

- The text rule looked for a completed-action word such as “deployed” and a detail such as a product term or a percentage. The disclosure gap is the share of AI passages without both.
- I compared three forecasts: the historical average, a regression with AI passage density, and a regression that also used the disclosure gap and an indicator for any AI passages.
- I fit the models on 59 eligible filings from 2022 through 2024. One earlier filing was excluded because its return window overlapped the 2025 test period. I tested on 20 filings from 2025.
- The outcome starts at the first trading close strictly after each filing and measures 63 close-to-close intervals. I subtract SPY’s return over the same dates.

## 5. The historical average had the lowest error

| Forecast | Average absolute error |
|---|---:|
| Historical average | 7.67 percentage points |
| AI keyword baseline | 9.13 percentage points |
| AI disclosure model | 9.70 percentage points |

- Adding the disclosure features increased error by about 0.56 percentage points versus the keyword baseline.
- The rank correlation between the disclosure gap and subsequent returns was about −0.15 in the 2025 sample.
- **Show** `results/holdout.png` as the main chart. Use `results/gap_returns.png` to show the underlying observations.

## 6. What I can conclude

- In this sample, the filing text features did not improve three-month return forecasts.
- The rule sometimes picks up language about competitors, or flags a generic word such as “integrated” even when the sentence gives little information about deployment. The score measures wording. The study cannot verify private spending, prove deceptive intent, or establish what caused the returns.
- With 20 test filings and one test year, the result is specific to this pilot.

## 7. What I would do next

- Label a sample of passages by hand and test how often the rule correctly identifies a concrete action by the company.
- Verify selected claims against dated product launches, confirmed deployments, or partner announcements.
- Expand the sample with historical membership records and repeat the evaluation across several test years.

## 8. Demo and GitHub

- Open `results/explorer.html` to show the AI deployment review queue. Mark a risk or competitor passage as **Other**, then switch to NVIDIA and mark a passage describing a shipped AI product as **Deployment**. Use **Skip** to find an example if needed.
- Point to “Ranked by your labels.” The browser learns which words distinguish your two sets of examples and uses them to rank unread passages. Export the reviewed passages to show the new dataset with labels, quotes, and SEC links.
- The review queue answers a document research question. The historical average still had the lowest stock forecast error. The review ranker has no measured accuracy yet.
- [GitHub repository](https://github.com/aryaanay/ai-narrative-reality-gap)
