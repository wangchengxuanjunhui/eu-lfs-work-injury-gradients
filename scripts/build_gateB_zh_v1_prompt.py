# -*- coding: utf-8 -*-
"""Build the Gate B adversarial review prompts (3 vendors, 3 roles) for the
Chinese submission manuscript v1 of round-015 candidate 2
(European EU-LFS self-reported work-related injuries: educational, employment
status and atypical working time gradients, 2007/2013/2020).
Target journal: 中国安全科学学报 (China Safety Science Journal)."""
import os

STAGE3 = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-LFS教育梯度"
MS = os.path.join(STAGE3, "Manuscript_zh_v1_中国安全科学学报.md")
OUT_DIR = STAGE3

COMMON = """You are a peer reviewer conducting a Gate B adversarial review for 中国安全科学学报 \
(China Safety Science Journal, ISSN 1003-3033; Chinese core journal: 北大中文核心, CSCD core, \
Ei Compendex, Scopus, 中国科技核心, 中国科技期刊卓越行动计划, 安全科学领域高质量科技期刊 T1; Chinese-language \
journal, no JCR/中科院 quartile; scope covers safety science theory and methods, safety technology \
and engineering, public safety and emergency management, disaster prevention and occupational \
health including occupational hazard identification and risk assessment; publishes domestic and \
international safety research with no geographic restriction). The manuscript below is the Chinese \
submission manuscript v1 prepared for 中国安全科学学报 under its Guide for Authors (2026-05-19 \
revision): research papers must be innovative and complete, length <= 7-8 A4 pages including tables, \
figures and references, double-column Word, Chinese abstract ~400 characters with 【目的】【方法】\
【结果】【结论】, English abstract ~300 words, 5-8 Chinese and English keywords, 10+ references in \
GB/T 7714-2015 numbered order of first appearance (first 3 authors then 等/et al., Chinese \
references give an English version), figures/tables with Chinese and English titles, at most 6 \
authors. The journal declined an earlier submission because the first author was an undergraduate, \
so this manuscript lists Weihua Yang as first author and Chengxuan Wang as second author and \
corresponding author (corresponding e-mail 16263597@cumt.edu.cn). Be concrete, terse, and \
evidence-grounded; do not invent literature or numbers. Respond in English; quote short Chinese \
phrases from the manuscript where useful.

STUDY SUMMARY: An ecological descriptive analysis of self-reported work-related injuries in Europe \
from three Eurostat EU Labour Force Survey (EU-LFS) ad hoc modules (2007, 2013, 2020). Data: \
hsw_ac1 (by educational attainment isced11: ED0-2 low, ED3_4 medium, ED5-8 high), hsw_ac8 (by \
professional status: EMP, SAL employees, SELF self-employed, CFAM family workers) and hsw_ac11 (by \
atypical working time: USU usually, SMT sometimes, NVR never) plus ESAW non-fatal incidence \
hsw_n2_01 (per 100,000 employed, NACE total, both sexes, 2013 and 2020). All three LFS tables \
updated 2024-01-03, unit PC_EMP_PREEMP_M12 (percentage of employed and recently employed persons \
reporting an accident at work in the last 12 months), annual frequency, 32 countries plus 3 \
aggregates (EU27_2020, EU28, EA19). Main analysis: sex TOTAL, age 15-64; within-country paired \
contrasts between ED0-2 and ED5-8, SAL and SELF, USU and NVR: median absolute difference (pp), \
median ratio, direction consistency with Wilson 95% CI, country-cluster bootstrap (10,000 \
resamples, seed 20261226), exact two-sided sign test, Spearman rank correlation; sensitivity: flag \
(b break in series, d definition differs, u low reliability) subsets, sex stratification, age \
15-34 and 15-74, pairwise USU-SMT-NVR ordering, ESAW country-level ratio and Spearman comparison. \
Analysis unit is country-year; no causal inference, no individual risk. Main results: 2020 \
educational paired countries 21/21 had ED0-2 > ED5-8 (100%, Wilson 0.8454-1.0000), median ED0-2 \
3.6% vs ED5-8 1.4%, median difference 2.1 pp (IQR 1.1-2.5, bootstrap 1.1-2.4), median ratio 2.449 \
(IQR 1.913-2.750, bootstrap 1.9167-2.5714); max Switzerland 7.1 pp (12.0 vs 4.9), min Hungary 0.7 \
pp (1.1 vs 0.4), then Luxembourg 4.9 (6.5 vs 1.6), Iceland 4.0 (5.3 vs 1.3), Greece 3.3 (4.2 vs \
0.9), France 2.8 (5.6 vs 2.8); ED3_4 ordering 17/21. 2007: 23/23 (100%, Wilson 0.8569-1.0000), \
4.4 vs 1.4, diff 2.6 (1.9-3.8, bootstrap 2.3-3.5), ratio 2.556 (1.942-3.833), ED3_4 19/23. 2013: \
21/21 (Wilson 0.8454-1.0000), 3.3 vs 1.6, diff 2.0 (1.4-2.6, bootstrap 1.5-2.4), ratio 2.029 \
(1.737-2.846), ED3_4 15/21. EU27 aggregate ED0-2 minus ED5-8: 2.5/1.9/1.5 pp (ED0-2 4.4/3.7/3.0, \
ED5-8 1.9/1.8/1.5, median ratio 2.316/2.056/2.000). Coverage: hsw_ac1 TOTAL 30/29/30 countries; \
educational paired 23/21/21; SAL/SELF paired 24/24/19; USU/NVR paired 25/25/26. 2020: 11 countries \
missing one educational group (Bulgaria, Estonia, Croatia, Latvia, Lithuania, Malta, Romania, \
Slovenia, Slovakia, UK, Turkey; only ED5-8 for Estonia, Latvia, Slovenia; only ED0-2 for Malta, \
Romania); hsw_ac1 TOTAL lacks UK and Turkey, 2013 lacks Germany, Netherlands, Iceland; 2007 lacks \
Switzerland, Turkey. Flags: 2007 12/23 education-paired countries have d or du, 8 have u/du/bu; 2013 \
5 have u, no d/b; 2020 all 21 education-paired countries have b or bu, 3 also u. Cross-wave paired \
change: 2007->2013 n=17 median -0.6 pp (IQR -0.8 to 0.1, bootstrap -0.8 to 0.1; 11 narrowed, 6 \
widened, p=0.3323); 2013->2020 n=17 -0.2 (-0.7 to 0.4; 10/7, p=0.6291); 2007->2020 n=19 -0.5 \
(-1.5 to -0.1, bootstrap -1.4 to -0.1; 15 narrowed, 2 widened, 2 flat, 78.95% Wilson \
0.5667-0.9149, p=0.00235). Flag-clean subset: 2007 n=11 11/11 diff 2.6; 2013 n=16 16/16 diff 2.25; \
2020 no clean subset; 2007->2020 flag-clean n=10 -1.05 (8/1/1, p=0.0391); 2007->2013 flag-clean \
n=10 -0.4 (7/3/0). Sex stratification EU27: male diff 3.5/2.5/1.9, female 1.0/1.0/0.8; paired \
male-minus-female median 2.5/2.8/2.25, countries male>female 14/15 (p=0.000977), 15/15 \
(p=6.10e-05), 12/12 (p=0.000488); 2020 female 9/12 (75%) direction consistent, male 17/17 (100%), \
median diff male 2.7 vs female 1.1 pp. Age: 15-34 paired 15/14/14, median diff 2.8/2.4/2.0; 15-74 \
no paired values in 2007/2013, 2020 22/22 median diff 2.0. Employment status: EU27 SAL \
3.4/3.2/2.4 vs SELF 2.6/2.5/1.9; paired SAL>SELF 10/24 (41.67%, median diff -0.2, p=0.6776), \
13/24 (54.17%, +0.15, p=0.5235), 7/19 (36.84%, -0.3, IQR -0.9 to 0.5, bootstrap -0.9 to 0.4, \
p=0.4807); flag-clean medians -0.05/-0.05/0.0; SAL vs EMP text reports 13/30 (p=0.2632), 18 \
countries in 2013 (median +0.1, p=0.00149), 9 countries in 2020 (median 0.0, p=1.0). Atypical \
working time: EU27 USU 3.8/3.7/3.1, SMT 3.0/2.8/2.1, NVR 2.6/2.4/2.0; USU>NVR 25/25 (100%, median \
1.2, bootstrap 1.0-2.0, p=5.96e-08), 24/25 (96.00%, 1.3, 0.9-1.7, p=1.55e-06), 25/26 (96.15%, \
1.15, IQR 0.7-1.7, bootstrap 0.7-1.65, p=8.05e-07); median ratio 1.600/1.605/1.785; flag-clean \
1.1/1.35/1.15; 2020 pairwise USU>SMT 17/24 (70.83%, +0.9, p=0.0347), SMT>NVR 17/23 (73.91%, +0.5, \
p=0.0169); full NVR<SMT<USU order 12/23, 16/23, 11/23 (47.83% in 2020). ESAW comparison: 2013 31 \
ESAW countries, 28 paired, LFS median 2.2%, ESAW median 918.14/100k, ratio median 2.157 (IQR \
1.532-4.502, range 0.891 Spain to 18.078 Romania), Spearman LFS-ESAW 0.6823, education-diff-ESAW \
0.4454, 1 ESAW country with b flag; 2020 30 ESAW countries, 30 paired, LFS median 1.85%, ESAW \
777.59, ratio median 2.434 (IQR 1.365-4.367, range 0.803 Slovenia to 19.913 Greece), Spearman \
0.5789 and 0.0976, 29 with b flag. All deterministic Python 3.14; analysis plan and data \
dictionary pre-locked in the stage 2 directory; no undeclared multiple testing.

MANUSCRIPT METADATA: 268 lines, 42,952 bytes, 24,730 characters (22,764 non-space), title 65 Chinese \
characters, Chinese abstract 553 characters including 304 Chinese characters (four elements), \
English abstract 318 words, 6 Chinese and English keywords (first: 安全工程), 5 main tables \
(Table 1 education three waves; Table 2 cross-wave changes and flag sensitivity; Table 3 sex and \
age stratification; Table 4 employment status and atypical hours; Table 5 ESAW comparison) and 3 \
main figures (Figure 1 paired dumbbell of 21 countries 2020 with flags; Figure 2 median diffs by \
wave + 2007->2020 changes; Figure 3 panel a EU27 vs paired medians for SAL-SELF and USU-NVR, \
panel b LFS vs ESAW log-log scatter 2013/2020), 17 references in first-appearance order with 3 \
journal self-citations ([10] 李显等 2024, [11] 焦宇等 2024, [12] 李敏等 2024), 8 English research \
articles + 4 Eurostat data DOIs + STROBE statement [17]. Declarations section in body: ethics, \
data & code availability ("stored in the author project directory, available from the \
corresponding author on request" - no public repository link yet), competing interests none, \
funding none, author contributions, AI-use disclosure. Authors: Weihua Yang (first) and Chengxuan \
Wang (second, corresponding), School of Safety Engineering, China University of Mining and \
Technology. NOT YET DONE for this candidate and planned as immediate next steps: double-column \
Word/PDF typesetting and author information page for 中国安全科学学报; Gate A page-by-page visual \
check; Gate C mechanical check; public repository; copyright transfer agreement signatures. Gate \
evidence so far: Numbers_traceability.md with 106 assertions PASS 0 FAIL; STROBE checklist 34 \
subitems: 30 applicable, 29 Reported (96.67%), 1 Partial (13c no flow diagram), 4 N/A; \
writing_check pass (0 quotes/dashes/semicolons); gate_text FAIL 0 / WARN 0; writing-gate PASS (AI \
rate 49.1 low, 2 defensive hits non-blocking); paper_quality_gate 92/100 FAIL, the single FAIL \
being this Gate B review report not yet generated; innovation self-assessment 34/40; figures \
verified 600 dpi PNG + TIFF with source CSV and captions matching manuscript; two observations \
already recorded: Chinese abstract 304 Chinese chars / 553 chars, English abstract 318 words; the \
2.5 sentence on SAL vs EMP reports only "18 countries in 2013" and "9 countries in 2020" without \
stating the denominator or how many countries had SAL>EMP.

INSTRUCTIONS:
1. Answer the FOUR gate questions explicitly, each in 2-4 sentences:
   1. Contribution in one sentence: is it supported by the evidence actually shown?
   2. How much stronger is it than the simplest reasonable benchmark (e.g., a plain table of the \
raw Eurostat hsw_ac1/hsw_ac8/hsw_ac11 percentages, the EU27 aggregate differences that the \
manuscript itself reports, or sorting countries by the raw 2020 percentage), and does the main \
analysis contain the appropriate comparison?
   3. Do the conclusions exceed what the evidence supports (especially any causal, policy, \
"first", "prevention priority", ranking, "stable gradient", trend, or under-reporting claim)?
   4. Would 中国安全科学学报 send it for review / accept its scope, and what would reviewers \
demand? Consider that this is a European multi-country ecological analysis of Eurostat aggregate \
tables in a Chinese safety journal, with no China data except three journal self-citations.
2. List problems as P0 (must fix before submission; fatal to credibility or journal acceptance), \
P1 (should fix; material weakness), P2 (optional improvement), each item tight and concrete. If \
there is no P0, say so explicitly.
3. Check the manuscript against its own reported evidence: abstract numbers vs text vs Tables 1-5; \
country counts (30/29/30 TOTAL, 23/21/21 education pairs, 24/24/19 SAL/SELF, 25/25/26 USU/NVR, and \
the 11 countries missing an educational group in 2020 while TOTAL coverage is 30 - check whether \
UK/Turkey are double-counted or whether 30-11=21 holds); medians, IQRs, Wilson CI arithmetic, \
bootstrap intervals, median-ratio vs ratio-of-medians labeling; sign-test p values (e.g., 15/2/2 in \
n=19, 14/15, 15/15, 12/12, 25/25, 24/25, 25/26, 17/24, 17/23); Spearman values; ESAW ratio \
arithmetic (rate/1000); flag counts; EU27 aggregate differences; cross-wave table consistency; \
the SAL vs EMP sentence in 2.5 (which has no explicit numerator); reference numbering and \
self-citation placement; whether the missing public repository link and the unstated page length \
of the manuscript matter for 中国安全科学学报 submission.
4. Do NOT invent literature or numbers. Quote short Chinese phrases where useful.
5. Finally give: Verdict = Accept / Minor revision / Major revision / Reject (before submission), \
and the top 3 concrete fixes (or state that no further mandatory fix is needed).

Keep the whole answer under 1400 words. Required structure:
## Answers to four gate questions
## Problems (P0 / P1 / P2)
## Verdict
## Top 3 fixes

--- MANUSCRIPT (Chinese submission manuscript v1, 中国安全科学学报) ---
"""

ROLE_HEAD = {
    "deepseek": """ROLE ASSIGNMENT: You are the ADVERSARIAL reviewer. Your primary job is to attack the manuscript: \
try to refute its main claims, question the data and definitions (ecological design, self-reported \
outcome, flag comparability across waves, EU27 aggregate vs country pairs), identify fatal flaws \
and overclaims, and test whether it deserves publication in 中国安全科学学报. Be skeptical but \
fair; every objection must cite the manuscript text or numbers.\n\n""",
    "zhipu": """ROLE ASSIGNMENT: You are the VERIFICATION reviewer. Your primary job is to audit internal coherence: \
check abstract numbers against text and Tables 1-5, country counts and sums, medians and IQRs, \
Wilson CIs, bootstrap intervals, sign-test p values, Spearman correlations, ESAW ratio arithmetic, \
flag counts, sample/count consistency, reference numbering and self-citations, and whether the \
journal's requirements (abstract length, keywords 5-8, 10+ references, 7-8 pages) are met. Report \
any mismatch you can verify from the text; do not invent numbers.\n\n""",
    "kimi": """ROLE ASSIGNMENT: You are an INDEPENDENT third-vendor reviewer. Give a fresh, balanced assessment of \
the study's contribution, validity, and fit to 中国安全科学学报, focusing on whether the \
country-paired multi-wave gradient measurement and the LFS-vs-ESAW alignment are a genuine, \
non-trivial addition over the raw Eurostat tables, and whether the study meets the journal's scope \
and quality expectations.\n\n""",
}


def build():
    ms = open(MS, encoding="utf-8").read()
    for role, head in ROLE_HEAD.items():
        prompt = head + COMMON + ms
        out = os.path.join(OUT_DIR, "gateB_zh_v1_prompt_%s.txt" % role)
        open(out, "w", encoding="utf-8").write(prompt)
        print(role, "prompt chars", len(prompt), "->", out)
    print("manuscript chars", len(ms))


if __name__ == "__main__":
    build()
