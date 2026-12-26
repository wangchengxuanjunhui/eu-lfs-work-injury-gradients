# eu-lfs-work-injury-gradients

Educational, employment-status and atypical-working-time gradients in self-reported work-related injuries in Europe, based on the 2007, 2013 and 2020 EU Labour Force Survey (EU-LFS) ad hoc modules (hsw_ac1, hsw_ac8, hsw_ac11) and the European Statistics on Accidents at Work (ESAW, hsw_n2_01).

- Author: Chengxuan Wang, School of Safety Engineering, China University of Mining and Technology, Xuzhou 221116, Jiangsu, China (ORCID 0009-0002-9609-2968).
- Target journal: China Safety Science Journal (中国安全科学学报).
- Status: Manuscript v2 and the full reproducibility package have been synchronised. Gate B adversarial review v1 was completed by three independent vendors (DeepSeek, Zhipu GLM, Kimi); no P0 issue was sustained, and the nine P1 items, six P2 items and two observations from v1 were addressed in v2. Multi-vendor re-review of v2 is pending.

## Repository contents

| Path | Content |
|---|---|
| `manuscript/` | Chinese submission manuscript v2 (China Safety Science Journal source), STROBE checklist (Chinese), and numeric traceability document |
| `figures/` | Main figures 1 to 3 (PNG, 600 dpi) with source CSVs, bilingual captions, source manifest and figure verification JSON |
| `data/` | Derived panels from the public Eurostat tables: education panel (hsw_ac1), employment-status panel (hsw_ac8), atypical-working-time panel (hsw_ac11), ESAW country rates 2008-2024 (hsw_n2_01), `results_stage2.json`, analysis plan, data dictionary, results summary, Stage 2 verification JSON and Stage 1 check JSON |
| `scripts/` | Stage 1 feasibility check, Stage 2 panel build and analysis and verification, figure generation, number reconciliation v2, manuscript v2 builder, gate runner, Gate B prompt builder and vendor runner, repository creation and this sync script |
| `docs/` | Feasibility and novelty brief, innovation assessment, journal selection and scope alignment, journal self-citation verification, Gate B adversarial review record v1 with three vendor replies, manuscript v2 revision and verification record, quality gate report, v2 build check JSON, and number reconciliation JSON |

Print-ready 600 dpi TIFF copies of the figures are kept in the submission package and omitted here to keep the repository small. The PNG files carry the same 600 dpi content.

## Data sources

- Eurostat EU-LFS hsw_ac1 (persons reporting an accident at work by educational attainment level): https://doi.org/10.2908/HSW_AC1
- Eurostat EU-LFS hsw_ac8 (by professional status): https://doi.org/10.2908/HSW_AC8
- Eurostat EU-LFS hsw_ac11 (by atypical working time): https://doi.org/10.2908/HSW_AC11
- Eurostat ESAW hsw_n2_01 (non-fatal accidents at work by NACE Rev. 2 activity and sex): https://doi.org/10.2908/HSW_N2_01

Only published aggregate statistics are used. No individual-level data are included.

## Key data rules

- Main scope: sex total, age 15-64; education contrast ED0-2 vs ED5-8; employment-status contrast SAL vs SELF; atypical working time USU vs NVR.
- Country coverage: hsw_ac1 TOTAL covers 30 countries in 2007, 29 in 2013 and 30 in 2020. In 2020, 9 of the 30 covered countries lack ED0-2 or ED5-8, leaving 21 education-paired countries, with no imputation.
- All contrasts are within-country paired; medians, interquartile ranges and ratios are across countries.
- Country-cluster bootstrap uses 10,000 resamples with seed 20261226; direction consistency uses Wilson 95% intervals and exact two-sided sign tests.
- Tied countries do not enter sign tests, and the effective n is the number of non-tied paired countries.
- Flags: b break in time series, d definition differs, u low reliability, with bu or du for combined flags. All 2020 education cells in the 2020 paired countries carry b or bu flags, so cross-wave changes are exploratory.
- LFS self-reported percentages are compared with ESAW non-fatal incidence converted to percent (rate divided by 1,000) as a magnitude and ranking reference only, not as an equivalence test.

## Reproducibility note

The scripts were run in the author's local pipeline. They use absolute paths rooted at the local project directory and read inputs from the Stage 1 and Stage 2 directories; corresponding files are collected here under `data/`, `figures/` and `manuscript/`. Reported tables, figures and numbers match `data/results_stage2.json` and the derived panels, as documented in `manuscript/Numbers_traceability.md` and `docs/check_numbers_v02.json`.
