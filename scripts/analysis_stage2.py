# -*- coding: utf-8 -*-
"""round-015 候选 2 — 阶段 2 主分析
读取 阶段2-LFS教育梯度/ 下四张派生 CSV（由 build_stage2_panel.py 从官方 Eurostat 缓存生成），
计算 2020 横断面教育梯度主分析、2007/2013 对照、跨波变化、断点旗标敏感性、性别分层、
就业身份、非典型工时、年龄敏感性、ESAW 国家层对照，并输出 results_stage2.json。
"""
import csv, json, math
from pathlib import Path
from datetime import datetime

import numpy as np

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
OUT = ROOT / "论文流水线" / "阶段2-LFS教育梯度"
SEED = 20261226
NBOOT = 10000
rng = np.random.default_rng(SEED)
YEARS = ["2007", "2013", "2020"]
SEXES = ["T", "M", "F"]


def rd(name):
    with (OUT / name).open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def fnum(x):
    return None if x == "" or x is None else float(x)


def med(xs):
    return float(np.median(xs)) if len(xs) else None


def q(xs, p):
    return float(np.percentile(xs, p)) if len(xs) else None


def r4(x):
    return None if x is None else round(float(x), 4)


def rp(x):
    return None if x is None else round(float(x), 10)


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, c - h), min(1.0, c + h)]


def sign_test(n_pos, n_neg):
    m = n_pos + n_neg
    if m == 0:
        return None
    k = min(n_pos, n_neg)
    p = 2 * sum(math.comb(m, i) for i in range(0, k + 1)) / (2 ** m)
    return min(1.0, p)


def boot_ci(vals, fn, nboot=NBOOT):
    if not vals:
        return [None, None]
    arr = np.asarray(vals, dtype=float)
    n = len(arr)
    draws = rng.integers(0, n, size=(nboot, n))
    stats = np.array([fn(arr[d]) for d in draws])
    return [r4(np.percentile(stats, 2.5)), r4(np.percentile(stats, 97.5))]


def fn_median(a):
    return float(np.median(a))


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def spearman(x, y):
    if len(x) < 3:
        return None
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return round(num / den, 4) if den > 0 else None


def pearson(x, y):
    if len(x) < 2:
        return None
    mx, my = sum(x) / len(x), sum(y) / len(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return round(num / den, 4) if den > 0 else None


# ---------------------------------------------------------------- load panels
ac1_rows = rd("lfs_ac1_edu_panel.csv")
ac8_rows = rd("lfs_ac8_wstatus_panel.csv")
ac11_rows = rd("lfs_ac11_frequency_panel.csv")
esaw_rows = rd("esaw_n2_country_rates_2008_2024.csv")

countries = sorted({r["geo"] for r in ac1_rows if r["geo_type"] == "COUNTRY"})
geo_label = {r["geo"]: r["geo_label"] for r in ac1_rows}

A1 = {(r["year"], r["geo"], r["sex"], r["age"], r["isced11"]): (fnum(r["value"]), r["flag"])
      for r in ac1_rows}
A8 = {(r["year"], r["geo"], r["sex"], r["age"], r["wstatus"]): (fnum(r["value"]), r["flag"])
      for r in ac8_rows}
A11 = {(r["year"], r["geo"], r["sex"], r["age"], r["frequenc"]): (fnum(r["value"]), r["flag"])
       for r in ac11_rows}
ESAW = {(r["year"], r["geo"]): (fnum(r["nonfatal_rate_per100k"]), r["flag_nonfatal"],
                               fnum(r["fatal_rate_per100k"]), r["flag_fatal"])
        for r in esaw_rows if r["geo_type"] == "COUNTRY"}

res = {"generated": datetime.now().isoformat(timespec="seconds"),
       "seed": SEED, "nboot": NBOOT, "years": YEARS, "n_countries": len(countries)}


def edu_pair(year, sex="T", age="Y15-64"):
    out = {}
    for g in countries:
        lo, sl = A1.get((year, g, sex, age, "ED0-2"), (None, None))
        hi, sh = A1.get((year, g, sex, age, "ED5-8"), (None, None))
        if lo is not None and hi is not None:
            out[g] = {"ED0-2": lo, "ED5-8": hi, "diff_pp": round(lo - hi, 4),
                      "ratio": round(lo / hi, 4) if hi > 0 else None,
                      "flag_low": sl or "", "flag_high": sh or ""}
    return out


def edu_summary(detail):
    diffs = [v["diff_pp"] for v in detail.values()]
    los = [v["ED0-2"] for v in detail.values()]
    his = [v["ED5-8"] for v in detail.values()]
    ratios = [v["ratio"] for v in detail.values() if v["ratio"] is not None]
    n = len(detail)
    k = sum(1 for d in diffs if d > 0)
    return {
        "n_paired": n,
        "n_low_gt_high": k,
        "share_low_gt_high_pct": r4(100 * k / n) if n else None,
        "wilson_low_gt_high": [r4(x) for x in wilson(k, n)],
        "median_ED0_2": r4(med(los)), "median_ED5_8": r4(med(his)),
        "median_diff_pp": r4(med(diffs)),
        "q1_diff_pp": r4(q(diffs, 25)), "q3_diff_pp": r4(q(diffs, 75)),
        "min_diff_pp": r4(min(diffs)) if diffs else None,
        "max_diff_pp": r4(max(diffs)) if diffs else None,
        "median_ratio": r4(med(ratios)),
        "q1_ratio": r4(q(ratios, 25)), "q3_ratio": r4(q(ratios, 75)),
        "boot95_median_diff_pp": boot_ci(diffs, fn_median),
        "boot95_median_ratio": boot_ci(ratios, fn_median),
        "detail": detail,
    }


# ---------------------------------------------------------------- A. education
edu_by_year = {}
for y in YEARS:
    detail = edu_pair(y)
    s = edu_summary(detail)
    # ED3_4 middle ordering among countries with all three
    mono = 0
    n3 = 0
    mid_detail = {}
    for g in sorted(detail):
        mid, sm = A1.get((y, g, "T", "Y15-64", "ED3_4"), (None, None))
        if mid is not None:
            n3 += 1
            ok = detail[g]["ED0-2"] >= mid >= detail[g]["ED5-8"]
            if ok:
                mono += 1
            mid_detail[g] = {"ED3_4": mid, "flag_mid": sm or "",
                             "monotone_low_ge_mid_ge_high": ok,
                             "diff_mid_vs_high_pp": round(mid - detail[g]["ED5-8"], 4)}
    s["ed3_4"] = {"n_with_mid": n3, "n_monotone": mono,
                  "share_monotone_pct": r4(100 * mono / n3) if n3 else None,
                  "median_mid_vs_high_pp": r4(med([v["diff_mid_vs_high_pp"] for v in mid_detail.values()])),
                  "detail": {g: v for g, v in mid_detail.items()
                             if v["monotone_low_ge_mid_ge_high"] is False}}
    edu_by_year[y] = s
res["education"] = edu_by_year

# EU27 aggregate
res["education_eu27"] = {}
for y in YEARS:
    d = {}
    for ed in ["TOTAL", "ED3_4", "ED0-2", "ED5-8"]:
        v, f = A1.get((y, "EU27_2020", "T", "Y15-64", ed), (None, None))
        d[ed] = {"value": v, "flag": f or ""}
    d["diff_pp"] = round(d["ED0-2"]["value"] - d["ED5-8"]["value"], 4)
    d["ratio"] = round(d["ED0-2"]["value"] / d["ED5-8"]["value"], 4)
    res["education_eu27"][y] = d

# ---------------------------------------------------------------- B. cross-wave
def paired_change(a, b, sex="T", age="Y15-64"):
    da, db = edu_pair(a, sex, age), edu_pair(b, sex, age)
    common = sorted(set(da) & set(db))
    ch = [round(db[g]["diff_pp"] - da[g]["diff_pp"], 4) for g in common]
    fa = [da[g]["diff_pp"] for g in common]
    fb = [db[g]["diff_pp"] for g in common]
    n = len(common)
    n_neg = sum(1 for x in ch if x < 0)
    n_pos = sum(1 for x in ch if x > 0)
    n_zero = sum(1 for x in ch if x == 0)
    pb = sign_test(n_pos, n_neg)
    return {
        "from": a, "to": b, "sex": sex, "age": age, "n_paired": n,
        "median_gap_from": r4(med(fa)), "median_gap_to": r4(med(fb)),
        "median_change_pp": r4(med(ch)),
        "q1_change_pp": r4(q(ch, 25)), "q3_change_pp": r4(q(ch, 75)),
        "n_narrowed": n_neg, "n_widened": n_pos, "n_tied": n_zero,
        "share_narrowed_pct": r4(100 * n_neg / n) if n else None,
        "wilson_narrowed": [r4(x) for x in wilson(n_neg, n)],
        "sign_test_two_sided_p": rp(pb),
        "boot95_median_change_pp": boot_ci(ch, fn_median),
        "countries": common,
        "detail": {g: {"from": da[g]["diff_pp"], "to": db[g]["diff_pp"],
                       "change_pp": round(db[g]["diff_pp"] - da[g]["diff_pp"], 4),
                       "flag_from_low": da[g]["flag_low"], "flag_from_high": da[g]["flag_high"],
                       "flag_to_low": db[g]["flag_low"], "flag_to_high": db[g]["flag_high"]}
                   for g in common},
    }


res["cross_wave"] = [paired_change("2007", "2013"), paired_change("2013", "2020"),
                     paired_change("2007", "2020")]

# flag sensitivity
def is_flagged(flag, chars):
    return bool(flag) and any(c in flag for c in chars)


flag_sens = {}
for y in YEARS:
    d = edu_pair(y)
    table = {}
    for chars in ["b", "d", "u"]:
        fl = [g for g in d if is_flagged(d[g]["flag_low"], [chars]) or is_flagged(d[g]["flag_high"], [chars])]
        table[chars] = {"flagged": sorted(fl), "n_flagged": len(fl)}
    # clean subsets
    clean_all = [g for g in d if not (d[g]["flag_low"] or d[g]["flag_high"])]
    clean_nou = [g for g in d if not (is_flagged(d[g]["flag_low"], "udb") or is_flagged(d[g]["flag_high"], "udb"))]
    table["clean_any_flag"] = {
        "countries": sorted(clean_all), "n": len(clean_all),
        "summary": edu_summary({g: d[g] for g in clean_all}) if clean_all else None}
    table["clean_no_udb"] = {"countries": sorted(clean_nou), "n": len(clean_nou)}
    flag_sens[y] = table
# cross-wave sensitivity for 2007->2020: restrict to countries clean in 2007
d07, d20 = edu_pair("2007"), edu_pair("2020")
common = sorted(set(d07) & set(d20))
clean07 = [g for g in common if not (d07[g]["flag_low"] or d07[g]["flag_high"])]
ch_clean07 = [round(d20[g]["diff_pp"] - d07[g]["diff_pp"], 4) for g in clean07]
# also 2007->2013 restrict 2007 clean
d13 = edu_pair("2013")
common13 = sorted(set(d07) & set(d13))
clean07_13 = [g for g in common13 if not (d07[g]["flag_low"] or d07[g]["flag_high"])]
ch_clean07_13 = [round(d13[g]["diff_pp"] - d07[g]["diff_pp"], 4) for g in clean07_13]
flag_sens["cross_wave_restrict_2007_clean"] = {
    "2007_to_2020": {"countries": clean07, "n": len(clean07),
                     "median_change_pp": r4(med(ch_clean07)) if ch_clean07 else None,
                     "n_narrowed": sum(1 for x in ch_clean07 if x < 0),
                     "n_widened": sum(1 for x in ch_clean07 if x > 0),
                     "sign_test_two_sided_p": rp(sign_test(sum(1 for x in ch_clean07 if x > 0),
                                                         sum(1 for x in ch_clean07 if x < 0))) if ch_clean07 else None,
                     "detail": {g: {"change_pp": round(d20[g]["diff_pp"] - d07[g]["diff_pp"], 4)} for g in clean07}},
    "2007_to_2013": {"countries": clean07_13, "n": len(clean07_13),
                     "median_change_pp": r4(med(ch_clean07_13)) if ch_clean07_13 else None,
                     "n_narrowed": sum(1 for x in ch_clean07_13 if x < 0),
                     "n_widened": sum(1 for x in ch_clean07_13 if x > 0)},
}
res["flag_sensitivity"] = flag_sens

# ---------------------------------------------------------------- C. sex-stratified
sex_strat = {}
for y in YEARS:
    by_sex = {}
    for sx in SEXES:
        d = edu_pair(y, sex=sx)
        s = edu_summary(d)
        by_sex[sx] = {k: v for k, v in s.items() if k != "detail"}
        by_sex[sx]["countries"] = sorted(d)
    # paired M vs F gap
    dm, df = edu_pair(y, sex="M"), edu_pair(y, sex="F")
    common = sorted(set(dm) & set(df))
    gaps = [round(dm[g]["diff_pp"] - df[g]["diff_pp"], 4) for g in common]
    n_m_gt = sum(1 for x in gaps if x > 0)
    pb = sign_test(n_m_gt, sum(1 for x in gaps if x < 0))
    by_sex["male_minus_female"] = {
        "n_paired": len(common), "n_male_gt_female": n_m_gt,
        "share_male_gt_female_pct": r4(100 * n_m_gt / len(common)) if common else None,
        "wilson_male_gt_female": [r4(x) for x in wilson(n_m_gt, len(common))],
        "median_gap_male": r4(med([dm[g]["diff_pp"] for g in common])),
        "median_gap_female": r4(med([df[g]["diff_pp"] for g in common])),
        "median_difference_pp": r4(med(gaps)),
        "q1_difference_pp": r4(q(gaps, 25)), "q3_difference_pp": r4(q(gaps, 75)),
        "sign_test_two_sided_p": rp(pb),
        "boot95_median_difference_pp": boot_ci(gaps, fn_median),
        "detail": {g: {"male": dm[g]["diff_pp"], "female": df[g]["diff_pp"],
                       "diff": round(dm[g]["diff_pp"] - df[g]["diff_pp"], 4)} for g in common},
    }
    sex_strat[y] = by_sex
res["sex_stratified"] = sex_strat

res["sex_eu27"] = {}
for y in YEARS:
    res["sex_eu27"][y] = {}
    for sx in SEXES:
        lo, fl = A1.get((y, "EU27_2020", sx, "Y15-64", "ED0-2"), (None, None))
        hi, fh = A1.get((y, "EU27_2020", sx, "Y15-64", "ED5-8"), (None, None))
        res["sex_eu27"][y][sx] = {"ED0-2": lo, "ED5-8": hi,
                                  "diff_pp": round(lo - hi, 4) if lo is not None and hi is not None else None,
                                  "flag_low": fl or "", "flag_high": fh or ""}

# ---------------------------------------------------------------- D. employment status
emp = {"eu27": {}, "paired_SAL_vs_SELF": {}}
for y in YEARS:
    emp["eu27"][y] = {}
    for ws in ["EMP", "SAL", "SELF", "CFAM"]:
        v, f = A8.get((y, "EU27_2020", "T", "Y15-64", ws), (None, None))
        emp["eu27"][y][ws] = {"value": v, "flag": f or ""}
    detail = {}
    for g in countries:
        sa, ssa = A8.get((y, g, "T", "Y15-64", "SAL"), (None, None))
        se, sse = A8.get((y, g, "T", "Y15-64", "SELF"), (None, None))
        if sa is not None and se is not None:
            detail[g] = {"SAL": sa, "SELF": se, "diff_pp": round(sa - se, 4),
                         "ratio": round(sa / se, 4) if se > 0 else None,
                         "flag_SAL": ssa or "", "flag_SELF": sse or ""}
    diffs = [v["diff_pp"] for v in detail.values()]
    ratios = [v["ratio"] for v in detail.values() if v["ratio"] is not None]
    n = len(detail)
    k = sum(1 for d in diffs if d > 0)
    pb = sign_test(k, sum(1 for d in diffs if d < 0))
    clean = [g for g in detail if not (detail[g]["flag_SAL"] or detail[g]["flag_SELF"])]
    emp["paired_SAL_vs_SELF"][y] = {
        "n_paired": n, "n_SAL_gt_SELF": k,
        "share_SAL_gt_SELF_pct": r4(100 * k / n) if n else None,
        "wilson_SAL_gt_SELF": [r4(x) for x in wilson(k, n)],
        "median_SAL": r4(med([v["SAL"] for v in detail.values()])),
        "median_SELF": r4(med([v["SELF"] for v in detail.values()])),
        "median_diff_pp": r4(med(diffs)),
        "q1_diff_pp": r4(q(diffs, 25)), "q3_diff_pp": r4(q(diffs, 75)),
        "median_ratio": r4(med(ratios)),
        "sign_test_two_sided_p": rp(pb),
        "boot95_median_diff_pp": boot_ci(diffs, fn_median),
        "n_clean_no_flag": len(clean),
        "median_diff_pp_clean": r4(med([detail[g]["diff_pp"] for g in clean])) if clean else None,
        "detail": detail,
    }
    # SAL vs EMP where both
    det_emp = {}
    for g in countries:
        sa, ssa = A8.get((y, g, "T", "Y15-64", "SAL"), (None, None))
        em, sem = A8.get((y, g, "T", "Y15-64", "EMP"), (None, None))
        if sa is not None and em is not None:
            det_emp[g] = {"SAL": sa, "EMP": em, "diff_pp": round(sa - em, 4)}
    dd = [v["diff_pp"] for v in det_emp.values()]
    emp.setdefault("paired_SAL_vs_EMP", {})[y] = {
        "n_paired": len(det_emp), "n_SAL_gt_EMP": sum(1 for x in dd if x > 0),
        "median_diff_pp": r4(med(dd)),
        "sign_test_two_sided_p": rp(sign_test(sum(1 for x in dd if x > 0), sum(1 for x in dd if x < 0))),
    }
res["employment_status"] = emp

# ---------------------------------------------------------------- E. atypical working time
aty = {"eu27": {}, "paired": {}, "pairwise": {}}
for y in YEARS:
    aty["eu27"][y] = {}
    for fr in ["TOTAL", "USU", "SMT", "NVR"]:
        v, f = A11.get((y, "EU27_2020", "T", "Y15-64", fr), (None, None))
        aty["eu27"][y][fr] = {"value": v, "flag": f or ""}
    detail = {}
    for g in countries:
        vals = {}
        flags = {}
        for fr in ["USU", "SMT", "NVR"]:
            v, f = A11.get((y, g, "T", "Y15-64", fr), (None, None))
            vals[fr] = v
            flags[fr] = f or ""
        if vals["USU"] is not None and vals["NVR"] is not None:
            detail[g] = {"USU": vals["USU"], "SMT": vals["SMT"], "NVR": vals["NVR"],
                         "diff_USU_NVR_pp": round(vals["USU"] - vals["NVR"], 4),
                         "ratio_USU_NVR": round(vals["USU"] / vals["NVR"], 4) if vals["NVR"] > 0 else None,
                         "flag_USU": flags["USU"], "flag_SMT": flags["SMT"], "flag_NVR": flags["NVR"]}
    diffs = [v["diff_USU_NVR_pp"] for v in detail.values()]
    n = len(detail)
    k = sum(1 for x in diffs if x > 0)
    pb = sign_test(k, sum(1 for x in diffs if x < 0))
    clean = [g for g in detail if not (detail[g]["flag_USU"] or detail[g]["flag_NVR"])]
    aty["paired"][y] = {
        "n_paired": n, "n_USU_gt_NVR": k,
        "share_USU_gt_NVR_pct": r4(100 * k / n) if n else None,
        "wilson_USU_gt_NVR": [r4(x) for x in wilson(k, n)],
        "median_USU": r4(med([v["USU"] for v in detail.values()])),
        "median_SMT": r4(med([v["SMT"] for v in detail.values() if v["SMT"] is not None])),
        "median_NVR": r4(med([v["NVR"] for v in detail.values()])),
        "median_diff_pp": r4(med(diffs)),
        "q1_diff_pp": r4(q(diffs, 25)), "q3_diff_pp": r4(q(diffs, 75)),
        "median_ratio": r4(med([v["ratio_USU_NVR"] for v in detail.values() if v["ratio_USU_NVR"] is not None])),
        "sign_test_two_sided_p": rp(pb),
        "boot95_median_diff_pp": boot_ci(diffs, fn_median),
        "n_clean_no_flag": len(clean),
        "median_diff_pp_clean": r4(med([detail[g]["diff_USU_NVR_pp"] for g in clean])) if clean else None,
        "detail": detail,
    }
    # pairwise comparisons USU vs SMT and SMT vs NVR
    pw = {}
    for a, b in [("USU", "SMT"), ("SMT", "NVR")]:
        pairs = []
        for g in countries:
            va, _ = A11.get((y, g, "T", "Y15-64", a), (None, None))
            vb, _ = A11.get((y, g, "T", "Y15-64", b), (None, None))
            if va is not None and vb is not None:
                pairs.append(round(va - vb, 4))
        kk = sum(1 for x in pairs if x > 0)
        pw[f"{a}_vs_{b}"] = {
            "n_paired": len(pairs), "n_a_gt_b": kk,
            "share_a_gt_b_pct": r4(100 * kk / len(pairs)) if pairs else None,
            "median_diff_pp": r4(med(pairs)),
            "sign_test_two_sided_p": rp(sign_test(kk, sum(1 for x in pairs if x < 0))),
        }
    # monotone NVR < SMT < USU
    mono = [g for g, v in detail.items() if v["SMT"] is not None and v["NVR"] < v["SMT"] < v["USU"]]
    pw["monotone_NVR_SMT_USU"] = {"n_with_all3": sum(1 for v in detail.values() if v["SMT"] is not None),
                                  "n_monotone": len(mono),
                                  "share_monotone_pct": r4(100 * len(mono) / sum(1 for v in detail.values() if v["SMT"] is not None)) if detail else None,
                                  "countries": sorted(mono)}
    aty["pairwise"][y] = pw
res["atypical_time"] = aty

# ---------------------------------------------------------------- F. age sensitivity
age_sens = {}
for age in ["Y15-34", "Y15-74"]:
    by_year = {}
    for y in YEARS:
        d = edu_pair(y, sex="T", age=age)
        s = edu_summary(d)
        by_year[y] = {"n_paired": s["n_paired"], "n_low_gt_high": s["n_low_gt_high"],
                      "median_diff_pp": s["median_diff_pp"],
                      "median_ratio": s["median_ratio"],
                      "countries": sorted(d)}
    age_sens[age] = by_year
res["age_sensitivity"] = age_sens

# ---------------------------------------------------------------- G. ESAW comparison
esaw_cmp = {}
for y in ["2013", "2020"]:
    rows = []
    for g in countries:
        lfs, lfs_f = A1.get((y, g, "T", "Y15-64", "TOTAL"), (None, None))
        ed = edu_pair(y).get(g, {})
        if (y, g) in ESAW and ESAW[(y, g)][0] is not None:
            nf, nf_f, ft, ft_f = ESAW[(y, g)]
            items = {"geo": g, "lfs_total_pct": lfs, "lfs_flag": lfs_f or "",
                     "esaw_nonfatal_per100k": nf, "esaw_flag": nf_f or "",
                     "esaw_fatal_per100k": ft, "esaw_fatal_flag": ft_f or "",
                     "edu_gap_pp": ed.get("diff_pp")}
            if lfs is not None:
                items["ratio_lfs_to_esaw_pct"] = round(lfs / (nf / 1000.0), 4) if nf > 0 else None
            rows.append(items)
    with_lfs = [r for r in rows if r.get("lfs_total_pct") is not None and r["esaw_nonfatal_per100k"] > 0]
    ratios = [r["ratio_lfs_to_esaw_pct"] for r in with_lfs if r.get("ratio_lfs_to_esaw_pct") is not None]
    gaps = [r["edu_gap_pp"] for r in with_lfs if r.get("edu_gap_pp") is not None]
    with_gap = [r for r in with_lfs if r.get("edu_gap_pp") is not None]
    esaw_cmp[y] = {
        "n_esaw_countries": len(rows),
        "n_with_lfs_total": len(with_lfs),
        "median_lfs_total_pct": r4(med([r["lfs_total_pct"] for r in with_lfs])),
        "median_esaw_nonfatal_per100k": r4(med([r["esaw_nonfatal_per100k"] for r in with_lfs])),
        "median_ratio_lfs_to_esaw": r4(med(ratios)),
        "q1_ratio_lfs_to_esaw": r4(q(ratios, 25)), "q3_ratio_lfs_to_esaw": r4(q(ratios, 75)),
        "ratio_min": r4(min(ratios)) if ratios else None,
        "ratio_max": r4(max(ratios)) if ratios else None,
        "spearman_lfs_vs_esaw_nonfatal": spearman([r["lfs_total_pct"] for r in with_lfs],
                                                  [r["esaw_nonfatal_per100k"] for r in with_lfs]),
        "spearman_edu_gap_vs_esaw_nonfatal": spearman([r["edu_gap_pp"] for r in with_gap],
                                                       [r["esaw_nonfatal_per100k"] for r in with_gap]),
        "n_esaw_b_flag": sum(1 for r in rows if is_flagged(r["esaw_flag"], "b")),
        "detail": rows,
    }
res["esaw_comparison"] = esaw_cmp

# ---------------------------------------------------------------- H. EU27 total comparison
res["lfs_total_counts"] = {}
for y in YEARS:
    have = [g for g in countries if A1.get((y, g, "T", "Y15-64", "TOTAL"), (None, 0))[0] is not None]
    res["lfs_total_counts"][y] = {"n_countries": len(have), "countries": have}

OUT.joinpath("results_stage2.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                               encoding="utf-8")

# ---------------------------------------------------------------- digest
print("== coverage ==", {y: res["lfs_total_counts"][y]["n_countries"] for y in YEARS})
print("== education paired (T, Y15-64) ==")
for y in YEARS:
    e = edu_by_year[y]
    print(y, "n=", e["n_paired"], "low>high=", e["n_low_gt_high"], f"({e['share_low_gt_high_pct']}%)",
          "med lo=", e["median_ED0_2"], "hi=", e["median_ED5_8"], "diff=", e["median_diff_pp"],
          f"({e['q1_diff_pp']}..{e['q3_diff_pp']})", "ratio=", e["median_ratio"],
          f"({e['q1_ratio']}..{e['q3_ratio']})", "bootdiff=", e["boot95_median_diff_pp"],
          "ed3/4 n=", e["ed3_4"]["n_with_mid"], "mono=", e["ed3_4"]["n_monotone"])
for c in res["cross_wave"]:
    print("cw", c["from"], c["to"], "n=", c["n_paired"], c["median_gap_from"], "->", c["median_gap_to"],
          "change=", c["median_change_pp"], "boot=", c["boot95_median_change_pp"],
          "narrowed", c["n_narrowed"], "widened", c["n_widened"], "p=", c["sign_test_two_sided_p"])
print("== flag sensitivity ==")
for y in YEARS:
    t = flag_sens[y]
    print(y, {k: t[k]["n_flagged"] for k in ["b", "d", "u"]},
          "clean_any:", t["clean_any_flag"]["n"], t["clean_any_flag"]["countries"])
print("cw restrict 2007 clean:", flag_sens["cross_wave_restrict_2007_clean"]["2007_to_2020"]["n"],
      flag_sens["cross_wave_restrict_2007_clean"]["2007_to_2020"]["median_change_pp"],
      flag_sens["cross_wave_restrict_2007_clean"]["2007_to_2020"]["n_narrowed"],
      flag_sens["cross_wave_restrict_2007_clean"]["2007_to_2020"]["n_widened"],
      flag_sens["cross_wave_restrict_2007_clean"]["2007_to_2020"]["sign_test_two_sided_p"])
print("cw restrict 2007 clean ->2013:",
      flag_sens["cross_wave_restrict_2007_clean"]["2007_to_2013"])
print("== sex EU27 ==", res["sex_eu27"])
print("== sex paired ==")
for y in YEARS:
    s = sex_strat[y]
    print(y, {sx: (s[sx]["n_paired"], s[sx]["median_diff_pp"], s[sx]["median_ratio"]) for sx in SEXES},
          "M>F:", s["male_minus_female"]["n_male_gt_female"], "/", s["male_minus_female"]["n_paired"],
          "med diff", s["male_minus_female"]["median_difference_pp"],
          "boot", s["male_minus_female"]["boot95_median_difference_pp"],
          "p=", s["male_minus_female"]["sign_test_two_sided_p"])
print("== employment EU27 ==", {y: {k: v["value"] for k, v in emp["eu27"][y].items()} for y in YEARS})
for y in YEARS:
    p = emp["paired_SAL_vs_SELF"][y]
    print("SAL vs SELF", y, "n=", p["n_paired"], "SAL>SELF", p["n_SAL_gt_SELF"], p["share_SAL_gt_SELF_pct"],
          "med SAL", p["median_SAL"], "SELF", p["median_SELF"], "diff", p["median_diff_pp"],
          "boot", p["boot95_median_diff_pp"], "p=", p["sign_test_two_sided_p"],
          "clean n", p["n_clean_no_flag"], "clean diff", p["median_diff_pp_clean"])
print("== ac11 EU27 ==", {y: {k: v["value"] for k, v in aty["eu27"][y].items()} for y in YEARS})
for y in YEARS:
    p = aty["paired"][y]
    print("USU vs NVR", y, "n=", p["n_paired"], "USU>NVR", p["n_USU_gt_NVR"], p["share_USU_gt_NVR_pct"],
          "med USU", p["median_USU"], "SMT", p["median_SMT"], "NVR", p["median_NVR"],
          "diff", p["median_diff_pp"], "ratio", p["median_ratio"],
          "boot", p["boot95_median_diff_pp"], "p=", p["sign_test_two_sided_p"])
    print("   pairwise", y, aty["pairwise"][y]["USU_vs_SMT"], aty["pairwise"][y]["SMT_vs_NVR"],
          aty["pairwise"][y]["monotone_NVR_SMT_USU"])
print("== age sensitivity ==", {a: {y: (v["n_paired"], v["median_diff_pp"]) for y, v in age_sens[a].items()} for a in age_sens})
print("== ESAW ==")
for y in ["2013", "2020"]:
    e = esaw_cmp[y]
    print(y, "n_esaw", e["n_esaw_countries"], "n_lfs", e["n_with_lfs_total"],
          "med lfs", e["median_lfs_total_pct"], "med esaw", e["median_esaw_nonfatal_per100k"],
          "ratio med", e["median_ratio_lfs_to_esaw"], f"({e['q1_ratio_lfs_to_esaw']}..{e['q3_ratio_lfs_to_esaw']})",
          "spearman lfs-esaw", e["spearman_lfs_vs_esaw_nonfatal"],
          "spearman gap-esaw", e["spearman_edu_gap_vs_esaw_nonfatal"])
print("OUT:", OUT / "results_stage2.json", (OUT / "results_stage2.json").stat().st_size)
