# AACUW presentation talk track

Aim for about five minutes plus questions. Read the first two sentences aloud during practice. On the day, use the slide titles as reminders.

1. **Opening.** “Companies talk about AI in their annual reports. I wanted to know whether those statements tell us anything useful about how their stocks perform afterward.”
2. **Question.** “I compared a simple count of AI mentions with a measure that also looks for details about what the company says it did. I tested whether either helped predict performance relative to SPY, a fund that tracks the S&P 500.”
3. **Data.** “An SEC filing starts as a long document with text, tables, and HTML tags. I cleaned it, pulled out AI passages, and joined the filing date to adjusted stock prices. This Microsoft example went from a whole annual report to one row with 89 AI passages and three rule matches.”
4. **First look.** “Across 80 filings from 20 companies, the median went from seven AI passages in 2022 to 22 in 2025. Only 79 out of 2,066 passages met both parts of my rule.”
5. **Test.** “I used 59 earlier filings to fit three models and saved 20 filings from 2025 for testing. The simplest forecast used the historical average. The next used AI mention density. The last added the disclosure features. I measured the stock’s return minus SPY’s return over the same 63 trading intervals.”
6. **Result.** “The historical average missed by 7.67 percentage points on average. The keyword model missed by 9.13, and adding disclosure detail raised that to 9.70. Lower is better, so the simple baseline won in this sample.”
7. **What went wrong.** “The rule saw words like ‘integrated’ and ‘products’ in a Microsoft filing, but the passage was discussing competitors. The rule picked up the vocabulary and missed whose activity it was. That’s a concrete example of why the score is noisy.”
8. **Live demo.** “I built a tool to help review these passages. I’ll mark a competitor passage Other, then switch to NVIDIA and mark a reported shipped AI product Deployment. Once it has both labels, it learns from the words in those examples and reorders unread passages. The export saves my decisions with the original text and SEC links.” Open the explorer in advance. Use Skip if the first example does not fit. Point to “Ranked by your labels,” then click Export reviewed passages.
9. **Conclusion.** “The filing features didn’t help forecast returns in this pilot. The review tool gives us a way to collect better labels. I tested that the tool works, but haven’t yet measured how accurate the learned ranking is on independently labeled passages.”
10. **Next steps.** “I’d ask multiple people to label the same passages, test how many useful passages appear near the top of the queue, and verify deployment claims against outside sources before repeating the finance test.”
11. **Close.** “The paper, code, data, and demo are on GitHub. The project shows both what failed in the stock forecast and how that failure led to a tool for reviewing the evidence.”

## If judges ask

- **What is the disclosure gap?** The share of AI passages that did not contain both an action word and a detail. It measures wording in the filing.
- **What does a 7.67-point error mean?** On average, the baseline’s predicted return relative to SPY was 7.67 percentage points away from the actual relative return, regardless of direction.
- **What actually learns?** The review queue compares word frequencies in the examples you marked Deployment and Other. It uses those differences to sort unread passages.
- **Did you prove AI disclosures never matter?** The test covered 20 filings in one holdout year. It tells us these features failed to improve this forecast in that sample.
- **Why use SPY?** It gives each stock a common market reference over the same dates. Other influences, including earnings and industry moves, can still affect the result.
- **What if the live demo fails?** Describe the two labels and the ranking status, then explain that the export links each reviewed passage back to its filing.

[Canva presentation](https://www.canva.com/d/yFu0ReR3W1p_8l0) · [Slide-by-slide content](slides.md) · [Research paper](paper.md)
