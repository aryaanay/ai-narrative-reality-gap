# AI Narrative Reality Gap

An AACUW project about what public companies say they have shipped or put into use with AI. It includes a review tool that learns from your labels and a separate study of whether filing language adds information about future stock returns.

## Try the deployment review tool

Download the repository using **Code > Download ZIP**, extract it, and open [`results/explorer.html`](results/explorer.html) in a browser. The demo runs locally with no install or API key.

1. Read a passage and open its linked SEC filing for context.
2. Mark it **Deployment** if the company describes shipping an AI product or putting AI into use. Mark plans, risks, and competitor mentions **Other**.
3. After you give it one example of each, a word-frequency model learns from your labels and ranks the unread passages.
4. Export the reviewed passages as JSON with your labels, the source quotes, and SEC links.

The ranking model has no independent accuracy estimate. The labels describe what the company reports, and outside evidence would be needed to verify implementation.

## Did the disclosures help forecast returns?

We used 80 annual filings from 20 U.S. companies, filed from 2022 through 2025, and extracted 2,066 distinct AI passages within filings. We used 59 eligible earlier filings to train the forecasts and evaluated them on 20 filings from 2025. The target was the 63-trading-session return relative to SPY.

| Forecast | Mean absolute error |
|---|---:|
| Historical average | **7.67 percentage points** |
| AI keyword baseline | 9.13 percentage points |
| AI disclosure features | 9.70 percentage points |

The filing features did not improve forecasts in this holdout. The browser ranker is a separate tool for deciding which filing passages to read first.

![Mean absolute error for the three forecasts in the 2025 holdout](results/holdout.png)

## Review the project

- [Canva presentation](https://www.canva.com/d/yFu0ReR3W1p_8l0)
- [Presentation script and judge Q&A](docs/presentation-script.md)

- [Full research paper](docs/paper.md)

- [Presentation copy and demo walkthrough](docs/slides.md)
- [Data sources and processed files](docs/data_sources.md)
- [Methods, limitations, and reproduction instructions](docs/pilot.md)
- [Exploratory chart](results/eda.png) and [return scatterplot](results/gap_returns.png)

The code is available under the [MIT License](LICENSE). Source data retains its original terms.
