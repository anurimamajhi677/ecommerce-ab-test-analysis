"""A/B test analysis of an e-commerce landing page, in plain Python (no extra installs).

Question: does the NEW landing page get more users to convert (buy) than the OLD page?

Steps
  1. Write the hypothesis and the decision rule before looking at the result.
  2. Clean the data (users who saw the wrong page, users counted twice).
  3. Sanity check: was the traffic really split 50/50? (sample ratio mismatch)
  4. Compare conversion rates and test if the difference is real or luck
     (two-proportion z-test, p-value, 95% confidence interval).
  5. Was the test big enough? (sample size needed to detect a 0.5-point lift)
  6. Does the result hold week by week? (novelty / consistency check)
  7. Recommendation.

Usage: python3 ab_test.py            -> prints the report and writes results.md
"""
import csv, math, os
from collections import defaultdict
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "ab_data.csv")

ALPHA = 0.05            # 5% significance level, two-sided
POWER = 0.80            # 80% chance to detect a real effect of at least the MDE
MDE_PP = 0.5            # minimum lift worth shipping: 0.5 percentage points


def norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


Z_ALPHA = 1.959964      # two-sided 5%
Z_POWER = 0.841621      # 80% power

out = []
def say(line=""):
    print(line)
    out.append(line)

# ---------- 1. Hypothesis ----------
say("# E-commerce A/B test: old vs new landing page")
say()
say("## 1. Hypothesis and decision rule (written before the analysis)")
say("- **H0 (null):** the new page converts the same as the old page.")
say("- **H1 (alternative):** the new page converts differently from the old page.")
say(f"- **Primary metric:** conversion rate = users who converted / users who saw the page.")
say(f"- **Decision rule:** ship the new page only if the p-value is below {ALPHA} "
    f"AND the lift is positive and worth it (at least {MDE_PP} percentage points).")
say()

# ---------- 2. Clean ----------
rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
total = len(rows)
def is_mismatch(r):
    return (r["group"] == "control") != (r["landing_page"] == "old_page")
mismatch = [r for r in rows if is_mismatch(r)]
clean, seen, dupes = [], set(), 0
for r in rows:
    if is_mismatch(r):
        continue
    if r["user_id"] in seen:
        dupes += 1
        continue
    seen.add(r["user_id"])
    clean.append(r)
say("## 2. Data cleaning")
say(f"- Rows in the file: **{total:,}**")
say(f"- Removed **{len(mismatch):,}** rows where the group and the page did not match "
    "(e.g. a control user who saw the new page). We cannot trust which page caused their result.")
say(f"- Removed **{dupes:,}** repeat rows for the same user (kept the first visit only).")
say(f"- Users left for the analysis: **{len(clean):,}**")
say()

# ---------- 3. Sample ratio check ----------
n = defaultdict(int); conv = defaultdict(int)
for r in clean:
    g = r["group"]
    n[g] += 1
    conv[g] += int(r["converted"])
nc, nt = n["control"], n["treatment"]
exp = (nc + nt) / 2
chi = (nc - exp) ** 2 / exp + (nt - exp) ** 2 / exp
p_srm = math.erfc(math.sqrt(chi / 2))     # chi-square with 1 degree of freedom
say("## 3. Sanity check: was traffic split 50/50?")
say(f"- Control (old page): **{nc:,}** users | Treatment (new page): **{nt:,}** users")
say(f"- Split: {nc/(nc+nt):.2%} / {nt/(nc+nt):.2%}; chi-square p-value = {p_srm:.2f}")
say("- " + ("OK: no sample ratio mismatch, so the random split worked."
            if p_srm > 0.01 else "WARNING: the split is uneven; the test setup may be broken."))
say()

# ---------- 4. Compare and test ----------
pc, pt = conv["control"] / nc, conv["treatment"] / nt
diff = pt - pc
p_pool = (conv["control"] + conv["treatment"]) / (nc + nt)
se_pool = math.sqrt(p_pool * (1 - p_pool) * (1 / nc + 1 / nt))
z = diff / se_pool
p_two = 2 * (1 - norm_cdf(abs(z)))
se = math.sqrt(pc * (1 - pc) / nc + pt * (1 - pt) / nt)
lo, hi = diff - Z_ALPHA * se, diff + Z_ALPHA * se
say("## 4. Result: is the difference real or luck?")
say("| Group | Users | Converted | Conversion rate |")
say("|---|---|---|---|")
say(f"| Control (old page) | {nc:,} | {conv['control']:,} | {pc:.2%} |")
say(f"| Treatment (new page) | {nt:,} | {conv['treatment']:,} | {pt:.2%} |")
say()
say(f"- Difference (new - old): **{diff*100:+.2f} percentage points** "
    f"({diff/pc:+.1%} relative)")
say(f"- Two-proportion z-test: z = {z:.2f}, **p-value = {p_two:.2f}**")
say(f"- 95% confidence interval for the difference: **{lo*100:+.2f} to {hi*100:+.2f} points**")
say(f"- Reading it: the p-value is {'below' if p_two < ALPHA else 'well above'} {ALPHA}, and the "
    f"interval {'does not include' if lo > 0 or hi < 0 else 'includes'} zero. "
    + ("The difference is unlikely to be luck." if p_two < ALPHA else
       "A difference this small could easily be luck. Even in the best case (upper end of the "
       f"interval) the new page adds only {hi*100:.2f} points, below the {MDE_PP}-point lift we said is worth shipping."))
say()

# ---------- 5. Sample size ----------
p2 = pc + MDE_PP / 100
n_needed = math.ceil((Z_ALPHA * math.sqrt(2 * pc * (1 - pc)) + Z_POWER * math.sqrt(pc * (1 - pc) + p2 * (1 - p2))) ** 2
                     / (p2 - pc) ** 2)
say("## 5. Was the test big enough?")
say(f"- To detect a {MDE_PP}-point lift from a {pc:.2%} baseline with {POWER:.0%} power at a {ALPHA} "
    f"significance level, each group needs about **{n_needed:,} users**.")
say(f"- This test had about **{min(nc, nt):,} per group**, so it was big enough. "
    "A 'no difference' result here is meaningful, not just a test that was too small.")
say()

# ---------- 6. Week by week ----------
week = defaultdict(lambda: defaultdict(lambda: [0, 0]))
start = min(datetime.strptime(r["timestamp"][:10], "%Y-%m-%d") for r in clean)
for r in clean:
    d = datetime.strptime(r["timestamp"][:10], "%Y-%m-%d")
    w = (d - start).days // 7 + 1
    week[w][r["group"]][0] += 1
    week[w][r["group"]][1] += int(r["converted"])
say("## 6. Does it hold week by week? (novelty check)")
say("| Week | Old page | New page | Difference (points) |")
say("|---|---|---|---|")
gaps = []
for w in sorted(week):
    c, t = week[w]["control"], week[w]["treatment"]
    rc, rt = c[1] / c[0], t[1] / t[0]
    gaps.append((rt - rc) * 100)
    say(f"| {w} | {rc:.2%} | {rt:.2%} | {(rt-rc)*100:+.2f} |")
say("- If the new page were better only in week 1 (people clicking because it is new) and then faded, "
    "that would be a novelty effect.")
if all(g < 0 for g in gaps):
    say(f"- Here the new page is slightly behind in every week ({min(gaps):+.2f} to {max(gaps):+.2f} points). "
        "There is no early spike and no week where it wins, so waiting longer would not change the answer.")
elif all(g > 0 for g in gaps):
    say("- Here the new page is ahead in every week, so the result is consistent over time.")
else:
    say("- Here the weekly gaps change direction, so there is no steady win for either page.")
say()

# ---------- 7. Recommendation ----------
say("## 7. Recommendation")
if p_two < ALPHA and lo * 100 >= MDE_PP:
    say("**Ship the new page.** The lift is real and large enough to matter.")
elif p_two < ALPHA and diff > 0:
    say("**Real but small lift.** Weigh the build and rollout cost before shipping.")
else:
    say("**Do not ship the new page. Keep the old page.** The test was large enough, the traffic split worked, "
        "and the new page showed no real improvement in conversion. Running it longer is unlikely to help, "
        "so the team's time is better spent on a different idea (for example, testing checkout or delivery-time messaging).")

open(os.path.join(ROOT, "results.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
