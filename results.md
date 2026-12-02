# E-commerce A/B test: old vs new landing page

## 1. Hypothesis and decision rule (written before the analysis)
- **H0 (null):** the new page converts the same as the old page.
- **H1 (alternative):** the new page converts differently from the old page.
- **Primary metric:** conversion rate = users who converted / users who saw the page.
- **Decision rule:** ship the new page only if the p-value is below 0.05 AND the lift is positive and worth it (at least 0.5 percentage points).

## 2. Data cleaning
- Rows in the file: **294,478**
- Removed **3,893** rows where the group and the page did not match (e.g. a control user who saw the new page). We cannot trust which page caused their result.
- Removed **1** repeat rows for the same user (kept the first visit only).
- Users left for the analysis: **290,584**

## 3. Sanity check: was traffic split 50/50?
- Control (old page): **145,274** users | Treatment (new page): **145,310** users
- Split: 49.99% / 50.01%; chi-square p-value = 0.95
- OK: no sample ratio mismatch, so the random split worked.

## 4. Result: is the difference real or luck?
| Group | Users | Converted | Conversion rate |
|---|---|---|---|
| Control (old page) | 145,274 | 17,489 | 12.04% |
| Treatment (new page) | 145,310 | 17,264 | 11.88% |

- Difference (new - old): **-0.16 percentage points** (-1.3% relative)
- Two-proportion z-test: z = -1.31, **p-value = 0.19**
- 95% confidence interval for the difference: **-0.39 to +0.08 points**
- Reading it: the p-value is well above 0.05, and the interval includes zero. A difference this small could easily be luck. Even in the best case (upper end of the interval) the new page adds only 0.08 points, below the 0.5-point lift we said is worth shipping.

## 5. Was the test big enough?
- To detect a 0.5-point lift from a 12.04% baseline with 80% power at a 0.05 significance level, each group needs about **66,847 users**.
- This test had about **145,274 per group**, so it was big enough. A 'no difference' result here is meaningful, not just a test that was too small.

## 6. Does it hold week by week? (novelty check)
| Week | Old page | New page | Difference (points) |
|---|---|---|---|
| 1 | 11.95% | 11.78% | -0.16 |
| 2 | 11.96% | 11.80% | -0.16 |
| 3 | 12.14% | 12.00% | -0.14 |
| 4 | 12.29% | 12.13% | -0.16 |
- If the new page were better only in week 1 (people clicking because it is new) and then faded, that would be a novelty effect.
- Here the new page is slightly behind in every week (-0.16 to -0.14 points). There is no early spike and no week where it wins, so waiting longer would not change the answer.

## 7. Recommendation
**Do not ship the new page. Keep the old page.** The test was large enough, the traffic split worked, and the new page showed no real improvement in conversion. Running it longer is unlikely to help, so the team's time is better spent on a different idea (for example, testing checkout or delivery-time messaging).
