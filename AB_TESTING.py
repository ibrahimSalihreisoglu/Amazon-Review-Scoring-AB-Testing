"""A/B test analysis for the control and test bidding groups."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

FILE_PATH = Path(__file__).resolve().parent / "ab_testing.xlsx"
ALPHA = 0.05

sheets = pd.read_excel(FILE_PATH, sheet_name=None)
required_sheets = {"Control Group", "Test Group"}
missing_sheets = required_sheets - set(sheets)
if missing_sheets:
    raise ValueError(f"Excel workbook is missing sheets: {sorted(missing_sheets)}")

control = sheets["Control Group"].copy()
test = sheets["Test Group"].copy()
for name, frame in [("Control Group", control), ("Test Group", test)]:
    if "Purchase" not in frame.columns:
        raise KeyError(f"'Purchase' column not found in {name}.")
    frame["Purchase"] = pd.to_numeric(frame["Purchase"], errors="coerce")
    frame.dropna(subset=["Purchase"], inplace=True)
    if len(frame) < 2:
        raise ValueError(f"{name} needs at least two valid Purchase observations.")
    if not np.isfinite(frame["Purchase"].to_numpy(dtype=float)).all():
        raise ValueError(f"{name} Purchase values must be finite.")

print("=== Group summaries ===")
print(control["Purchase"].describe())
print(test["Purchase"].describe())
print("Control mean:", control["Purchase"].mean())
print("Test mean   :", test["Purchase"].mean())

# H0: population means are equal. H1: population means differ.
# Welch's t-test is the default because it does not require equal variances.
x = control["Purchase"].to_numpy(dtype=float)
y = test["Purchase"].to_numpy(dtype=float)
welch = stats.ttest_ind(x, y, equal_var=False)
mean_diff = float(y.mean() - x.mean())

# Welch-Satterthwaite confidence interval for (test mean - control mean).
var_x, var_y = x.var(ddof=1), y.var(ddof=1)
se = np.sqrt(var_x / len(x) + var_y / len(y))
a, b = var_x / len(x), var_y / len(y)
df_welch = (a + b) ** 2 / (a ** 2 / (len(x) - 1) + b ** 2 / (len(y) - 1))
critical = stats.t.ppf(1 - ALPHA / 2, df_welch)
ci_low, ci_high = mean_diff - critical * se, mean_diff + critical * se

# Mann-Whitney is reported as a sensitivity analysis; it tests rank/distribution
# differences, not equality of arithmetic means.
mw = stats.mannwhitneyu(x, y, alternative="two-sided")

print("\n=== Primary result: Welch t-test ===")
print(f"Mean difference (test - control): {mean_diff:.4f}")
print(f"95% CI: [{ci_low:.4f}, {ci_high:.4f}]")
print(f"Welch t={welch.statistic:.4f}, p={welch.pvalue:.6g}")
print("\n=== Sensitivity analysis: Mann-Whitney U ===")
print(f"U={mw.statistic:.2f}, p={mw.pvalue:.6g}")

if welch.pvalue < ALPHA:
    if mean_diff > 0:
        print("Conclusion: test group has a statistically higher mean Purchase.")
    else:
        print("Conclusion: test group has a statistically lower mean Purchase.")
else:
    print("Conclusion: insufficient evidence of a difference in mean Purchase.")

print("\nInterpretation note: statistical significance alone does not establish business value. "
      "Check effect size, confidence interval, costs and experiment design before rollout.")
