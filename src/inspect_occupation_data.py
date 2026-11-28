
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]

files = {
    "August 2025":
        "release_2025_09_15/aei_enriched_claude_ai_2025-08-04_to_2025-08-11.csv",

    "November 2025":
        "release_2026_01_15/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv",

    "February 2026":
        "release_2026_03_24/aei_raw_claude_ai_2026-02-05_to_2026-02-12.csv",

    "April and May 2026":
        "release_2026_06_26/aei_claude_ai_2026-06-26.csv"
}

for period, filename in files.items():

    print("\n" + "=" * 60)
    print(period)
    print("=" * 60)

    path = PROJECT_DIR / "data" / filename

    if not path.exists():
        print("File not found:", path)
        continue

    df = pd.read_csv(path, low_memory=False)

    print("Total rows:", len(df))
    print("Columns:", df.columns.tolist())

    if "geo_id" in df.columns:
        df = df[df["geo_id"] == "GLOBAL"]

    print("Global records:", len(df))

    columns_to_check = [
        "facet",
        "variable",
        "category_name",
        "metric_id",
        "hierarchy_level",
        "level"
    ]

    for column in columns_to_check:

        if column in df.columns:
            print(f"\nUnique values in {column}:")
            print(df[column].value_counts().to_string())

    # Find potential occupation records

    mask = pd.Series(False, index=df.index)

    for column in [
        "facet",
        "variable",
        "category_name"
    ]:

        if column in df.columns:

            mask = mask | df[column].astype(
                str
            ).str.contains(
                r"occupation|soc",
                case=False,
                na=False
            )

    occupation = df[mask]

    print("\nPotential occupation records:")
    print("Number of records:", len(occupation))

    display_columns = [
        "facet",
        "variable",
        "cluster_name",
        "category_name",
        "metric_id",
        "node_name",
        "node_external_id",
        "hierarchy_level",
        "date_start",
        "value"
    ]

    available = [
        c for c in display_columns
        if c in occupation.columns
    ]

    if not occupation.empty:
        print(
            occupation[available]
            .head(10)
            .to_string(index=False)
        )
    else:
        print("No direct occupation records found.")

print("\nOccupation data inspection complete.")
