
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import friedmanchisquare
from scipy.stats import wilcoxon, rankdata

PROJECT_DIR = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    PROJECT_DIR / "outputs" /
    "five_period_task_dataset.csv"
)

alpha = 0.05
results = []

# -------------------------------------
# TEST 1: Friedman test
# August, November, February
# -------------------------------------

print("TEST 1: FRIEDMAN TEST")
print("--------------------------------")

print("H0: No systematic differences in within-task ranks across periods.")
print("Ha: At least one period differs.")

statistic, p_value = friedmanchisquare(
    df["aug_2025_pct"],
    df["nov_2025_pct"],
    df["feb_2026_pct"]
)

n = len(df)
k = 3

kendalls_w = statistic / (n * (k - 1))

decision = (
    "Reject H0" if p_value < alpha
    else "Fail to reject H0"
)

print("Number of tasks:", n)
print("Friedman statistic:", round(statistic, 6))
print("P-value:", p_value)
print("Kendall's W:", round(kendalls_w, 6))
print("Decision:", decision)

results.append({
    "test": "Friedman",
    "periods": "Aug-Nov-Feb",
    "statistic": statistic,
    "p_value": p_value,
    "effect_size": kendalls_w,
    "effect_size_type": "Kendall's W",
    "decision": decision
})


# -------------------------------------
# TEST 2: Wilcoxon signed-rank test
# April and May
# -------------------------------------

print("\nTEST 2: WILCOXON SIGNED-RANK TEST")
print("--------------------------------")

print("H0: Paired differences are symmetric around zero.")
print("Ha: Paired differences are not centered at zero.")

differences = (
    df["may_2026_pct"] -
    df["apr_2026_pct"]
).round(2)

statistic, p_value = wilcoxon(
    differences,
    zero_method="wilcox",
    alternative="two-sided"
)

# Exclude zero differences for effect size
nonzero = differences[differences != 0]

ranks = rankdata(np.abs(nonzero))

positive_ranks = ranks[
    nonzero.to_numpy() > 0
].sum()

negative_ranks = ranks[
    nonzero.to_numpy() < 0
].sum()

rank_biserial = (
    (positive_ranks - negative_ranks) /
    (positive_ranks + negative_ranks)
)

decision = (
    "Reject H0" if p_value < alpha
    else "Fail to reject H0"
)

print("Total matched tasks:", len(df))
print("Nonzero differences:", len(nonzero))
print("Zero differences:", (differences == 0).sum())
print("Wilcoxon statistic:", statistic)
print("P-value:", p_value)
print("Rank-biserial correlation:", round(rank_biserial, 6))
print("Decision:", decision)

results.append({
    "test": "Wilcoxon",
    "periods": "Apr-May",
    "statistic": statistic,
    "p_value": p_value,
    "effect_size": rank_biserial,
    "effect_size_type": "Rank-biserial correlation",
    "decision": decision
})


# -------------------------------------
# Save statistical results
# -------------------------------------

results_df = pd.DataFrame(results)

output_path = (
    PROJECT_DIR / "outputs" /
    "statistical_test_results.csv"
)

results_df.to_csv(output_path, index=False)

print("\nFINAL STATISTICAL RESULTS")
print("--------------------------------")
print(results_df.to_string(index=False))

print("\nSaved:", output_path)

print("\nLIMITATION:")
print(
    "These are exploratory task-level tests. "
    "Task percentages may be dependent, and "
    "the matched tasks are not a random sample. "
    "P-values should therefore be interpreted "
    "with caution."
)
