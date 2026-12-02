# E-commerce A/B Test Analysis (Python)

An online shop tested a **new landing page** against the **old one** on about 290,000 users. I analysed the test in Python to answer one question: **does the new page get more people to buy, or is the difference just luck?**

By Anurima Majhi.

> **Data:** a public e-commerce A/B test dataset (`ab_data.csv`, 294,478 rows, January 2017) used in Udacity's Data Analyst course. It is not included in this repo; [`download_data.sh`](download_data.sh) fetches it.

## Result in one line
**Do not ship the new page.** It converted at **11.88%** vs **12.04%** for the old page (p = 0.19, 95% CI -0.39 to +0.08 points). The test was big enough to detect a 0.5-point lift, the traffic split was a clean 50/50, and the new page was slightly behind in every week.

## How I analysed it
| Step | What I did | Result |
|---|---|---|
| 1. Hypothesis | Wrote H0/H1, the metric (conversion rate) and the ship rule **before** looking: p < 0.05 **and** a lift of at least 0.5 points | |
| 2. Cleaning | Removed users who saw the wrong page for their group, and repeat visits | 3,893 + 1 rows removed; 290,584 users left |
| 3. Sanity check | Chi-square test for sample ratio mismatch (was the split really 50/50?) | 49.99% / 50.01%, p = 0.95: split is fine |
| 4. Significance | Two-proportion z-test and 95% confidence interval | -0.16 points, p = 0.19, CI includes 0 |
| 5. Power | Users needed per group to detect a 0.5-point lift at 80% power | ~66,800 needed, ~145,000 per group: test was big enough |
| 6. Novelty check | Conversion by week for both pages | New page behind in all 4 weeks; no early spike |
| 7. Decision | Applied the ship rule from step 1 | Keep the old page; test a different idea |

Full output: [`results.md`](results.md). Code: [`ab_test.py`](ab_test.py) (plain Python, no extra libraries).

## Why each step matters
- **Writing the rule first** stops you from moving the goalposts after seeing the numbers.
- **Cleaning mismatched users** matters because if a control user saw the new page, we can't tell which page caused their result.
- **The 50/50 check** catches a broken experiment. If the split is uneven, the result can't be trusted at all.
- **The p-value** tells you how likely a gap this big would be by pure luck. **The confidence interval** shows the range the true effect probably lies in. Here, even the best case (+0.08 points) is too small to matter.
- **The power check** proves that "no difference" is a real answer, not a test that was too small to see anything.

## What I would test next
The page design did not move conversion, so the next experiment should target a different part of the funnel. For a quick-commerce or e-commerce app that could be checkout steps, delivery-time messaging or free-delivery thresholds, measured on conversion with average order value as a guardrail metric.

## Run it yourself
Needs only Python 3.
```bash
bash download_data.sh
python3 ab_test.py
```

Built with Claude Code.
