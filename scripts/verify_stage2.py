# -*- coding: utf-8 -*-
"""round-015 候选 2 — 阶段 2 独立核验脚本
不读取 build_stage2_panel.py 或 analysis_stage2.py 的中间变量，直接从官方原始 JSON 缓存
重新计算关键统计量并与阶段 2 派生 CSV 与 results_stage2.json 逐项断言。
"""
import csv, json, math
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
PIPE = ROOT / "论文流水线"
RAW = PIPE / "_src" / "round015_radar" / "_cache_eurostat"
ESAW_DIR = PIPE / "阶段1-Eurostat事故趋同" / "_cache"
OUT = PIPE / "阶段2-LFS教育梯度"
YEARS = ["2007", "2013", "2020"]

checks = []


def chk(cond, msg):
    checks.append({"ok": bool(cond), "msg": msg})
    if not cond:
        raise AssertionError(msg)


def flat_get(d, kw):
    """独立实现：按 ESTAT JSON-stat 维度顺序展开整数索引。"""
    dims = d["id"]
    sizes = d["size"]
    total = 1
    for s in sizes:
        total *= s
    flat = 0
    for i, k in enumerate(dims):
        idx = d["dimension"][k]["category"]["index"]
        if isinstance(idx, list):
            pos = idx.index(kw[k])
        else:
            pos = idx[kw[k]]
        stride = 1
        for j in range(i + 1, len(dims)):
            stride *= sizes[j]
        flat += pos * stride
    return d.get("value", {}).get(str(flat)), d.get("status", {}).get(str(flat))


def med(xs):
    xs = sorted(xs)
    n = len(xs)
    return (xs[n // 2 - 1] + xs[n // 2]) / 2 if n % 2 == 0 else float(xs[n // 2])


def pct(xs, p):
    # numpy linear interpolation equivalent
    xs = sorted(xs)
    n = len(xs)
    pos = (n - 1) * p / 100.0
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(xs[lo])
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)


def sign_p(a, b):
    m = a + b
    k = min(a, b)
    p = 2 * sum(math.comb(m, i) for i in range(k + 1)) / (2 ** m)
    return min(1.0, p)


def wilson(k, n):
    z = 1.959963984540054
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: (xs[i], i))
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
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return round(num / den, 4)


R1 = json.loads((RAW / "hsw_ac1.json").read_text(encoding="utf-8"))
R8 = json.loads((RAW / "hsw_ac8.json").read_text(encoding="utf-8"))
R11 = json.loads((RAW / "hsw_ac11.json").read_text(encoding="utf-8"))
E1 = json.loads((ESAW_DIR / "hsw_n2_01_RT_INC_TOTAL_T.json").read_text(encoding="utf-8"))
E2 = json.loads((ESAW_DIR / "hsw_n2_02_RT_INC_TOTAL.json").read_text(encoding="utf-8"))
R = json.loads((OUT / "results_stage2.json").read_text(encoding="utf-8"))

# ---------- 1. raw table shapes ----------
chk(len(R1["value"]) == 4340, "ac1 非空值 4340")
chk(len(R8["value"]) == 3518, "ac8 非空值 3518")
chk(len(R11["value"]) == 1305, "ac11 非空值 1305")
chk(R1["dimension"]["freq"]["category"]["index"]["A"] == 0, "ac1 freq 维度为 A")
chk(sorted(R1["dimension"]["time"]["category"]["index"].keys()) == ["2007", "2013", "2020"], "ac1 三个年份")

AGG = {"EU27_2020", "EU28", "EA19", "EU27_2007", "EU15"}
GEO1 = list(R1["dimension"]["geo"]["category"]["index"].keys())
COUNTRIES = [g for g in GEO1 if g not in AGG]


def raw1(y, g, sex, age, ed):
    return flat_get(R1, dict(freq="A", sex=sex, age=age, isced11=ed,
                             unit="PC_EMP_PREEMP_M12", geo=g, time=y))


def raw8(y, g, sex, age, ws):
    return flat_get(R8, dict(freq="A", sex=sex, age=age, wstatus=ws,
                             unit="PC_EMP_PREEMP_M12", geo=g, time=y))


def raw11(y, g, sex, age, fr):
    return flat_get(R11, dict(freq="A", sex=sex, frequenc=fr, age=age,
                              unit="PC_EMP_PREEMP_M12", geo=g, time=y))


# ---------- 2. panel CSV vs raw ----------
ac1_csv = list(csv.DictReader((OUT / "lfs_ac1_edu_panel.csv").open(encoding="utf-8-sig")))
n_raw_cells = 0
for y in YEARS:
    for g in GEO1:
        for sx in ["T", "M", "F"]:
            for age in ["Y15-64", "Y15-34", "Y15-74"]:
                for ed in ["TOTAL", "ED0-2", "ED3_4", "ED5-8"]:
                    v, s = raw1(y, g, sx, age, ed)
                    if v is not None:
                        n_raw_cells += 1
chk(n_raw_cells == len(ac1_csv), f"ac1 面板行数等于原始非空格 {n_raw_cells} == {len(ac1_csv)}")
by_key = {(r["year"], r["geo"], r["sex"], r["age"], r["isced11"]): r for r in ac1_csv}
bad = 0
for (y, g, sx, age, ed), r in by_key.items():
    v, s = raw1(y, g, sx, age, ed)
    if v is None or abs(float(r["value"]) - v) > 1e-9 or r["flag"] != (s or ""):
        bad += 1
chk(bad == 0, "ac1 面板逐格值与旗标与原始一致")
chk(sum(1 for r in ac1_csv if r["geo_type"] == "COUNTRY") ==
    sum(1 for y in YEARS for g in COUNTRIES for sx in ["T", "M", "F"]
        for age in ["Y15-64", "Y15-34", "Y15-74"] for ed in ["TOTAL", "ED0-2", "ED3_4", "ED5-8"]
        if raw1(y, g, sx, age, ed)[0] is not None), "ac1 国家行数一致")

ac8_csv = list(csv.DictReader((OUT / "lfs_ac8_wstatus_panel.csv").open(encoding="utf-8-sig")))
n8 = sum(1 for y in YEARS for g in GEO1 for sx in ["T", "M", "F"]
         for age in ["Y15-64", "Y15-34", "Y15-74"] for ws in ["EMP", "SAL", "SELF", "CFAM"]
         if raw8(y, g, sx, age, ws)[0] is not None)
chk(n8 == len(ac8_csv) == 1590, f"ac8 面板行数一致 {n8}")
bad8 = 0
for r in ac8_csv:
    v, s = raw8(r["year"], r["geo"], r["sex"], r["age"], r["wstatus"])
    if v is None or abs(float(r["value"]) - v) > 1e-9 or r["flag"] != (s or ""):
        bad8 += 1
chk(bad8 == 0, "ac8 面板逐格值与旗标一致")

ac11_csv = list(csv.DictReader((OUT / "lfs_ac11_frequency_panel.csv").open(encoding="utf-8-sig")))
n11 = sum(1 for y in YEARS for g in GEO1 for sx in ["T", "M", "F"]
          for age in ["Y15-64", "Y15-74"] for fr in ["TOTAL", "USU", "SMT", "NVR"]
          if raw11(y, g, sx, age, fr)[0] is not None)
chk(n11 == len(ac11_csv) == 1305, f"ac11 面板行数一致 {n11}")
bad11 = 0
for r in ac11_csv:
    v, s = raw11(r["year"], r["geo"], r["sex"], r["age"], r["frequenc"])
    if v is None or abs(float(r["value"]) - v) > 1e-9 or r["flag"] != (s or ""):
        bad11 += 1
chk(bad11 == 0, "ac11 面板逐格值与旗标一致")

# ---------- 3. education paired from raw ----------
def pair_raw(y, sex="T", age="Y15-64"):
    out = {}
    for g in COUNTRIES:
        lo, sl = raw1(y, g, sex, age, "ED0-2")
        hi, sh = raw1(y, g, sex, age, "ED5-8")
        if lo is not None and hi is not None:
            out[g] = (lo, hi, round(lo - hi, 4), round(lo / hi, 4), sl or "", sh or "")
    return out


for y in YEARS:
    p = pair_raw(y)
    diffs = [v[2] for v in p.values()]
    ratios = [v[3] for v in p.values()]
    k = sum(1 for d in diffs if d > 0)
    ej = R["education"][y]
    chk(ej["n_paired"] == len(p), f"{y} 教育配对数 {len(p)}")
    chk(ej["n_low_gt_high"] == k, f"{y} 低教育高于高教育计数 {k}")
    chk(abs(ej["median_diff_pp"] - med(diffs)) < 1e-4, f"{y} 中位差 {med(diffs)}")
    chk(abs(ej["q1_diff_pp"] - pct(diffs, 25)) < 1e-4, f"{y} Q1 差")
    chk(abs(ej["q3_diff_pp"] - pct(diffs, 75)) < 1e-4, f"{y} Q3 差")
    chk(abs(ej["median_ratio"] - med(ratios)) < 1e-4, f"{y} 中位比 {med(ratios)}")
    chk(abs(ej["median_ED0_2"] - med([v[0] for v in p.values()])) < 1e-6, f"{y} 低教育中位")
    chk(abs(ej["median_ED5_8"] - med([v[1] for v in p.values()])) < 1e-6, f"{y} 高教育中位")
    chk(ej["min_diff_pp"] == min(diffs) and ej["max_diff_pp"] == max(diffs), f"{y} 差极值")
    chk(ej["wilson_low_gt_high"] == wilson(k, len(p)), f"{y} Wilson 区间")
    # bootstrap CI sanity: within [min,max] and contains median
    ci = ej["boot95_median_diff_pp"]
    chk(min(diffs) <= ci[0] <= med(diffs) <= ci[1] <= max(diffs), f"{y} bootstrap 中位差区间合理 {ci}")

# headline exact numbers
chk(R["education"]["2020"]["n_paired"] == 21 and R["education"]["2020"]["median_diff_pp"] == 2.1, "2020 n21 中位差 2.1")
chk(R["education"]["2020"]["median_ratio"] == 2.449, "2020 中位比 2.449")
chk(R["education"]["2013"]["n_paired"] == 21 and R["education"]["2013"]["median_diff_pp"] == 2.0, "2013 n21 中位差 2.0")
chk(R["education"]["2007"]["n_paired"] == 23 and R["education"]["2007"]["median_diff_pp"] == 2.6, "2007 n23 中位差 2.6")
# max gap 2020 CH 7.1
p20 = pair_raw("2020")
chk(max(p20, key=lambda g: p20[g][2]) == "CH" and p20["CH"][2] == 7.1, "2020 最大差瑞士 7.1")
chk(min(p20, key=lambda g: p20[g][2]) == "HU" and p20["HU"][2] == 0.7, "2020 最小差匈牙利 0.7")

# EU27 values
for y, lo, hi, tot in [("2007", 4.4, 1.9, 3.2), ("2013", 3.7, 1.8, 2.8), ("2020", 3.0, 1.5, 2.3)]:
    chk(raw1(y, "EU27_2020", "T", "Y15-64", "ED0-2")[0] == lo, f"EU27 {y} ED0-2 {lo}")
    chk(raw1(y, "EU27_2020", "T", "Y15-64", "ED5-8")[0] == hi, f"EU27 {y} ED5-8 {hi}")
    chk(raw1(y, "EU27_2020", "T", "Y15-64", "TOTAL")[0] == tot, f"EU27 {y} TOTAL {tot}")
    chk(abs(R["education_eu27"][y]["diff_pp"] - (lo - hi)) < 1e-6, f"EU27 {y} 差")
    chk(abs(R["education_eu27"][y]["ratio"] - round(lo / hi, 4)) < 1e-6, f"EU27 {y} 比")

# ---------- 4. cross-wave signed test ----------
for cw in R["cross_wave"]:
    a, b = cw["from"], cw["to"]
    pa, pb_ = pair_raw(a), pair_raw(b)
    common = sorted(set(pa) & set(pb_))
    ch = [round(pb_[g][2] - pa[g][2], 4) for g in common]
    chk(cw["n_paired"] == len(common), f"跨波 {a}->{b} 配对数 {len(common)}")
    chk(abs(cw["median_change_pp"] - med(ch)) < 1e-4, f"跨波 {a}->{b} 中位变化")
    nn = sum(1 for x in ch if x < 0)
    np_ = sum(1 for x in ch if x > 0)
    chk(cw["n_narrowed"] == nn and cw["n_widened"] == np_, f"跨波 {a}->{b} 收窄与扩大计数")
    chk(abs(cw["sign_test_two_sided_p"] - sign_p(np_, nn)) < 1e-9, f"跨波 {a}->{b} 符号检验 p")
    ci = cw["boot95_median_change_pp"]
    chk(min(ch) <= ci[0] <= med(ch) <= ci[1] <= max(ch), f"跨波 {a}->{b} bootstrap 区间合理")
chk(R["cross_wave"][2]["n_paired"] == 19 and R["cross_wave"][2]["median_change_pp"] == -0.5, "2007->2020 中位变化 -0.5")
chk(R["cross_wave"][2]["n_narrowed"] == 15 and R["cross_wave"][2]["n_widened"] == 2, "2007->2020 15 收窄 2 扩大")
chk(R["cross_wave"][0]["n_paired"] == 17 and R["cross_wave"][0]["median_change_pp"] == -0.6, "2007->2013 n17 -0.6")
chk(R["cross_wave"][1]["n_paired"] == 17 and R["cross_wave"][1]["median_change_pp"] == -0.2, "2013->2020 n17 -0.2")

# flag sensitivity
p07, p13 = pair_raw("2007"), pair_raw("2013")
clean07_20 = [g for g in sorted(set(p07) & set(p20)) if not (p07[g][4] or p07[g][5])]
chk(len(clean07_20) == 10, f"2007 干净且 2020 可配国家 10 个，实际 {len(clean07_20)}")
ch_clean = [round(p20[g][2] - p07[g][2], 4) for g in clean07_20]
chk(abs(R["flag_sensitivity"]["cross_wave_restrict_2007_clean"]["2007_to_2020"]["median_change_pp"]
        - med(ch_clean)) < 1e-4, "2007 干净子集中位变化")
chk(R["flag_sensitivity"]["cross_wave_restrict_2007_clean"]["2007_to_2020"]["n_narrowed"] ==
    sum(1 for x in ch_clean if x < 0), "干净子集收窄计数")
chk(R["flag_sensitivity"]["2020"]["b"]["n_flagged"] == 21, "2020 b 旗标 21 国")
chk(R["flag_sensitivity"]["2007"]["d"]["n_flagged"] == 12, "2007 d 旗标 12 国")
chk(R["flag_sensitivity"]["2013"]["clean_any_flag"]["n"] == 16, "2013 无旗标 16 国")

# ---------- 5. sex stratified ----------
for y in YEARS:
    for sx in ["M", "F"]:
        p = pair_raw(y, sex=sx)
        diffs = [v[2] for v in p.values()]
        chk(R["sex_stratified"][y][sx]["n_paired"] == len(p), f"{y} {sx} 配对数")
        chk(abs(R["sex_stratified"][y][sx]["median_diff_pp"] - med(diffs)) < 1e-4, f"{y} {sx} 中位差")
    pm, pf = pair_raw(y, sex="M"), pair_raw(y, sex="F")
    common = sorted(set(pm) & set(pf))
    gaps = [round(pm[g][2] - pf[g][2], 4) for g in common]
    mf = R["sex_stratified"][y]["male_minus_female"]
    chk(mf["n_paired"] == len(common), f"{y} 男女配对 n {len(common)}")
    chk(mf["n_male_gt_female"] == sum(1 for x in gaps if x > 0), f"{y} 男差大于女差计数")
    chk(abs(mf["median_difference_pp"] - med(gaps)) < 1e-4, f"{y} 男女差中位")
    chk(mf["wilson_male_gt_female"] == wilson(sum(1 for x in gaps if x > 0), len(gaps)),
        f"{y} 男女 Wilson")
    chk(abs(mf["sign_test_two_sided_p"] - sign_p(sum(1 for x in gaps if x > 0),
                                                 sum(1 for x in gaps if x < 0))) < 1e-9,
        f"{y} 男女符号检验")

# ---------- 6. employment status ----------
for y, n_exp, k_exp, mdiff, p_exp in [
        ("2007", 24, 10, -0.2, 0.6776), ("2013", 24, 13, 0.15, 0.5235), ("2020", 19, 7, -0.3, 0.4807)]:
    pairs = {}
    for g in COUNTRIES:
        sa, _ = raw8(y, g, "T", "Y15-64", "SAL")
        se, _ = raw8(y, g, "T", "Y15-64", "SELF")
        if sa is not None and se is not None:
            pairs[g] = round(sa - se, 4)
    pj = R["employment_status"]["paired_SAL_vs_SELF"][y]
    chk(pj["n_paired"] == len(pairs) == n_exp, f"{y} SAL/SELF 配对数 {len(pairs)}")
    chk(pj["n_SAL_gt_SELF"] == sum(1 for x in pairs.values() if x > 0) == k_exp, f"{y} SAL>SELF 计数")
    chk(abs(pj["median_diff_pp"] - med(list(pairs.values()))) < 1e-4, f"{y} SAL/SELF 中位差")
    chk(abs(pj["sign_test_two_sided_p"] - sign_p(sum(1 for x in pairs.values() if x > 0),
                                                 sum(1 for x in pairs.values() if x < 0))) < 1e-9,
        f"{y} SAL/SELF 符号检验")
    chk(round(R["employment_status"]["paired_SAL_vs_SELF"][y]["sign_test_two_sided_p"], 3)
        == round(p_exp, 3), f"{y} SAL/SELF p 值对照 {p_exp}")
for y, sal, self_ in [("2007", 3.4, 2.6), ("2013", 3.2, 2.5), ("2020", 2.4, 1.9)]:
    chk(raw8(y, "EU27_2020", "T", "Y15-64", "SAL")[0] == sal, f"EU27 {y} SAL {sal}")
    chk(raw8(y, "EU27_2020", "T", "Y15-64", "SELF")[0] == self_, f"EU27 {y} SELF {self_}")

# ---------- 7. atypical working time ----------
for y, n_exp, k_exp, mdiff in [("2007", 25, 25, 1.2), ("2013", 25, 24, 1.3), ("2020", 26, 25, 1.15)]:
    pairs = {}
    for g in COUNTRIES:
        u, _ = raw11(y, g, "T", "Y15-64", "USU")
        nv, _ = raw11(y, g, "T", "Y15-64", "NVR")
        if u is not None and nv is not None:
            pairs[g] = round(u - nv, 4)
    pj = R["atypical_time"]["paired"][y]
    chk(pj["n_paired"] == len(pairs) == n_exp, f"{y} USU/NVR 配对数 {len(pairs)}")
    chk(pj["n_USU_gt_NVR"] == sum(1 for x in pairs.values() if x > 0) == k_exp, f"{y} USU>NVR 计数")
    chk(abs(pj["median_diff_pp"] - med(list(pairs.values()))) < 1e-4, f"{y} USU/NVR 中位差")
    chk(abs(pj["median_diff_pp"] - mdiff) < 1e-6, f"{y} USU/NVR 中位差 {mdiff}")
    chk(abs(pj["sign_test_two_sided_p"] - sign_p(sum(1 for x in pairs.values() if x > 0),
                                                 sum(1 for x in pairs.values() if x < 0))) < 1e-9,
        f"{y} USU/NVR 符号检验")
    chk(pj["wilson_USU_gt_NVR"] == wilson(sum(1 for x in pairs.values() if x > 0), len(pairs)),
        f"{y} USU/NVR Wilson")
for y, u, s, nv in [("2007", 3.8, 3.0, 2.6), ("2013", 3.7, 2.8, 2.4), ("2020", 3.1, 2.1, 2.0)]:
    chk(raw11(y, "EU27_2020", "T", "Y15-64", "USU")[0] == u, f"EU27 {y} USU {u}")
    chk(raw11(y, "EU27_2020", "T", "Y15-64", "SMT")[0] == s, f"EU27 {y} SMT {s}")
    chk(raw11(y, "EU27_2020", "T", "Y15-64", "NVR")[0] == nv, f"EU27 {y} NVR {nv}")

# ---------- 8. age sensitivity ----------
chk(R["age_sensitivity"]["Y15-34"]["2007"]["n_paired"] == 15, "Y15-34 2007 n15")
chk(R["age_sensitivity"]["Y15-34"]["2013"]["n_paired"] == 14, "Y15-34 2013 n14")
chk(R["age_sensitivity"]["Y15-34"]["2020"]["n_paired"] == 14, "Y15-34 2020 n14")
chk(R["age_sensitivity"]["Y15-74"]["2007"]["n_paired"] == 0, "Y15-74 2007 n0")
chk(R["age_sensitivity"]["Y15-74"]["2020"]["n_paired"] == 22, "Y15-74 2020 n22")

# ---------- 9. ESAW comparison ----------
for y in ["2013", "2020"]:
    lfs = []
    esaw = []
    e_geos = set(E1["dimension"]["geo"]["category"]["index"].keys())
    for g in COUNTRIES:
        if g not in e_geos:
            continue
        lv, _ = raw1(y, g, "T", "Y15-64", "TOTAL")
        ev, _ = flat_get(E1, dict(freq="A", unit="RT_INC", nace_r2="TOTAL", sex="T", geo=g, time=y))
        if lv is not None and ev is not None and ev > 0:
            lfs.append(lv)
            esaw.append(ev)
    ej = R["esaw_comparison"][y]
    chk(ej["n_with_lfs_total"] == len(lfs), f"ESAW {y} 可配对数 {len(lfs)}")
    chk(abs(ej["median_lfs_total_pct"] - med(lfs)) < 1e-4, f"ESAW {y} LFS 中位")
    chk(abs(ej["median_esaw_nonfatal_per100k"] - med(esaw)) < 1e-2, f"ESAW {y} ESAW 中位")
    chk(abs(ej["spearman_lfs_vs_esaw_nonfatal"] - spearman(lfs, esaw)) < 1e-9, f"ESAW {y} Spearman")
chk(abs(R["esaw_comparison"]["2020"]["median_ratio_lfs_to_esaw"] - 2.4339) < 1e-4, "2020 LFS/ESAW 中位比 2.4339")
chk(abs(R["esaw_comparison"]["2013"]["median_ratio_lfs_to_esaw"] - 2.1568) < 1e-4, "2013 LFS/ESAW 中位比 2.1568")

# ---------- 10. summary ----------
n_pass = sum(1 for c in checks if c["ok"])
out = {"n_checks": len(checks), "n_pass": n_pass, "n_fail": len(checks) - n_pass,
       "checks": checks}
(OUT / "verify_stage2_result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                               encoding="utf-8")
print(f"PASS {n_pass}/{len(checks)} FAIL {len(checks) - n_pass}")
if len(checks) - n_pass:
    raise SystemExit(1)
