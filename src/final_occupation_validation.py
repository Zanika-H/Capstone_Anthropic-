
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parents[1]

outputs = PROJECT_DIR / "outputs"
figures = PROJECT_DIR / "figures"

aug = pd.read_csv(
    outputs / "august_occupation_usage.csv"
)

later = pd.read_csv(
    outputs / "april_may_occupation_comparison.csv"
)

print("ORIGINAL PERCENTAGE TOTALS")
print("--------------------------")

print("August:", aug["aug_2025_pct"].sum())
print("April:", later["apr_2026_pct"].sum())
print("May:", later["may_2026_pct"].sum())

# Exclude unclassified occupations

aug = aug[
    aug["occupation"] != "not_classified"
].copy()

# Match the same occupation categories

merged = aug.merge(
    later,
    on="occupation",
    how="inner",
    validate="one_to_one"
)

print("\nMatched occupational groups:", len(merged))

if len(merged) != 22:
    raise ValueError(
        "Expected 22 matched occupation groups."
    )

periods = [
    "aug_2025_pct",
    "apr_2026_pct",
    "may_2026_pct"
]

# Normalize within classified groups

for period in periods:

    total = merged[period].sum()

    print(f"\n{period} classified total: {total:.4f}")

    merged[period + "_normalized"] = (
        merged[period] / total * 100
    )

merged["normalized_apr_may_change_pp"] = (
    merged["may_2026_pct_normalized"] -
    merged["apr_2026_pct_normalized"]
)

merged["normalized_aug_may_change_pp"] = (
    merged["may_2026_pct_normalized"] -
    merged["aug_2025_pct_normalized"]
)

print("\nNORMALIZED OCCUPATION COMPARISON")
print("--------------------------------")

columns = [
    "occupation",
    "aug_2025_pct_normalized",
    "apr_2026_pct_normalized",
    "may_2026_pct_normalized",
    "normalized_apr_may_change_pp",
    "normalized_aug_may_change_pp"
]

print(
    merged[columns]
    .sort_values(
        "may_2026_pct_normalized",
        ascending=False
    )
    .round(4)
    .to_string(index=False)
)

merged.to_csv(
    outputs / "normalized_occupation_comparison.csv",
    index=False
)

# Create final occupation visualization

top = merged.nlargest(
    10, "may_2026_pct_normalized"
)

plot_data = top.set_index("occupation")[
    [
        "aug_2025_pct_normalized",
        "apr_2026_pct_normalized",
        "may_2026_pct_normalized"
    ]
]

plot_data.columns = [
    "August 2025",
    "April 2026",
    "May 2026"
]

ax = plot_data.plot(
    kind="barh",
    figsize=(13, 8)
)

ax.invert_yaxis()

plt.xlabel("Share among classified occupation groups (%)")
plt.ylabel("")
plt.title("Relative Occupational Usage Distribution")
plt.tight_layout()

plt.savefig(
    figures / "normalized_occupation_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nValidation complete.")

print(
    "Note: Normalization improves comparison of "
    "relative distributions but does not eliminate "
    "methodological differences between releases."
)
