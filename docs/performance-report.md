# OpenJuice Spectrophotometer | Study results

The evaluation covered three drinks, ten volume fractions (10–100%) and three dates. Screening and repeat selection excluded 27 of 1,715 saved drink scans. The remaining 1,688 scans formed 138 equally weighted groups (88 singletons). Groups may share a preparation. Each held-out date used models selected on the remaining dates.

| Outcome | Held-out date | Same-day standards |
|---|---:|---:|
| Correct drink | 129/138 | 130/138 |
| Nearest ten-point level | 71/138 | 98/138 |
| Correct drink and nearest level | 67/138 | 93/138 |
| Correct drink within 10 percentage points | 90/138 | 116/138 |
| Mean absolute error (percentage points) | 8.18 | 4.19 |

The date folds identified 29/30, 44/49 and 56/59 groups on 8, 11 and 12 December 2026. The same-day test withheld entire levels. These are internal tests on the three recorded products. Candidate sets and training sizes also differed. The 1.67 percentage point standard uncertainty applies only to one 640 nm reading of 50% orange on 8 December under the stated count and coefficient assumptions. It excludes preparation and transfer between dates.

## Automatic operation

Dashboard v1 identified 15 of 25 saved three-scan events. Offline replay identified 21 of those 25. Correct type within ±10 percentage points occurred in 13 and 12 events respectively. These figures exclude four single-scan events. The [trigger replay](troubleshooting.md#verification-using-archived-frames) checks individual frames.

The 93.5% figure applies to the grouped offline date tests. The live dashboard uses a separate model. Triggering and user decisions affect which results are stored. Success per insertion requires an independent insertion log.

[Reproduce the study](reproduce.md) · [Download V5 evidence](https://raw.githubusercontent.com/XiangyiTan/OpenJuice_Spectrophotometry/main/releases/v5/OpenJuice-Spectrophotometer-v5-Analysis.zip) · [Historical snapshot](https://github.com/XiangyiTan/OpenJuice_Spectrophotometry/tree/b34613458f0a474f1afda7f41e7a445b1cc47e4b) · [Project home](../README.md)

## Coursework report

The report and its LaTeX source are private coursework. To request a copy of the report for academic use, contact [Xiangyi Grace Tan](https://github.com/XiangyiTan). The public archive contains everything needed to rerun the numerical checks without the report.
