# Projects 02–08 implementation and validation

## Baseline and scope

The starting branch was `main` at `34207cd00c53dc1fcf62f31f3fdfd85c92e85a70`.
The feature branch is `codex-projects-02-08-completion`. No tracked changes
were present at baseline. Existing untracked Phoenix, Tableau repair, career,
website and script files were retained and excluded from this delivery.
Project 01 was left unchanged. The feature delivery was integrated with the
newer remote main in an isolated worktree. The existing hosted homepage and
stylesheet were retained, with a link to the new case studies.

The baseline test collection initially encountered Windows Application Control
blocks on two scikit-learn DLLs. A subsequent run passed 54 tests with four
warnings. No Windows settings were changed.

## Executed workflows

| Project | Evidence | Focused tests |
| --- | --- | --- |
| 02 | World Bank Portugal indicators fetched live. Latest available 2025 GDP growth 1.88%, inflation 2.34%, modeled unemployment 6.16%. | 12 |
| 03 | UCI Online Retail workbook processed across both sheets. 1,037,151 sales, 22,951 returns or cancellations and 7,269 excluded rows. Positive sales value GBP 20,132,991.08. | 5 |
| 04 | UCI bank-additional-full processed, 41,188 rows. Random ROC AUC 0.805 and chronological ROC AUC 0.709. Duration excluded from predictors. | 4 |
| 05 | UCI Iranian Churn processed, 3,150 rows and 15.71% churn. Grouped profile split and leakage sensitivity evaluated. | 3 |
| 06 | Configurable checks executed on 500 synthetic records. Rule summaries and chart generated. | 6 |
| 07 | Experiment simulation generated 10,000 observations per group. Estimated lift 0.0166, simulated power 0.7895, type I error 0.05, planned sample 10,330 per group. | 6 |
| 08 | Ten SQL queries executed against the synthetic casebook. 13 completed orders, eight customers and EUR 2,724 revenue. | 3 |

Project reports contain small generated outputs and charts. Raw UCI archives and
download receipts are kept under the ignored `data/raw/portfolio_0208/`
directory. Larger local outputs remain ignored. Source definitions, assumptions
and limitations are documented in the project READMEs and dictionaries.

## Validation

The existing environment and a newly created virtual environment with
`requirements.txt` installed both passed the full suite with 71 tests and
11 warnings. Warnings include pandas/NumPy timedelta deprecations. The offline
smoke tests passed independently. All seven workflows were run locally.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

The static portfolio pages and chart assets are under `docs/`. They were
generated from the local reports. Hosting and a browser review of the deployed
site remain unverified. Review the feature branch diff and CI results before
merging. No Tableau publication or Project 01 changes are included.

## Reproduction

Use the commands in each project README. To refresh the small report snapshots
and static site after running the workflows, run

```powershell
.\.venv\Scripts\python.exe -m portfolio_data.snapshots
.\.venv\Scripts\python.exe -m portfolio_data.site
```

Live source values can change between runs. The bank workflow uses the
`bank-additional-full` variant, which differs from the older bank dataset.
Churn results use a grouped split to keep repeated primary profiles together.
Synthetic results illustrate methods and do not describe real businesses.

## Website follow-up

The case-study generator now renders CommonMark with tables and escaped raw
HTML. The shared case-study stylesheet supports narrow screens, keyboard focus,
and readable tables. Website smoke tests check local links, navigation, images,
stylesheets and agreement between reports and generated pages.

On Windows, Python 3.11.18 passed 74 full-suite tests and 4 website smoke tests.
Python 3.12.10 passed all 4 website smoke tests. Its full suite reported
70 passed and 4 failed because Windows Application Control blocked the
scikit-learn `_liblinear` DLL. No system policy was changed. The Linux
GitHub Actions matrix provides an independent check of both versions.
