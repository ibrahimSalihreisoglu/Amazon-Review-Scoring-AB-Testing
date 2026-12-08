"""Amazon review scoring: recency-weighted rating and helpful-review ranking."""
from pathlib import Path
import math

import numpy as np
import pandas as pd
from scipy.stats import norm

DATA_PATH = Path(__file__).resolve().parent / "amazon_review.csv"
df = pd.read_csv(DATA_PATH)

required = {"overall", "day_diff", "total_vote", "helpful_yes", "reviewTime", "summary", "reviewText"}
missing = required - set(df.columns)
if missing:
    raise KeyError(f"Dataset is missing required columns: {sorted(missing)}")

for col in ["overall", "day_diff", "total_vote", "helpful_yes"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["overall", "day_diff", "total_vote", "helpful_yes"]).copy()
if df.empty:
    raise ValueError("No valid review rows remain after cleaning.")
if not df["overall"].between(1, 5).all():
    raise ValueError("Review scores must be between 1 and 5.")
if (df["total_vote"] < df["helpful_yes"]).any():
    raise ValueError("Found rows where helpful_yes exceeds total_vote.")

# Task 1: weighted score using four non-overlapping recency windows.
def time_weighted_rating(data, weights=(0.28, 0.26, 0.24, 0.22)):
    weights = np.asarray(weights, dtype=float)
    if len(weights) != 4 or np.any(weights < 0) or not np.isclose(weights.sum(), 1.0):
        raise ValueError("weights must contain four non-negative values summing to 1.")
    windows = [
        data.loc[(data["day_diff"] >= 0) & (data["day_diff"] < 30), "overall"],
        data.loc[(data["day_diff"] >= 30) & (data["day_diff"] < 60), "overall"],
        data.loc[(data["day_diff"] >= 60) & (data["day_diff"] < 90), "overall"],
        data.loc[data["day_diff"] >= 90, "overall"],
    ]
    means = np.array([window.mean() if not window.empty else np.nan for window in windows])
    active = ~np.isnan(means)
    if not active.any():
        raise ValueError("No reviews fall into the configured day_diff windows.")
    active_weights = weights[active] / weights[active].sum()
    return float(np.dot(means[active], active_weights))


average_rating = float(df["overall"].mean())
weighted_rating = time_weighted_rating(df)
comparison = pd.DataFrame({
    "metric": ["Average Rating (all reviews)", "Time-Weighted Rating"],
    "value": [average_rating, weighted_rating],
})
comparison["difference_vs_average"] = comparison["value"] - average_rating

# Task 2: rank reviews with Wilson lower bound.
df["helpful_no"] = df["total_vote"] - df["helpful_yes"]
total_votes = df["helpful_yes"] + df["helpful_no"]
df["score_pos_neg_diff"] = df["helpful_yes"] - df["helpful_no"]
df["score_average_rating"] = np.divide(
    df["helpful_yes"], total_votes,
    out=np.zeros(len(df), dtype=float), where=total_votes.to_numpy() != 0,
)


def wilson_lower_bound(up, down, confidence=0.95):
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between 0 and 1.")
    n = up + down
    if n <= 0:
        return 0.0
    z = norm.ppf(1 - (1 - confidence) / 2)
    phat = up / n
    denominator = 1 + z * z / n
    centre = phat + z * z / (2 * n)
    margin = z * math.sqrt((phat * (1 - phat) + z * z / (4 * n)) / n)
    return (centre - margin) / denominator


df["wilson_lower_bound"] = [
    wilson_lower_bound(up, down)
    for up, down in zip(df["helpful_yes"], df["helpful_no"])
]
top20 = df.sort_values(
    ["wilson_lower_bound", "total_vote"], ascending=[False, False]
).head(20)

print("Average Rating:", average_rating)
print("Time-Weighted Rating:", weighted_rating)
print("\nComparison:")
print(comparison.to_string(index=False))
print("\nTop 20 reviews (Wilson lower bound):")
print(top20[[
    "reviewTime", "overall", "helpful_yes", "helpful_no", "total_vote",
    "score_pos_neg_diff", "score_average_rating", "wilson_lower_bound", "summary"
]].to_string(index=False))
