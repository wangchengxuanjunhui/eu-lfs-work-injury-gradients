# -*- coding: utf-8 -*-
"""round-015 候选 2 · 欧洲 LFS 自报工伤的受教育程度与就业身份梯度
阶段 1 可行性数据核验脚本（只读官方缓存，不改任何稿件/台账/锁）。

输入：论文流水线/_src/round015_radar/_cache_eurostat/hsw_ac{1,8,11}.json
输出：论文流水线/阶段1-LFS教育梯度/stage1_lfs_check.json
"""
import json, sys, math
from pathlib import Path
from collections import Counter
from datetime import datetime

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
SRC = ROOT / "论文流水线" / "_src" / "round015_radar" / "_cache_eurostat"
OUT = ROOT / "论文流水线" / "阶段1-LFS教育梯度" / "stage1_lfs_check.json"
AGG = {"EU27_2020", "EU28", "EA19"}
YEARS = ["2007", "2013", "2020"]
NO_EMP_MISS = None


def med(xs):
    return float(np.median(xs)) if xs else None


def q(xs, p):
    return float(np.percentile(xs, p)) if xs else None


class Table:
    def __init__(self, name):
        d = json.loads((SRC / f"{name}.json").read_text(encoding="utf-8"))
        self.d = d
        self.name = name
        self.label = d["label"]
        self.updated = d.get("updated")
        self.names = list(d["dimension"].keys())
        self.cats = {}
        for k in self.names:
            idx = d["dimension"][k]["category"]["index"]
            self.cats[k] = list(idx.keys()) if isinstance(idx, dict) else list(range(idx))
        sizes = [len(self.cats[k]) for k in self.names]
        self.strides = []
        for i in range(len(sizes)):
            s = 1
            for j in range(i + 1, len(sizes)):
                s *= sizes[j]
            self.strides.append(s)
        self.value = d.get("value", {})
        self.status = d.get("status", {})

    def get(self, **kw):
        flat = 0
        for i, k in enumerate(self.names):
            v = kw.get(k, self.cats[k][0])
            flat += self.cats[k].index(v) * self.strides[i]
        return self.value.get(str(flat)), self.status.get(str(flat))

    def geos_countries(self):
        return [g for g in self.cats["geo"] if g not in AGG]


def flags_by_year(t, year, age="Y15-64", sex="T", extra_dim=None, extra_vals=None):
    c = Counter()
    for g in t.geos_countries():
        kw = dict(time=year, geo=g, sex=sex, age=age)
        if extra_dim:
            for ev in extra_vals:
                kw[extra_dim] = ev
                v, s = t.get(**kw)
                if v is not None:
                    c[s] += 1
        else:
            v, s = t.get(**kw)
            if v is not None:
                c[s] += 1
    return {str(k): v for k, v in c.items()}


res = {
    "generated": datetime.now().isoformat(timespec="seconds"),
    "source_dir": str(SRC),
    "aggregates_excluded": sorted(AGG),
    "tables": {},
}

# ---------------- hsw_ac1 : education ----------------
ac1 = Table("hsw_ac1")
res["tables"]["hsw_ac1"] = {
    "label": ac1.label,
    "updated": ac1.updated,
    "dims": {k: len(ac1.cats[k]) for k in ac1.names},
    "unit": "Percentage of persons employed and previously employed within 12 months reporting an accident at work in the last 12 months",
    "isced11": ac1.cats["isced11"],
    "age": ac1.cats["age"],
}

# EU27 values
eu = {}
for y in YEARS:
    eu[y] = {}
    for ed in ["TOTAL", "ED0-2", "ED3_4", "ED5-8"]:
        v, s = ac1.get(time=y, geo="EU27_2020", sex="T", age="Y15-64", isced11=ed)
        eu[y][ed] = {"value": v, "flag": s}
res["tables"]["hsw_ac1"]["eu27_y15_64_total_sex"] = eu

# coverage total by year
cov = {}
for y in YEARS:
    have, missing = [], []
    for g in ac1.geos_countries():
        v, s = ac1.get(time=y, geo=g, sex="T", age="Y15-64", isced11="TOTAL")
        (have if v is not None else missing).append(g)
    cov[y] = {"n_have_total": len(have), "missing": missing, "have": have,
              "flags_total": flags_by_year(ac1, y, extra_dim="isced11", extra_vals=["TOTAL"])}
res["tables"]["hsw_ac1"]["coverage_total"] = cov

# per-year paired ED0-2 vs ED5-8
edu_rows = {}
for y in YEARS:
    lows, highs, diffs, ratios = [], [], [], []
    detail = {}
    for g in ac1.geos_countries():
        lo, sl = ac1.get(time=y, geo=g, sex="T", age="Y15-64", isced11="ED0-2")
        hi, sh = ac1.get(time=y, geo=g, sex="T", age="Y15-64", isced11="ED5-8")
        if lo is not None and hi is not None:
            d = round(lo - hi, 4)
            r = round(lo / hi, 4) if hi > 0 else None
            lows.append(lo); highs.append(hi); diffs.append(d)
            if r is not None: ratios.append(r)
            detail[g] = {"ED0-2": lo, "ED5-8": hi, "diff_pp": d, "ratio": r,
                         "flag_low": sl, "flag_high": sh}
    edu_rows[y] = {
        "n_paired": len(detail),
        "n_low_gt_high": sum(1 for x in detail.values() if x["diff_pp"] > 0),
        "share_low_gt_high": round(100 * sum(1 for x in detail.values() if x["diff_pp"] > 0) / len(detail), 2) if detail else None,
        "median_low": med(lows), "median_high": med(highs),
        "median_diff_pp": med(diffs), "q1_diff_pp": q(diffs, 25), "q3_diff_pp": q(diffs, 75),
        "median_ratio": med(ratios),
        "detail": detail,
    }
res["tables"]["hsw_ac1"]["paired_low_vs_high"] = edu_rows

# also T sex ED5-8 missing list by year
miss_ed = {}
for y in YEARS:
    m = []
    for g in ac1.geos_countries():
        lo, _ = ac1.get(time=y, geo=g, sex="T", age="Y15-64", isced11="ED0-2")
        hi, _ = ac1.get(time=y, geo=g, sex="T", age="Y15-64", isced11="ED5-8")
        if lo is None or hi is None:
            m.append({"geo": g, "ED0-2": lo, "ED5-8": hi})
    miss_ed[y] = m
res["tables"]["hsw_ac1"]["missing_education_cells"] = miss_ed

# flags in ED cells by year (T sex, Y15-64)
flag_ed = {}
for y in YEARS:
    c = Counter()
    for g in ac1.geos_countries():
        for ed in ["TOTAL", "ED0-2", "ED3_4", "ED5-8"]:
            v, s = ac1.get(time=y, geo=g, sex="T", age="Y15-64", isced11=ed)
            if v is not None:
                c[str(s)] += 1
    flag_ed[y] = dict(c)
res["tables"]["hsw_ac1"]["flag_counts_ed_cells_T_Y15_64"] = flag_ed

# cross-wave paired change among countries with both years
def paired_change(a, b):
    common = sorted(set(edu_rows[a]["detail"]) & set(edu_rows[b]["detail"]))
    ch, diffs_a, diffs_b = [], [], []
    for g in common:
        da = edu_rows[a]["detail"][g]["diff_pp"]; db = edu_rows[b]["detail"][g]["diff_pp"]
        ch.append(round(db - da, 4)); diffs_a.append(da); diffs_b.append(db)
    n = len(ch)
    n_neg = sum(1 for x in ch if x < 0); n_pos = sum(1 for x in ch if x > 0); n_zero = sum(1 for x in ch if x == 0)
    # exact two-sided sign test on non-zero pairs
    m = n_neg + n_pos
    if m > 0:
        k = min(n_neg, n_pos)
        p = 2 * sum(math.comb(m, i) for i in range(0, k + 1)) / (2 ** m)
        p = min(1.0, p)
    else:
        p = None
    return {"from": a, "to": b, "n_paired": n, "median_gap_from": med(diffs_a), "median_gap_to": med(diffs_b),
            "median_change_pp": med(ch), "n_narrowed": n_neg, "n_widened": n_pos, "n_tied": n_zero,
            "sign_test_two_sided_p": round(p, 4) if p is not None else None,
            "countries": common}

res["tables"]["hsw_ac1"]["cross_wave_change"] = [
    paired_change("2007", "2013"), paired_change("2013", "2020"), paired_change("2007", "2020")
]

# EU27 by sex and age availability (value only)
sex_age = {}
for y in YEARS:
    d = {}
    for sex in ["T", "M", "F"]:
        d[sex] = {ed: ac1.get(time=y, geo="EU27_2020", sex=sex, age="Y15-64", isced11=ed)[0]
                  for ed in ["TOTAL", "ED0-2", "ED3_4", "ED5-8"]}
    sex_age[y] = {"Y15-64": d}
res["tables"]["hsw_ac1"]["eu27_by_sex"] = sex_age

# country availability for age Y15-34 and Y15-74 (paired ED)
for age in ["Y15-34", "Y15-74"]:
    n_by_year = {}
    for y in YEARS:
        n = 0
        for g in ac1.geos_countries():
            lo, _ = ac1.get(time=y, geo=g, sex="T", age=age, isced11="ED0-2")
            hi, _ = ac1.get(time=y, geo=g, sex="T", age=age, isced11="ED5-8")
            if lo is not None and hi is not None:
                n += 1
        n_by_year[y] = n
    res["tables"]["hsw_ac1"][f"paired_n_age_{age}"] = n_by_year

# ---------------- hsw_ac8 : professional status ----------------
ac8 = Table("hsw_ac8")
res["tables"]["hsw_ac8"] = {
    "label": ac8.label, "updated": ac8.updated,
    "dims": {k: len(ac8.cats[k]) for k in ac8.names},
    "wstatus": ac8.cats["wstatus"],
}
eu8 = {}
pair8 = {}
for y in YEARS:
    eu8[y] = {}
    for ws in ["EMP", "SAL", "SELF", "CFAM"]:
        v, s = ac8.get(time=y, geo="EU27_2020", sex="T", age="Y15-64", wstatus=ws)
        eu8[y][ws] = {"value": v, "flag": s}
    detail = {}
    for g in ac8.geos_countries():
        sa, ss = ac8.get(time=y, geo=g, sex="T", age="Y15-64", wstatus="SAL")
        se, se_f = ac8.get(time=y, geo=g, sex="T", age="Y15-64", wstatus="SELF")
        if sa is not None and se is not None:
            detail[g] = {"SAL": sa, "SELF": se, "diff_pp": round(sa - se, 4),
                         "flag_SAL": ss, "flag_SELF": se_f}
    diffs = [x["diff_pp"] for x in detail.values()]
    pair8[y] = {
        "n_paired": len(detail),
        "n_SAL_gt_SELF": sum(1 for x in detail.values() if x["diff_pp"] > 0),
        "share_SAL_gt_SELF": round(100 * sum(1 for x in detail.values() if x["diff_pp"] > 0) / len(detail), 2) if detail else None,
        "median_SAL": med([x["SAL"] for x in detail.values()]),
        "median_SELF": med([x["SELF"] for x in detail.values()]),
        "median_diff_pp": med(diffs),
        "detail": detail,
    }
res["tables"]["hsw_ac8"]["eu27"] = eu8
res["tables"]["hsw_ac8"]["paired_SAL_vs_SELF"] = pair8
res["tables"]["hsw_ac8"]["flag_counts_EMP_T_Y15_64"] = {y: flags_by_year(ac8, y, extra_dim="wstatus", extra_vals=["EMP", "SAL", "SELF"]) for y in YEARS}

# ---------------- hsw_ac11 : atypical working time ----------------
ac11 = Table("hsw_ac11")
res["tables"]["hsw_ac11"] = {
    "label": ac11.label, "updated": ac11.updated,
    "dims": {k: len(ac11.cats[k]) for k in ac11.names},
    "frequenc": ac11.cats["frequenc"], "age": ac11.cats["age"],
}
eu11 = {}
pair11 = {}
for y in YEARS:
    eu11[y] = {}
    for fr in ["TOTAL", "USU", "SMT", "NVR"]:
        v, s = ac11.get(time=y, geo="EU27_2020", sex="T", age="Y15-64", frequenc=fr)
        eu11[y][fr] = {"value": v, "flag": s}
    detail = {}
    for g in ac11.geos_countries():
        u, su = ac11.get(time=y, geo=g, sex="T", age="Y15-64", frequenc="USU")
        n, sn = ac11.get(time=y, geo=g, sex="T", age="Y15-64", frequenc="NVR")
        if u is not None and n is not None:
            detail[g] = {"USU": u, "NVR": n, "diff_pp": round(u - n, 4),
                         "flag_USU": su, "flag_NVR": sn}
    diffs = [x["diff_pp"] for x in detail.values()]
    pair11[y] = {
        "n_paired": len(detail),
        "n_USU_gt_NVR": sum(1 for x in detail.values() if x["diff_pp"] > 0),
        "share_USU_gt_NVR": round(100 * sum(1 for x in detail.values() if x["diff_pp"] > 0) / len(detail), 2) if detail else None,
        "median_USU": med([x["USU"] for x in detail.values()]),
        "median_NVR": med([x["NVR"] for x in detail.values()]),
        "median_diff_pp": med(diffs),
        "detail": detail,
    }
res["tables"]["hsw_ac11"]["eu27"] = eu11
res["tables"]["hsw_ac11"]["paired_USU_vs_NVR"] = pair11
res["tables"]["hsw_ac11"]["flag_counts_USU_NVR_T_Y15_64"] = {y: flags_by_year(ac11, y, extra_dim="frequenc", extra_vals=["USU", "SMT", "NVR"]) for y in YEARS}

# ---------------- summary assertions vs radar ----------------
summary = {
    "radar_check": {
        "ac1_countries_total": {y: cov[y]["n_have_total"] for y in YEARS},
        "eu27_2007": {"TOTAL": eu["2007"]["TOTAL"]["value"], "ED0-2": eu["2007"]["ED0-2"]["value"],
                      "ED3_4": eu["2007"]["ED3_4"]["value"], "ED5-8": eu["2007"]["ED5-8"]["value"]},
        "eu27_2013": {"TOTAL": eu["2013"]["TOTAL"]["value"], "ED0-2": eu["2013"]["ED0-2"]["value"],
                      "ED3_4": eu["2013"]["ED3_4"]["value"], "ED5-8": eu["2013"]["ED5-8"]["value"]},
        "eu27_2020": {"TOTAL": eu["2020"]["TOTAL"]["value"], "ED0-2": eu["2020"]["ED0-2"]["value"],
                      "ED3_4": eu["2020"]["ED3_4"]["value"], "ED5-8": eu["2020"]["ED5-8"]["value"]},
        "ac8_eu27_2020": {k: v["value"] for k, v in eu8["2020"].items()},
        "ac11_eu27_2020": {k: v["value"] for k, v in eu11["2020"].items()},
    }
}
# assertions
assert cov["2007"]["n_have_total"] == 30, cov["2007"]["n_have_total"]
assert cov["2013"]["n_have_total"] == 29, cov["2013"]["n_have_total"]
assert cov["2020"]["n_have_total"] == 30, cov["2020"]["n_have_total"]
assert eu["2007"]["TOTAL"]["value"] == 3.2 and eu["2007"]["ED0-2"]["value"] == 4.4 and eu["2007"]["ED5-8"]["value"] == 1.9
assert eu["2013"]["TOTAL"]["value"] == 2.8 and eu["2013"]["ED0-2"]["value"] == 3.7 and eu["2013"]["ED5-8"]["value"] == 1.8
assert eu["2020"]["TOTAL"]["value"] == 2.3 and eu["2020"]["ED0-2"]["value"] == 3.0 and eu["2020"]["ED5-8"]["value"] == 1.5
res["summary"] = summary

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

# console digest
print("== hsw_ac1 coverage ==", {y: cov[y]["n_have_total"] for y in YEARS})
print("EU27 edu:", {y: {k: eu[y][k]["value"] for k in ["TOTAL", "ED0-2", "ED3_4", "ED5-8"]} for y in YEARS})
for y in YEARS:
    e = edu_rows[y]
    print(f"edu paired {y}: n={e['n_paired']} low>high={e['n_low_gt_high']} ({e['share_low_gt_high']}%) "
          f"med low={e['median_low']} high={e['median_high']} diff={e['median_diff_pp']} ratio={e['median_ratio']} "
          f"Q1-Q3 diff={e['q1_diff_pp']}..{e['q3_diff_pp']}")
for c in res["tables"]["hsw_ac1"]["cross_wave_change"]:
    print("change", c["from"], "->", c["to"], "n=", c["n_paired"], "med gap", c["median_gap_from"], "->",
          c["median_gap_to"], "med change", c["median_change_pp"], "narrowed", c["n_narrowed"],
          "widened", c["n_widened"], "p=", c["sign_test_two_sided_p"])
print("flag ED cells:", flag_ed)
print("flags total by year:", {y: cov[y]["flags_total"] for y in YEARS})
print("missing ED 2020:", len(miss_ed["2020"]), [m["geo"] for m in miss_ed["2020"]])
print("ac8 flags:", res["tables"]["hsw_ac8"]["flag_counts_EMP_T_Y15_64"])
print("ac11 flags:", res["tables"]["hsw_ac11"]["flag_counts_USU_NVR_T_Y15_64"])
print("sex_age:", sex_age)
print("age avail:", {a: res["tables"]["hsw_ac1"][f"paired_n_age_{a}"] for a in ["Y15-34", "Y15-74"]})
print("ac8 eu27:", {y: {k: v["value"] for k, v in eu8[y].items()} for y in YEARS})
for y in YEARS:
    p = pair8[y]
    print(f"ac8 paired {y}: n={p['n_paired']} SAL>SELF={p['n_SAL_gt_SELF']} ({p['share_SAL_gt_SELF']}%) medSAL={p['median_SAL']} medSELF={p['median_SELF']} meddiff={p['median_diff_pp']}")
print("ac11 eu27:", {y: {k: v["value"] for k, v in eu11[y].items()} for y in YEARS})
for y in YEARS:
    p = pair11[y]
    print(f"ac11 paired {y}: n={p['n_paired']} USU>NVR={p['n_USU_gt_NVR']} ({p['share_USU_gt_NVR']}%) medUSU={p['median_USU']} medNVR={p['median_NVR']} meddiff={p['median_diff_pp']}")
print("OUT:", OUT, OUT.stat().st_size)
