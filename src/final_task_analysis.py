
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from textwrap import shorten

PROJECT_DIR = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    PROJECT_DIR / "outputs" /
    "five_period_task_dataset.csv"
)

figures = PROJECT_DIR / "figures"
figures.mkdir(exist_ok=True)

periods = [
    "aug_2025_pct",
    "nov_2025_pct",
    "feb_2026_pct",
    "apr_2026_pct",
    "may_2026_pct"
]

labels = [
    "Aug 2025",
    "Nov 2025",
    "Feb 2026",
    "Apr 2026",
    "May 2026"
]

# GRAPH 1: Top five tasks per period

fig, axes = plt.subplots(
    3, 2, figsize=(17, 15)
)

for i, period in enumerate(periods):
    ax = axes.flat[i]

    top = df.nlargest(5, period)
    top = top.sort_values(period)

    names = [
        shorten(name, width=55, placeholder="...")
        for name in top["task_key"]
    ]

    ax.barh(names, top[period])
    ax.set_title(labels[i])
    ax.set_xlabel("Reported usage (%)")

axes.flat[5].axis("off")

fig.suptitle(
    "Top Five Tasks Among 873 Matched Tasks",
    fontsize=16
)

plt.tight_layout()

plt.savefig(
    figures / "top_tasks_by_period.png",
    dpi=300, bbox_inches="tight"
)

plt.close()


# GRAPH 2: Selected prominent task trends

selected = {
    "Writing programs":
        "write new programs or modify existing programs",

    "Modifying software":
        "modify existing software to correct errors",

    "Information searching":
        "search electronic sources, such as databases",

    "Student assistance":
    "assist students who need extra help with their coursework outside of class."
}

plt.figure(figsize=(11, 6))

for label, prefix in selected.items():

    match = df[
        df["task_key"].str.startswith(prefix)
    ]

    if len(match) == 1:

        values = match.iloc[0][periods].astype(float)

        # Separate earlier and later releases
        line, = plt.plot(
            range(3),
            values.iloc[:3],
            marker="o",
            label=label
        )

        plt.plot(
            range(3, 5),
            values.iloc[3:],
            marker="o",
            color=line.get_color()
        )

    else:
        print("Check task match:", label, len(match))

plt.axvline(
    x=2.5,
    color="black",
    linestyle="--",
    label="Methodology change"
)

plt.xticks(range(5), labels)
plt.ylabel("Reported task usage (%)")
plt.title("Selected Claude Task Usage Trends")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    figures / "selected_task_trends.png",
    dpi=300
)

plt.close()


# GRAPH 3: Spearman rank correlation

correlation = df[periods].corr(
    method="spearman"
)

correlation.index = labels
correlation.columns = labels

plt.figure(figsize=(8, 6))

plt.imshow(
    correlation,
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)

plt.colorbar(label="Spearman correlation")

plt.xticks(range(5), labels, rotation=45)
plt.yticks(range(5), labels)

for i in range(5):
    for j in range(5):
        plt.text(
            j, i,
            f"{correlation.iloc[i, j]:.2f}",
            ha="center",
            va="center"
        )

plt.title("Task Usage Rank Correlations")
plt.tight_layout()

plt.savefig(
    figures / "task_rank_correlation.png",
    dpi=300
)

plt.close()

correlation.to_csv(
    PROJECT_DIR / "outputs" /
    "task_rank_correlation.csv"
)


# GRAPH 4: Change distributions

comparisons = [
    ("aug_2025_pct", "nov_2025_pct", "Aug to Nov"),
    ("nov_2025_pct", "feb_2026_pct", "Nov to Feb"),
    ("apr_2026_pct", "may_2026_pct", "Apr to May")
]

changes = []

for start, end, name in comparisons:

    difference = df[end] - df[start]

    changes.append(difference)

    print("\n", name)
    print("Mean change:", difference.mean())
    print("Median change:", difference.median())
    print("Mean absolute change:", difference.abs().mean())
    print("Increased:", (difference > 0).sum())
    print("Decreased:", (difference < 0).sum())
    print("Unchanged:", (difference == 0).sum())

plt.figure(figsize=(10, 6))

plt.boxplot(
    changes,
    tick_labels=[
        "Aug to Nov",
        "Nov to Feb",
        "Apr to May"
    ]
)

plt.axhline(
    0,
    color="black",
    linestyle="--"
)

plt.yscale("symlog", linthresh=0.01)

plt.ylabel("Change (percentage points)")
plt.title("Task Usage Changes Within Release Groups")
plt.tight_layout()

plt.savefig(
    figures / "task_change_distributions.png",
    dpi=300
)

plt.close()

print("\nSPEARMAN CORRELATION MATRIX")
print(correlation.round(4))

print("\nAll four visualizations saved successfully.")
print("Location:", figures)
