## Longitudinal Analysis of Claude Usage Patterns

### Research Objective

This analysis examines changes in reported Claude usage across O*NET tasks and occupational categories using selected Anthropic Economic Index releases published between September 2025 and June 2026.

### Data

The analysis includes five collection periods:

- August 2025
- November 2025
- February 2026
- April 2026
- May 2026

A longitudinal dataset containing 873 matched O*NET tasks was constructed across all five periods. Additionally, 22 major SOC occupational groups were matched across the available August, April, and May occupation datasets.

### Methodology

- Data cleaning and harmonization
- Task matching across release periods
- Descriptive statistical analysis
- Percentage-point change analysis
- Spearman rank correlation
- Friedman test
- Wilcoxon signed-rank test
- Kendall's W effect size
- Rank-biserial correlation
- Occupational distribution normalization
- Data visualization

### Key Findings

- Task usage rankings were strongly correlated within the earlier and later release groups.
- Lower correlations were observed across the release methodology transition.
- Exploratory statistical tests identified systematic differences within the two release groups.
- Computer and mathematical occupations remained the highest-ranked occupational category.
- Sales, creative activities, management, and business had higher normalized occupational shares in the newer release.

### Limitations

Differences in reporting precision, classification, sampling methodology, and product coverage limit direct comparisons across releases. Occupation-level records were unavailable in the inspected November and February datasets. Statistical tests are exploratory because task observations may not be independent.

Normalized occupational percentages describe relative shares among classified groups and do not eliminate methodological differences.

### Reproducing the Final Analysis

Run the following scripts from the project root after preparing the required datasets:

```powershell
python src/build_longitudinal_dataset.py
python src/final_task_analysis.py
python src/statistical_analysis.py
python src/final_occupation_analysis.py
python src/final_occupation_validation.py
```

Results are saved in the outputs directory, and visualizations are saved in the figures directory.
