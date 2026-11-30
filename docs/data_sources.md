# Data used in the pilot

- SEC EDGAR supplied submission metadata and annual filings in inline XBRL HTML. [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- Yahoo Finance supplied adjusted daily closes for the 20 firms and SPY. [SPY historical data](https://finance.yahoo.com/quote/SPY/history/)

The [filing table](../results/filings.csv) has one row per issuer and filing year. It includes the accession number, source URL, source hash, text features, outcome dates, and 63-session return relative to SPY. The [passage table](../results/evidence.csv) links deduplicated AI excerpts to those filings. Its rule flag marks a textual match for action and detail. Reviewer labels are generated when someone uses the demo and can be exported from the browser.

Raw HTML and price responses are cached locally by the collector. See the [pilot write-up](pilot.md) for reproduction steps.
