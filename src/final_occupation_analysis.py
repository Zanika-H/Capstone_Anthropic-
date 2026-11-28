
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parents[1]

outputs = PROJECT_DIR / "outputs"
figures = PROJECT_DIR / "figures"

outputs.mkdir(exist_ok=True)
figures.mkdir(exist_ok=True)

# =====================================
# 1. AUGUST 2025 OCCUPATION DATA
# =====================================

aug = pd.read_csv(
    PROJECT_DIR / "data" /
    "release_2025_09_15" /
    "aei_enriched_claude_ai_2025-08-04_to_2025-08-11.csv",
    low_memory=False
)

aug = aug[
    (aug["geo_id"] == "GLOBAL") &
    (aug["facet"] == "soc_occupation") &
    (aug["variable"] == "soc_pct")
].copy()

aug = aug[["cluster_name", "value"]]

aug.columns = [
    "occupation",
    "aug_2025_pct"
]

aug["aug_2025_pct"] = pd.to_numeric(
    aug["aug_2025_pct"],
    errors="raise"
)

aug = aug.sort_values(
    "aug_2025_pct",
    ascending=False
)

print("AUGUST 2025 OCCUPATIONS")
print("--------------------------------")
print(aug.to_string(index=False))

aug.to_csv(
    outputs / "august_occupation_usage.csv",
    index=False
)

# August visualization

top_aug = aug.head(10).sort_values(
    "aug_2025_pct"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_aug["occupation"],
    top_aug["aug_2025_pct"]
)

plt.xlabel("Reported usage (%)")
plt.title("Top Occupational Categories: August 2025")
plt.tight_layout()

plt.savefig(
    figures / "august_occupation_usage.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# =====================================
# 2. APRIL AND MAY 2026 OCCUPATION DATA
# =====================================

june = pd.read_csv(
    PROJECT_DIR / "data" /
    "release_2026_06_26" /
    "aei_claude_ai_2026-06-26.csv",
    low_memory=False
)

occ = june[
    (june["geo_id"] == "GLOBAL") &
    (june["category_name"] == "soc_occupation") &
    (june["metric_id"] == "pct") &
    (june["date_start"].isin([
        "2026-04-01",
        "2026-05-01"
    ]))
].copy()

occ["value"] = pd.to_numeric(
    occ["value"],
    errors="raise"
)

occ["soc_code"] = (
    occ["node_external_id"]
    .astype("string")
    .str.strip()
)

print("\nOCCUPATION HIERARCHY COUNTS")

print(
    occ.groupby(
        ["hierarchy_level", "date_start"]
    ).size().to_string()
)

# Major SOC groups use two-digit codes
# and hierarchy level 1.

major = occ[
    (occ["hierarchy_level"] == 1) &
    (occ["soc_code"].str.fullmatch(
        r"\d{2}",
        na=False
    ))
].copy()

major["soc_code"] = (
    major["soc_code"]
    .str.replace(r"\.00$", "", regex=True)
)

print("\nMAJOR OCCUPATION GROUPS")
print("--------------------------------")
print("Records found:", len(major))

if major.empty:

    print("\nMajor SOC codes were not found.")

    print(
        occ[
            ["hierarchy_level",
             "node_name",
             "node_external_id",
             "date_start",
             "value"]
        ].sort_values(
            "hierarchy_level",
            ascending=False
        ).head(40).to_string(index=False)
    )

    raise SystemExit(
        "Inspect hierarchy before aggregating."
    )

if major.duplicated(
    ["soc_code", "date_start"]
).any():

    raise ValueError(
        "Duplicate major occupation records found."
    )

names = (
    major[["soc_code", "node_name"]]
    .drop_duplicates("soc_code")
)

wide = major.pivot(
    index="soc_code",
    columns="date_start",
    values="value"
).reset_index()

wide = wide.rename(columns={
    "2026-04-01": "apr_2026_pct",
    "2026-05-01": "may_2026_pct"
})

wide = wide.merge(
    names,
    on="soc_code",
    validate="one_to_one"
)

wide = wide.rename(columns={
    "node_name": "occupation"
})

# Keep only groups observed in both months

before = len(wide)

wide = wide.dropna(subset=[
    "apr_2026_pct",
    "may_2026_pct"
]).copy()

print("Groups excluded due to missing period:",
      before - len(wide))

wide["change_pp"] = (
    wide["may_2026_pct"] -
    wide["apr_2026_pct"]
).round(2)

wide = wide.sort_values(
    "may_2026_pct",
    ascending=False
)

wide.to_csv(
    outputs / "april_may_occupation_comparison.csv",
    index=False
)

print("\nAPRIL AND MAY OCCUPATION COMPARISON")
print("--------------------------------")
print(wide.to_string(index=False))

print("\nSUMMARY")
print("Matched occupation groups:", len(wide))

print("Increased:",
      (wide["change_pp"] > 0).sum())

print("Decreased:",
      (wide["change_pp"] < 0).sum())

print("Unchanged:",
      (wide["change_pp"] == 0).sum())

print("\nMean absolute change:",
      wide["change_pp"].abs().mean())

print("\nSpearman rank correlation:",
      wide["apr_2026_pct"].corr(
          wide["may_2026_pct"],
          method="spearman"
      ))

print("\nLARGEST INCREASES")

print(
    wide.nlargest(5, "change_pp")[
        ["occupation", "change_pp"]
    ].to_string(index=False)
)

print("\nLARGEST DECREASES")

print(
    wide.nsmallest(5, "change_pp")[
        ["occupation", "change_pp"]
    ].to_string(index=False)
)


# =====================================
# 3. APRIL AND MAY COMPARISON GRAPH
# =====================================

top = wide.head(10).set_index(
    "occupation"
)

top = top[
    ["apr_2026_pct", "may_2026_pct"]
].rename(columns={
    "apr_2026_pct": "April 2026",
    "may_2026_pct": "May 2026"
})

ax = top.plot(
    kind="barh",
    figsize=(12, 8)
)

ax.invert_yaxis()

plt.xlabel("Reported usage (%)")
plt.ylabel("")
plt.title("Occupational Usage: April vs. May 2026")
plt.tight_layout()

plt.savefig(
    figures / "april_may_occupation_usage.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# =====================================
# 4. OCCUPATION CHANGE GRAPH
# =====================================

changes = wide.sort_values(
    "change_pp"
)

colors = [
    "seagreen" if x > 0
    else "indianred" if x < 0
    else "gray"
    for x in changes["change_pp"]
]

plt.figure(figsize=(12, 10))

plt.barh(
    changes["occupation"],
    changes["change_pp"],
    color=colors
)

plt.axvline(
    0,
    color="black",
    linewidth=1
)

plt.xlabel("Change in percentage points")
plt.title("Occupational Usage Changes: April to May 2026")
plt.tight_layout()

plt.savefig(
    figures / "occupation_usage_changes.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nOccupation analysis complete.")
print("CSV files saved to:", outputs)
print("Figures saved to:", figures)
