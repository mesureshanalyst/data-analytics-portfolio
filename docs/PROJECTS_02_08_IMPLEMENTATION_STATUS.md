# Projects 02–08 implementation and validation

## Release status

Projects 02–08 were merged into `main` in commit
`52e68b233e9ec8d05dc81bb1cfe56af532e80755` (PR #2).
The [main-branch quality run](https://github.com/mesureshanalyst/data-analytics-portfolio/actions/runs/53148975864)
completed successfully on both Python 3.11 and 3.12. Each matrix job passed
74 full-suite tests, one portfolio smoke test and four website smoke tests.

The earlier Project 01 validation reported 42 tests. The three current
hotel test files collect 30 tests. The 74-test count refers to the entire
current repository suite. Project 01 analysis, data and Tableau
files were outside the Projects 02–08 implementation scope. Tableau remains a
separate deliverable and is not claimed complete.

The timedelta constructions were updated to specify day units explicitly.
On the local Windows Python 3.12 environment, four model-related tests failed
because Application Control blocked the scikit-learn `_liblinear` DLL.
The four website tests passed there. No Windows policy was changed. The Linux
matrix passed independently.

## Executed workflows

| Project | Evidence |
| --- | --- |
| 02 | World Bank Portugal indicators fetched live. Latest available 2025 GDP growth 1.88%, inflation 2.34%, modeled unemployment 6.16%. |
| 03 | UCI Online Retail workbook processed across both sheets. 1,037,151 sales, 22,951 returns or cancellations and 7,269 excluded rows. Positive sales value GBP 20,132,991.08. |
| 04 | UCI bank-additional-full processed, 41,188 rows. Random ROC AUC 0.805 and chronological ROC AUC 0.709. Duration excluded from predictors. |
| 05 | UCI Iranian Churn processed, 3,150 rows and 15.71% churn. Grouped profile split and feature sensitivity evaluated. |
| 06 | Configurable checks executed on 500 synthetic records. Rule summaries and chart generated. |
| 07 | Experiment simulation generated 10,000 observations per group. Estimated lift 0.0166, simulated power 0.7895, type I error 0.05, planned sample 10,330 per group. |
| 08 | Ten SQL queries executed against the synthetic casebook. 13 completed orders, eight customers and EUR 2,724 revenue. |

Project reports contain small generated outputs and charts. Raw UCI archives and
download receipts are kept under the ignored `data/raw/portfolio_0208/`
directory. Larger local outputs remain ignored. Source definitions, assumptions
and limitations are documented in the project READMEs and dictionaries.
Live source values can change between runs. Synthetic results illustrate
methods and do not describe real businesses.

## Website and reproduction

The static pages and chart assets are under `docs/`. Website smoke tests check
local links, navigation, images, stylesheets and agreement between reports and
generated pages. Public deployment and browser verification remain unconfirmed.
The repository does not contain a verified CV PDF.

Use the commands in each project README. To refresh snapshots and static pages
after running the workflows, run

```powershell
.\.venv\Scripts\python.exe -m portfolio_data.snapshots
.\.venv\Scripts\python.exe -m portfolio_data.site
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q tests/test_website_smoke.py
```
