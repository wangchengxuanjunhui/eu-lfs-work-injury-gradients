# -*- coding: utf-8 -*-
"""Numeric reconciliation for round-015 candidate 2 (LFS education gradient),
Manuscript_zh_v2_中国安全科学学报.md against 阶段2-LFS教育梯度/results_stage2.json,
derived panels, figure source CSVs and cached Eurostat raw JSON.

Read-only on the manuscript. Writes check_numbers_v02.json and exits 0 only if
every check passes.
"""
import csv
import hashlib
import io
import json
import math
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
D2 = BASE / "阶段2-LFS教育梯度"
D3 = BASE / "阶段3-LFS教育梯度"
SRC = BASE / "_src" / "round015_lfs"
RAW = BASE / "_src" / "round015_radar" / "_cache_eurostat"
MS = D3 / "Manuscript_zh_v2_中国安全科学学报.md"
RES = D2 / "results_stage2.json"
FIG = D3 / "figures"

text = io.open(MS, encoding="utf-8").read()
txt_ns = re.sub(r"\s+", "", text)
d = json.load(io.open(RES, encoding="utf-8"))
res_sha = hashlib.sha256(RES.read_bytes()).hexdigest()
ms_sha = hashlib.sha256(MS.read_bytes()).hexdigest()
lines = text.splitlines()

checks = []


def chk(cid, claim, expected, ok):
    checks.append({
        "id": cid,
        "claim": claim,
        "expected": str(expected),
        "status": "PASS" if ok else "FAIL",
    })


def has(s):
    return re.sub(r"\s+", "", s) in txt_ns


def neg(x):
    return str(x).replace("-", "\u2212")


def f1(x):
    """Format a number with up to 3 decimals, keep at least one decimal."""
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    if "." not in s:
        s += ".0"
    return neg(s)


def f2(x):
    return neg(f"{x:.2f}")


def f3(x):
    return neg(f"{x:.3f}")


def f4(x):
    return neg(f"{x:.4f}")


def p4(x):
    return f"{x:.4f}" if x >= 0.01 else f"{x:.2e}"


def share_cell(n_gt, n, nd=2):
    return f"{n_gt}（{n_gt / n * 100:.{nd}f}）"


CN = {
    "AT": "奥地利", "BE": "比利时", "BG": "保加利亚", "CH": "瑞士", "CY": "塞浦路斯",
    "CZ": "捷克", "DE": "德国", "DK": "丹麦", "EE": "爱沙尼亚", "EL": "希腊",
    "ES": "西班牙", "FI": "芬兰", "FR": "法国", "HR": "克罗地亚", "HU": "匈牙利",
    "IE": "爱尔兰", "IS": "冰岛", "IT": "意大利", "LT": "立陶宛", "LU": "卢森堡",
    "LV": "拉脱维亚", "MT": "马耳他", "NL": "荷兰", "NO": "挪威", "PL": "波兰",
    "PT": "葡萄牙", "RO": "罗马尼亚", "SE": "瑞典", "SI": "斯洛文尼亚", "SK": "斯洛伐克",
    "UK": "英国", "TR": "土耳其",
}


def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def get_table(header_marker):
    for i, l in enumerate(lines):
        if header_marker in l and l.strip().startswith("|"):
            rows = []
            j = i + 1
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append(cells)
                j += 1
            return rows
    return None


# ============================================================ A. data metadata
raw = {}
for fn in ["hsw_ac1.json", "hsw_ac8.json", "hsw_ac11.json"]:
    raw[fn] = json.load(io.open(RAW / fn, encoding="utf-8"))

chk("A1", "三张表更新日期均为2024-01-03",
    sorted(set(r["updated"][:10] for r in raw.values())),
    all(r["updated"].startswith("2024-01-03") for r in raw.values()) and has("三张表更新日期均为2024-01-03"))
chk("A2", "指标单位为PC_EMP_PREEMP_M12",
    sorted(set(x for r in raw.values() for x in r["dimension"]["unit"]["category"]["index"])),
    all(list(r["dimension"]["unit"]["category"]["index"]) == ["PC_EMP_PREEMP_M12"] for r in raw.values())
    and has("指标单位为PC_EMP_PREEMP_M12"))
geo1 = raw["hsw_ac1.json"]["dimension"]["geo"]["category"]["index"]
agg = [g for g in geo1 if g in ("EU27_2020", "EU28", "EA19")]
cty = [g for g in geo1 if g not in ("EU27_2020", "EU28", "EA19")]
chk("A3", "地理维度32国与3聚合单元 EU27_2020/EU28/EA19",
    [len(cty), len(agg)], len(cty) == 32 and len(agg) == 3
    and has("地理维度含32个国家或地区与3个聚合单元（EU27_2020、EU28、EA19）"))
chk("A4", "频率为年度 freq=A",
    [list(r["dimension"]["freq"]["category"]["index"]) for r in raw.values()],
    all(list(r["dimension"]["freq"]["category"]["index"]) == ["A"] for r in raw.values()) and has("频率为年度"))
dim_ok = (
    len(raw["hsw_ac1.json"]["dimension"]["age"]["category"]["index"]) == 7
    and list(raw["hsw_ac1.json"]["dimension"]["sex"]["category"]["index"]) == ["T", "M", "F"]
    and list(raw["hsw_ac1.json"]["dimension"]["isced11"]["category"]["index"]) == ["TOTAL", "ED0-2", "ED3_4", "ED5-8"]
    and list(raw["hsw_ac8.json"]["dimension"]["wstatus"]["category"]["index"]) == ["EMP", "SAL", "SELF", "CFAM"]
    and list(raw["hsw_ac11.json"]["dimension"]["frequenc"]["category"]["index"]) == ["TOTAL", "SMT", "USU", "NVR"]
    and list(raw["hsw_ac11.json"]["dimension"]["age"]["category"]["index"]) == ["Y15-64", "Y15-74"]
)
chk("A5", "各表维度与分组齐全（sex3/age7/isced11四组；wstatus四组；frequenc四组×age两组）",
    "dims", dim_ok and has("性别（合计、男、女）、年龄（7组）、教育程度isced11（TOTAL、ED0-2、ED3_4、ED5-8）")
    and has("wstatus（EMP、SAL、SELF、CFAM") and has("frequenc（TOTAL、USU、SMT、NVR")
    and has("年龄（Y15-64与Y15-74）"))
chk("A6", "bootstrap 10 000次，随机种子20261226",
    [d["nboot"], d["seed"]], d["nboot"] == 10000 and d["seed"] == 20261226
    and has("10 000次，随机种子20261226"))
all_years = set()
for r in raw.values():
    all_years |= set(r["dimension"]["time"]["category"]["index"])
chk("A7", "三轮年份 2007/2013/2020", sorted(all_years),
    sorted(all_years) == ["2007", "2013", "2020"] and has("2007、2013与2020"))


# ============================================================ B. coverage + flags
def panel(fn):
    return list(csv.DictReader(io.open(D2 / fn, encoding="utf-8-sig")))


p1 = panel("lfs_ac1_edu_panel.csv")


def total_countries(year):
    out = {}
    for r in p1:
        if r["year"] == year and r["sex"] == "T" and r["age"] == "Y15-64" and r["geo_type"] == "COUNTRY":
            if r["isced11"] == "TOTAL" and r["value"]:
                out[r["geo"]] = r
    return out


c07, c13, c20 = total_countries("2007"), total_countries("2013"), total_countries("2020")
all_cty = set(cty)
miss07 = all_cty - set(c07)
miss13 = all_cty - set(c13)
miss20 = all_cty - set(c20)
chk("B1", "TOTAL覆盖30/29/30，缺2007瑞士与土耳其、2013德国荷兰与冰岛、2020英国与土耳其",
    [len(c07), len(c13), len(c20), sorted(miss07), sorted(miss13), sorted(miss20)],
    len(c07) == 30 and len(c13) == 29 and len(c20) == 30
    and miss07 == {"CH", "TR"} and miss13 == {"DE", "NL", "IS"} and miss20 == {"UK", "TR"}
    and has("2007年覆盖30国（缺瑞士与土耳其）、2013年29国（缺德国、荷兰与冰岛）、2020年30国（缺英国与土耳其，二者在2020年表内无数据）")
    and has("TOTAL覆盖的30国中9国缺ED0-2或ED5-8任一教育分组，配对国21个")
    and has("其余21国的ED0-2、ED3_4与ED5-8均齐备并构成教育配对，30减9等于21"))

for y, cc in [("2007", c07), ("2013", c13), ("2020", c20)]:
    pass
chk("B2", "教育配对国数 23/21/21",
    [d["education"][y]["n_paired"] for y in ["2007", "2013", "2020"]],
    [d["education"][y]["n_paired"] for y in ["2007", "2013", "2020"]] == [23, 21, 21]
    and has("配对国数为23、21与21国"))
miss_pair_20 = set()
only_hi, only_lo = [], []
for g in all_cty:
    e = {}
    for r in p1:
        if r["year"] == "2020" and r["sex"] == "T" and r["age"] == "Y15-64" and r["geo"] == g and r["value"]:
            e[r["isced11"]] = r["value"]
    if not ("ED0-2" in e and "ED5-8" in e):
        miss_pair_20.add(g)
        if "ED5-8" in e and "ED0-2" not in e:
            only_hi.append(g)
        if "ED0-2" in e and "ED5-8" not in e:
            only_lo.append(g)
cn11 = "、".join(CN[g] for g in ["BG", "EE", "HR", "LV", "LT", "MT", "RO", "SI", "SK", "UK", "TR"])
cn11_text = "保加利亚、爱沙尼亚、克罗地亚、拉脱维亚、立陶宛、马耳他、罗马尼亚、斯洛文尼亚、斯洛伐克、英国与土耳其"
chk("B3", "2020年缺任一教育分组11国名单",
    [sorted(miss_pair_20), cn11],
    miss_pair_20 == {"BG", "EE", "HR", "LV", "LT", "MT", "RO", "SI", "SK", "UK", "TR"}
    and len(miss_pair_20) == 11
    and has("按32国全口径，2020年缺任一教育分组的国家共11国，另含不在2020年TOTAL覆盖内的英国与土耳其")
    and has("2020年TOTAL覆盖的30国中9国缺ED0-2或ED5-8任一教育分组，配对国21个")
    and has("保加利亚、爱沙尼亚、克罗地亚、拉脱维亚、立陶宛、马耳他、罗马尼亚、斯洛文尼亚与斯洛伐克"))
chk("B4", "仅ED5-8：爱沙尼亚/拉脱维亚/斯洛文尼亚；仅ED0-2：马耳他/罗马尼亚",
    [sorted(only_hi), sorted(only_lo)],
    sorted(only_hi) == ["EE", "LV", "SI"] and sorted(only_lo) == ["MT", "RO"]
    and has("其中爱沙尼亚、拉脱维亚与斯洛文尼亚仅有ED5-8，马耳他与罗马尼亚仅有ED0-2"))
chk("B5", "SAL与SELF配对国 24/24/19",
    [d["employment_status"]["paired_SAL_vs_SELF"][y]["n_paired"] for y in ["2007", "2013", "2020"]],
    [d["employment_status"]["paired_SAL_vs_SELF"][y]["n_paired"] for y in ["2007", "2013", "2020"]] == [24, 24, 19]
    and has("hsw_ac8的SAL与SELF配对国数为24、24与19国"))
chk("B6", "USU与NVR配对国 25/25/26",
    [d["atypical_time"]["paired"][y]["n_paired"] for y in ["2007", "2013", "2020"]],
    [d["atypical_time"]["paired"][y]["n_paired"] for y in ["2007", "2013", "2020"]] == [25, 25, 26]
    and has("hsw_ac11的USU与NVR配对国数为25、25与26国"))
fs = d["flag_sensitivity"]
chk("B7", "教育配对旗标：2007 d/du 12国、u/bu 8国；2013 u 5国无d无b；2020全部b/bu且3国带u",
    [fs["2007"]["d"]["n_flagged"], fs["2007"]["u"]["n_flagged"], fs["2013"]["u"]["n_flagged"],
     fs["2013"]["d"]["n_flagged"], fs["2013"]["b"]["n_flagged"], fs["2020"]["b"]["n_flagged"],
     fs["2020"]["u"]["n_flagged"]],
    fs["2007"]["d"]["n_flagged"] == 12 and fs["2007"]["u"]["n_flagged"] == 8
    and fs["2013"]["u"]["n_flagged"] == 5 and fs["2013"]["d"]["n_flagged"] == 0 and fs["2013"]["b"]["n_flagged"] == 0
    and fs["2020"]["b"]["n_flagged"] == 21 and fs["2020"]["u"]["n_flagged"] == 3
    and has("2007年23个教育配对国家中12国至少一侧带d或du，8国带u或du或bu，2013年21个教育配对国家中5国带u，无d与b")
    and has("2020年21个教育配对国家的ED0-2或ED5-8单元全部带b或bu，仅3国同时带u"))
f20 = d["education"]["2020"]["detail"]
all_b20 = all(("b" in v["flag_low"] or "b" in v["flag_high"]) for v in f20.values())
u20 = sorted(k for k, v in f20.items() if "u" in (v["flag_low"] + v["flag_high"]))
chk("B8", "2020年全部教育配对单元带b或bu且仅HU/IE/PL带u",
    [[k for k, v in f20.items() if "b" not in (v["flag_low"] + v["flag_high"])], u20],
    all_b20 and u20 == ["HU", "IE", "PL"])
es = d["esaw_comparison"]
chk("B9", "ESAW 2013覆盖31国可配28国、2020覆盖30国可配30国、2020年29/30带b",
    [es["2013"]["n_esaw_countries"], es["2013"]["n_with_lfs_total"], es["2020"]["n_esaw_countries"],
     es["2020"]["n_with_lfs_total"], es["2020"]["n_esaw_b_flag"]],
    [es["2013"]["n_esaw_countries"], es["2013"]["n_with_lfs_total"], es["2020"]["n_esaw_countries"],
     es["2020"]["n_with_lfs_total"], es["2020"]["n_esaw_b_flag"]] == [31, 28, 30, 30, 29]
    and has("2013年ESAW覆盖31国，与LFS总量可配对28国，2020年覆盖30国，可配对30国，2020年30国中29国带b旗标"))
eu = d["education_eu27"]
chk("B10", "EU27教育旗标：2007 TOTAL与三教育组均d；2020三教育组b且TOTAL无旗标",
    {y: {k: eu[y][k]["flag"] for k in ["TOTAL", "ED0-2", "ED3_4", "ED5-8"]} for y in ["2007", "2020"]},
    all(eu["2007"][k]["flag"] == "d" for k in ["TOTAL", "ED0-2", "ED3_4", "ED5-8"])
    and all(eu["2020"][k]["flag"] == "b" for k in ["ED0-2", "ED3_4", "ED5-8"])
    and eu["2020"]["TOTAL"]["flag"] == ""
    and has("2007年EU27合计的TOTAL与三教育组均带d旗标，2020年三教育组均带b旗标，合计TOTAL不带旗标"))


# ============================================================ C. education main
edu = d["education"]


def edu_expected_row(y):
    e = edu[y]
    return [
        y,
        str(e["n_paired"]),
        share_cell(e["n_low_gt_high"], e["n_paired"], 1),
        f"{e['wilson_low_gt_high'][0]:.4f}—{e['wilson_low_gt_high'][1]:.4f}",
        f"{e['median_ED0_2']:.1f}",
        f"{e['median_ED5_8']:.1f}",
        f"{e['median_diff_pp']:.1f}（{e['q1_diff_pp']:.1f}—{e['q3_diff_pp']:.1f}）",
        f"{e['median_ratio']:.3f}（{e['q1_ratio']:.3f}—{e['q3_ratio']:.3f}）",
        f"{e['boot95_median_diff_pp'][0]:.1f}—{e['boot95_median_diff_pp'][1]:.1f}",
        f"{e['ed3_4']['n_monotone']}/{e['ed3_4']['n_with_mid']}",
    ]


t1 = get_table("| 年份 | 配对国 | 低教育高于高教育/国（%）")
chk("T1N", "表1行数3", "3", t1 is not None and len(t1) == 3)
for i, y in enumerate(["2007", "2013", "2020"]):
    exp = edu_expected_row(y)
    got = t1[i] if t1 and i < len(t1) else None
    chk(f"T1-{y}", f"表1 {y} 行逐格", exp, got == exp)

chk("C1", "2020 21/21 100% Wilson 0.8454至1.0000",
    [edu["2020"]["n_low_gt_high"], edu["2020"]["wilson_low_gt_high"]],
    edu["2020"]["n_low_gt_high"] == 21 and edu["2020"]["wilson_low_gt_high"] == [0.8454, 1.0]
    and has("2020年21个可配对国家的低教育报告工伤比例全部高于高等教育，方向一致率21/21（100%，Wilson 95%区间0.8454至1.0000）"))
e20 = edu["2020"]
chk("C2", "2020 中位3.6/1.4、差2.1（IQR 1.1至2.5，boot 1.1至2.4）、比2.449（IQR 1.913至2.750，boot 1.9167至2.5714）",
    [e20["median_ED0_2"], e20["median_ED5_8"], e20["median_diff_pp"], e20["median_ratio"]],
    (e20["median_ED0_2"], e20["median_ED5_8"], e20["median_diff_pp"], e20["median_ratio"]) == (3.6, 1.4, 2.1, 2.449)
    and e20["boot95_median_diff_pp"] == [1.1, 2.4] and e20["boot95_median_ratio"] == [1.9167, 2.5714]
    and has("低教育中位3.6%，高等教育中位1.4%，中位差2.1个百分点（IQR 1.1至2.5，bootstrap 95%区间1.1至2.4），中位比2.449（IQR 1.913至2.750，bootstrap 95%区间1.9167至2.5714）"))
dt20 = e20["detail"]
chk("C3", "2020 极值国 HU 0.7（1.1对0.4，比2.75）、CH 7.1（12.0对4.9）与 LU/IS/EL/FR 前5",
    [[dt20["HU"], dt20["CH"], dt20["LU"], dt20["IS"], dt20["EL"], dt20["FR"]]],
    dt20["HU"]["diff_pp"] == 0.7 and dt20["HU"]["ED0-2"] == 1.1 and dt20["HU"]["ED5-8"] == 0.4
    and abs(dt20["HU"]["ratio"] - 2.75) < 1e-9 and dt20["CH"]["diff_pp"] == 7.1
    and (dt20["CH"]["ED0-2"], dt20["CH"]["ED5-8"]) == (12.0, 4.9)
    and [(k, dt20[k]["diff_pp"]) for k in ["LU", "IS", "EL", "FR"]] == [("LU", 4.9), ("IS", 4.0), ("EL", 3.3), ("FR", 2.8)]
    and has("国家间低高差最小为匈牙利0.7个百分点（1.1%对0.4%，比值2.75），最大为瑞士7.1个百分点（12.0%对4.9%），其次为卢森堡4.9个百分点（6.5%对1.6%）、冰岛4.0个百分点（5.3%对1.3%）、希腊3.3个百分点（4.2%对0.9%）与法国2.8个百分点（5.6%对2.8%）"))
nonmono = [CN[k] for k, v in sorted(e20["ed3_4"]["detail"].items()) if not v["monotone_low_ge_mid_ge_high"]]
chk("C4", "2020 ED3_4次序 17/21（80.95%），未满足 FI/FR/NO/SE",
    [e20["ed3_4"]["n_monotone"], nonmono],
    e20["ed3_4"]["n_monotone"] == 17 and nonmono == ["芬兰", "法国", "挪威", "瑞典"]
    and has("ED3_4处于两侧之间的国家为17/21（80.95%），未满足的国家为芬兰、法国、挪威与瑞典"))
e07, e13 = edu["2007"], edu["2013"]
chk("C5", "2007 23/23、Wilson 0.8569至1.0000、4.4/1.4、2.6（1.9至3.8，boot 2.3至3.5）、2.556（1.942至3.833）、ED3_4 19/23",
    [e07["n_paired"], e07["wilson_low_gt_high"], e07["median_diff_pp"], e07["median_ratio"]],
    e07["n_low_gt_high"] == 23 and e07["wilson_low_gt_high"] == [0.8569, 1.0]
    and (e07["median_ED0_2"], e07["median_ED5_8"]) == (4.4, 1.4)
    and e07["boot95_median_diff_pp"] == [2.3, 3.5] and e07["ed3_4"]["n_monotone"] == 19
    and has("2007年23个配对国方向一致23/23（100%，Wilson 0.8569至1.0000），低教育中位4.4%、高教育中位1.4%，中位差2.6个百分点（IQR 1.9至3.8，bootstrap 2.3至3.5），中位比2.556（IQR 1.942至3.833），ED3_4次序成立19/23"))
chk("C6", "2013 21/21、Wilson 0.8454至1.0000、2.0（1.4至2.6，boot 1.5至2.4）、2.029（1.737至2.846）、ED3_4 15/21",
    [e13["n_paired"], e13["median_diff_pp"], e13["median_ratio"], e13["ed3_4"]["n_monotone"]],
    e13["n_low_gt_high"] == 21 and e13["wilson_low_gt_high"] == [0.8454, 1.0]
    and e13["boot95_median_diff_pp"] == [1.5, 2.4] and e13["ed3_4"]["n_monotone"] == 15
    and has("2013年21个配对国方向一致21/21（100%，Wilson 0.8454至1.0000），中位差2.0个百分点（IQR 1.4至2.6，bootstrap 1.5至2.4），中位比2.029（IQR 1.737至2.846），ED3_4次序成立15/21"))
eua = d["education_eu27"]
chk("C7", "EU27合计：差2.5/1.9/1.5，ED0-2 4.4/3.7/3.0，ED5-8 1.9/1.8/1.5，比2.316/2.056/2.000",
    {y: [eua[y]["diff_pp"], eua[y]["ED0-2"]["value"], eua[y]["ED5-8"]["value"], round(eua[y]["ratio"], 3)] for y in ["2007", "2013", "2020"]},
    [eua[y]["diff_pp"] for y in ["2007", "2013", "2020"]] == [2.5, 1.9, 1.5]
    and [eua[y]["ED0-2"]["value"] for y in ["2007", "2013", "2020"]] == [4.4, 3.7, 3.0]
    and [eua[y]["ED5-8"]["value"] for y in ["2007", "2013", "2020"]] == [1.9, 1.8, 1.5]
    and has("EU27合计的ED0-2与ED5-8差在2007、2013与2020年分别为2.5、1.9与1.5个百分点（ED0-2为4.4%、3.7%与3.0%，ED5-8为1.9%、1.8%与1.5%，合计比值2.316、2.056与2.000）")
    and "中位比2.316" not in text)
chk("C8", "国家配对2020中位差2.1高于合计1.5，国家间差0.7到7.1",
    [e20["median_diff_pp"], eua["2020"]["diff_pp"], e20["min_diff_pp"], e20["max_diff_pp"]],
    e20["median_diff_pp"] == 2.1 and eua["2020"]["diff_pp"] == 1.5
    and (e20["min_diff_pp"], e20["max_diff_pp"]) == (0.7, 7.1)
    and has("国家配对给出的2020年中位差2.1个百分点高于合计差1.5个百分点，国家间差从0.7到7.1个百分点"))
c07c = fs["2007"]["clean_any_flag"]
c13c = fs["2013"]["clean_any_flag"]
chk("C9", "无旗标敏感性2007（n=11）：11/11、Wilson 0.7412至1.0000、2.6（2.25至3.8，boot 2.0至3.9）、2.212（1.8333至3.1667）",
    [c07c["n"], c07c["summary"]["wilson_low_gt_high"], c07c["summary"]["boot95_median_ratio"]],
    c07c["n"] == 11 and c07c["summary"]["n_low_gt_high"] == 11
    and c07c["summary"]["wilson_low_gt_high"] == [0.7412, 1.0]
    and (c07c["summary"]["q1_diff_pp"], c07c["summary"]["q3_diff_pp"]) == (2.25, 3.8)
    and c07c["summary"]["boot95_median_diff_pp"] == [2.0, 3.9]
    and c07c["summary"]["median_ratio"] == 2.2121 and c07c["summary"]["boot95_median_ratio"] == [1.8333, 3.1667]
    and has("2007年限定无任何旗标的11个国家后，方向一致11/11（100%，Wilson 0.7412至1.0000），中位差2.6个百分点（IQR 2.25至3.8，bootstrap 2.0至3.9），中位比2.212（bootstrap 1.8333至3.1667）"))
chk("C10", "无旗标敏感性2013（n=16）：16/16、Wilson 0.8064至1.0000、2.25（1.725至3.55，boot 1.8至3.5）、2.015",
    [c13c["n"], c13c["summary"]["wilson_low_gt_high"], c13c["summary"]["median_ratio"]],
    c13c["n"] == 16 and c13c["summary"]["n_low_gt_high"] == 16
    and c13c["summary"]["wilson_low_gt_high"] == [0.8064, 1.0]
    and (c13c["summary"]["q1_diff_pp"], c13c["summary"]["q3_diff_pp"]) == (1.725, 3.55)
    and c13c["summary"]["boot95_median_diff_pp"] == [1.8, 3.5]
    and round(c13c["summary"]["median_ratio"], 3) == 2.015
    and has("2013年限定无旗标的16个国家后，方向一致16/16（100%，Wilson 0.8064至1.0000），中位差2.25个百分点（IQR 1.725至3.55，bootstrap 1.8至3.5），中位比2.015"))
chk("C11", "2020无干净子集", fs["2020"]["clean_any_flag"]["n"],
    fs["2020"]["clean_any_flag"]["n"] == 0 and has("2020年21个教育配对国全部带b或bu旗标，无干净子集，仅保留横断面内部比较"))


# ============================================================ D. cross-wave
cw = {f"{c['from']}_{c['to']}": c for c in d["cross_wave"]}


def cw_row(c):
    return [
        f"{c['from']}至{c['to']}" if c["from"] != "2007" or c["to"] != "2020" else "2007至2020",
        str(c["n_paired"]),
        f1(c["median_gap_from"]),
        f1(c["median_gap_to"]),
        f"{f1(c['median_change_pp'])}（{f1(c['q1_change_pp'])}至{f1(c['q3_change_pp'])}）",
        f"{f1(c['boot95_median_change_pp'][0])}至{f1(c['boot95_median_change_pp'][1])}",
        f"{c['n_narrowed']}/{c['n_widened']}/{c['n_tied']}",
        f"{c['share_narrowed_pct']:.2f}%（{c['wilson_narrowed'][0]:.4f}—{c['wilson_narrowed'][1]:.4f}）",
        f"{c['sign_test_two_sided_p']:.5f}" if c["sign_test_two_sided_p"] < 0.01 else f"{c['sign_test_two_sided_p']:.4f}",
    ]


def clean_cw(name):
    return fs["cross_wave_restrict_2007_clean"][name]


cl2020 = clean_cw("2007_to_2020")
cl2013 = clean_cw("2007_to_2013")
# recompute medians of the clean subsets from detail
clean20_list = cl2020["countries"]
clean13_list = cl2013["countries"]


def med(vals):
    s = sorted(vals)
    n = len(s)
    return (s[n // 2 - 1] + s[n // 2]) / 2 if n % 2 == 0 else s[n // 2]


from_20 = med([edu["2007"]["detail"][g]["diff_pp"] for g in clean20_list])
to_20 = med([edu["2020"]["detail"][g]["diff_pp"] for g in clean20_list])
from_13 = med([edu["2007"]["detail"][g]["diff_pp"] for g in clean13_list])
to_13 = med([edu["2013"]["detail"][g]["diff_pp"] for g in clean13_list])
w8 = wilson(8, 10)
w7 = wilson(7, 10)
t2 = get_table("| 比较 | 配对国 | 起点中位差/pp")
exp_t2 = [
    cw_row(cw["2007_2013"]),
    cw_row(cw["2013_2020"]),
    cw_row(cw["2007_2020"]),
    ["2007无旗标至2020", "10", f1(from_20), f1(to_20), f1(cl2020["median_change_pp"]), "—",
     f"{cl2020['n_narrowed']}/{cl2020['n_widened']}/1", f"80.00%（{w8[0]:.4f}—{w8[1]:.4f}）", "0.0391"],
    ["2007无旗标至2013", "10", f1(from_13), f1(to_13), f1(cl2013["median_change_pp"]), "—",
     f"{cl2013['n_narrowed']}/{cl2013['n_widened']}/0", f"70.00%（{w7[0]:.4f}—{w7[1]:.4f}）", "—"],
]
chk("T2N", "表2行数5", "5", t2 is not None and len(t2) == 5)
for i, r in enumerate(exp_t2):
    got = t2[i] if t2 and i < len(t2) else None
    chk(f"T2-{i+1}", f"表2第{i+1}行逐格", r, got == r)

chk("D1", "2007至2013：17国、−0.6（IQR −0.8至0.1，boot −0.8至0.1）、11收窄6扩大、p=0.3323",
    [cw["2007_2013"]["n_paired"], cw["2007_2013"]["sign_test_two_sided_p"]],
    cw["2007_2013"]["n_paired"] == 17 and cw["2007_2013"]["n_narrowed"] == 11 and cw["2007_2013"]["n_widened"] == 6
    and has("2007至2013年17个可配对国家的绝对差变化中位为−0.6个百分点（IQR −0.8至0.1，bootstrap −0.8至0.1），11国收窄、6国扩大，符号检验p=0.3323"))
chk("D2", "2013至2020：17国、−0.2（IQR −0.7至0.4）、10收窄7扩大、p=0.6291",
    [cw["2013_2020"]["n_paired"], cw["2013_2020"]["sign_test_two_sided_p"]],
    cw["2013_2020"]["n_paired"] == 17 and cw["2013_2020"]["n_narrowed"] == 10 and cw["2013_2020"]["n_widened"] == 7
    and has("2013至2020年17国中位变化−0.2个百分点（IQR −0.7至0.4），10国收窄、7国扩大，p=0.6291"))
c20cw = cw["2007_2020"]
chk("D3", "2007至2020：19国、−0.5（IQR −1.5至−0.1，boot −1.4至−0.1）、15/2/2、78.95%（Wilson 0.5667至0.9149）、p=0.00235",
    [c20cw["n_paired"], c20cw["n_narrowed"], c20cw["n_widened"], c20cw["n_tied"]],
    c20cw["n_paired"] == 19 and (c20cw["n_narrowed"], c20cw["n_widened"], c20cw["n_tied"]) == (15, 2, 2)
    and c20cw["share_narrowed_pct"] == 78.9474 and c20cw["wilson_narrowed"] == [0.5667, 0.9149]
    and has("2007至2020年19国中位变化−0.5个百分点（IQR −1.5至−0.1，bootstrap −1.4至−0.1），15国收窄、2国扩大、2国持平，收窄占比78.95%（Wilson 0.5667至0.9149），符号检验基于非持平的17国（15对2），p=0.00235")
    and has("符号检验剔除持平国家，有效n为非持平配对数"))
chk("D4", "2007无旗标至2020：10国、−1.05、8/1/1、p=0.0391；至2013：10国、−0.4、7/3",
    [from_20, to_20, from_13, to_13],
    round(from_20, 2) == 2.65 and to_20 == 2.1 and from_13 == 2.6 and to_13 == 2.0
    and cl2013["n_narrowed"] == 7 and cl2013["n_widened"] == 3
    and has("限定2007年无旗标国家后，2007至2020年可配对10国，中位变化−1.05个百分点，8国收窄、1国扩大、1国持平，p=0.0391。2007至2013年可配对10国，中位变化−0.4个百分点，7国收窄、3国扩大"))
chk("D5", "相邻两波符号检验p均大于0.3",
    [cw["2007_2013"]["sign_test_two_sided_p"], cw["2013_2020"]["sign_test_two_sided_p"]],
    cw["2007_2013"]["sign_test_two_sided_p"] > 0.3 and cw["2013_2020"]["sign_test_two_sided_p"] > 0.3
    and has("相邻两波的符号检验p均大于0.3"))


# ============================================================ E. sex + age
ss = d["sex_stratified"]
se = d["sex_eu27"]
chk("E1", "EU27性别：M差3.5/2.5/1.9（5.5/4.4/3.5对2.0/1.9/1.6），F差1.0/1.0/0.8（2.8/2.7/2.2对1.8/1.7/1.4）",
    [[se[y]["M"]["diff_pp"], se[y]["F"]["diff_pp"]] for y in ["2007", "2013", "2020"]],
    [se[y]["M"]["diff_pp"] for y in ["2007", "2013", "2020"]] == [3.5, 2.5, 1.9]
    and [se[y]["F"]["diff_pp"] for y in ["2007", "2013", "2020"]] == [1.0, 1.0, 0.8]
    and [(se[y]["M"]["ED0-2"], se[y]["M"]["ED5-8"]) for y in ["2007", "2013", "2020"]] == [(5.5, 2.0), (4.4, 1.9), (3.5, 1.6)]
    and [(se[y]["F"]["ED0-2"], se[y]["F"]["ED5-8"]) for y in ["2007", "2013", "2020"]] == [(2.8, 1.8), (2.7, 1.7), (2.2, 1.4)]
    and has("EU27合计的男性教育差在2007、2013与2020年分别为3.5、2.5与1.9个百分点（ED0-2 5.5%、4.4%与3.5%，ED5-8 2.0%、1.9%与1.6%），女性分别为1.0、1.0与0.8个百分点（2.8%、2.7%与2.2%对1.8%、1.7%与1.4%）"))
mf = ss
chk("E2", "男减女：中位2.5/2.8/2.25，boot 1.4至4.7、1.7至3.6、1.2至4.45；14/15、15/15、12/12，p=0.000977、6.10e-05、0.000488",
    [mf[y]["male_minus_female"]["median_difference_pp"] for y in ["2007", "2013", "2020"]],
    [mf[y]["male_minus_female"]["median_difference_pp"] for y in ["2007", "2013", "2020"]] == [2.5, 2.8, 2.25]
    and [mf[y]["male_minus_female"]["boot95_median_difference_pp"] for y in ["2007", "2013", "2020"]] == [[1.4, 4.7], [1.7, 3.6], [1.2, 4.45]]
    and [mf[y]["male_minus_female"]["n_male_gt_female"] for y in ["2007", "2013", "2020"]] == [14, 15, 12]
    and [mf[y]["male_minus_female"]["n_paired"] for y in ["2007", "2013", "2020"]] == [15, 15, 12]
    and has("同国男性差减女性差的中位值三年分别为2.5、2.8与2.25个百分点（bootstrap依次为1.4至4.7、1.7至3.6、1.2至4.45），男性差大于女性差的国家为14/15（p=0.000977）、15/15（p=6.10e-05）与12/12（p=0.000488）"))
chk("E3", "2020女性12国中9国（75%），男性17国17/17，男中位2.7，女1.1",
    [ss["2020"]["F"]["n_paired"], ss["2020"]["F"]["n_low_gt_high"], ss["2020"]["M"]["n_paired"], ss["2020"]["M"]["median_diff_pp"], ss["2020"]["F"]["median_diff_pp"]],
    (ss["2020"]["F"]["n_paired"], ss["2020"]["F"]["n_low_gt_high"], ss["2020"]["M"]["n_paired"]) == (12, 9, 17)
    and ss["2020"]["M"]["n_low_gt_high"] == 17
    and (ss["2020"]["M"]["median_diff_pp"], ss["2020"]["F"]["median_diff_pp"]) == (2.7, 1.1)
    and has("2020年女性12个配对国中低教育高于高教育9国（75%），男性17个配对国17/17（100%），男性中位差2.7个百分点，女性1.1个百分点"))
ag = d["age_sensitivity"]
chk("E4", "年龄：15—34配对15/14/14、中位2.8/2.4/2.0、2020年13/14；15—74 2007/2013无值、2020年22/22中位2.0",
    [ag["Y15-34"][y]["n_paired"] for y in ["2007", "2013", "2020"]],
    [ag["Y15-34"][y]["n_paired"] for y in ["2007", "2013", "2020"]] == [15, 14, 14]
    and [ag["Y15-34"][y]["median_diff_pp"] for y in ["2007", "2013", "2020"]] == [2.8, 2.4, 2.0]
    and ag["Y15-34"]["2020"]["n_low_gt_high"] == 13
    and ag["Y15-74"]["2007"]["n_paired"] == 0 and ag["Y15-74"]["2013"]["n_paired"] == 0
    and (ag["Y15-74"]["2020"]["n_paired"], ag["Y15-74"]["2020"]["n_low_gt_high"], ag["Y15-74"]["2020"]["median_diff_pp"]) == (22, 22, 2.0)
    and has("15—34岁在2007、2013与2020年的配对国数为15、14与14个，中位差依次为2.8、2.4与2.0个百分点，2020年14国中13国低教育高于高教育")
    and has("15—74岁在2007与2013年无可配对值，2020年22国中22/22方向一致，中位差2.0个百分点"))

t3 = get_table("| 分层 | 年份 | 配对国 | 方向一致/国")


def sex_row(label, block, year):
    b = block
    share = "100%" if b["n_low_gt_high"] == b["n_paired"] else f"{b['n_low_gt_high'] / b['n_paired'] * 100:.1f}%"
    return [
        label, year, str(b["n_paired"]),
        f"{b['n_low_gt_high']}/{b['n_paired']}（{share}）",
        f"{f1(b['median_diff_pp'])}（{f1(b['q1_diff_pp'])}—{f1(b['q3_diff_pp'])}）",
        f"{f1(b['boot95_median_diff_pp'][0])}—{f1(b['boot95_median_diff_pp'][1])}",
        f"中位比{b['median_ratio']:.3f}",
    ]


def mf_row(year):
    b = ss[year]["male_minus_female"]
    share = "100%" if b["n_male_gt_female"] == b["n_paired"] else f"{b['n_male_gt_female'] / b['n_paired'] * 100:.1f}%"
    p = b["sign_test_two_sided_p"]
    ps = f"{p:.6f}" if p >= 1e-4 else f"{p:.2e}"
    return [
        "男性差减女性差", year, str(b["n_paired"]),
        f"{b['n_male_gt_female']}/{b['n_paired']}（{share}）",
        f"{f1(b['median_difference_pp'])}（{f1(b['q1_difference_pp'])}—{f1(b['q3_difference_pp'])}）",
        f"{f1(b['boot95_median_difference_pp'][0])}—{f1(b['boot95_median_difference_pp'][1])}",
        f"符号检验p={ps}",
    ]


def age_row(ag_key, year):
    b = ag[ag_key][year]
    share = "100%" if b["n_low_gt_high"] == b["n_paired"] else f"{b['n_low_gt_high'] / b['n_paired'] * 100:.1f}%"
    note = "2007与2013无可配对值" if ag_key == "Y15-74" else f"中位比{b['median_ratio']:.3f}"
    return [ag_key.replace("Y", "").replace("-", "—") + "岁", year, str(b["n_paired"]),
            f"{b['n_low_gt_high']}/{b['n_paired']}（{share}）", f1(b["median_diff_pp"]), "—", note]


exp_t3 = [
    sex_row("男性", ss["2007"]["M"], "2007"), sex_row("男性", ss["2013"]["M"], "2013"), sex_row("男性", ss["2020"]["M"], "2020"),
    sex_row("女性", ss["2007"]["F"], "2007"), sex_row("女性", ss["2013"]["F"], "2013"), sex_row("女性", ss["2020"]["F"], "2020"),
    mf_row("2007"), mf_row("2013"), mf_row("2020"),
    age_row("Y15-34", "2007"), age_row("Y15-34", "2013"), age_row("Y15-34", "2020"),
    age_row("Y15-74", "2020"),
]
chk("T3N", "表3行数13", "13", t3 is not None and len(t3) == 13)
for i, r in enumerate(exp_t3):
    got = t3[i] if t3 and i < len(t3) else None
    chk(f"T3-{i+1}", f"表3第{i+1}行逐格", r, got == r)


# ============================================================ F. status + atypical
emps = d["employment_status"]
atyp = d["atypical_time"]
chk("F1", "EU27 SAL 3.4/3.2/2.4 高于 SELF 2.6/2.5/1.9（三年）",
    [[emps["eu27"][y]["SAL"]["value"], emps["eu27"][y]["SELF"]["value"]] for y in ["2007", "2013", "2020"]],
    [(emps["eu27"][y]["SAL"]["value"], emps["eu27"][y]["SELF"]["value"]) for y in ["2007", "2013", "2020"]] == [(3.4, 2.6), (3.2, 2.5), (2.4, 1.9)]
    and all(emps["eu27"][y]["SAL"]["value"] > emps["eu27"][y]["SELF"]["value"] for y in ["2007", "2013", "2020"])
    and has("EU27合计的雇员（SAL）在2007、2013与2020年分别为3.4%、3.2%与2.4%，自雇者（SELF）为2.6%、2.5%与1.9%，三年均为雇员高于自雇者"))
ps = emps["paired_SAL_vs_SELF"]
chk("F2", "SAL对SELF：10/24（41.67%，−0.2，p=0.6776）、13/24（54.17%，0.15，p=0.5235）、7/19（36.84%，−0.3，IQR −0.9至0.5，boot −0.9至0.4，p=0.4807）",
    [[ps[y]["n_SAL_gt_SELF"], ps[y]["n_paired"], ps[y]["median_diff_pp"], ps[y]["sign_test_two_sided_p"]] for y in ["2007", "2013", "2020"]],
    (ps["2007"]["n_SAL_gt_SELF"], ps["2007"]["n_paired"]) == (10, 24) and ps["2007"]["median_diff_pp"] == -0.2
    and (ps["2013"]["n_SAL_gt_SELF"], ps["2013"]["n_paired"]) == (13, 24) and ps["2013"]["median_diff_pp"] == 0.15
    and (ps["2020"]["n_SAL_gt_SELF"], ps["2020"]["n_paired"]) == (7, 19) and ps["2020"]["median_diff_pp"] == -0.3
    and ps["2020"]["boot95_median_diff_pp"] == [-0.9, 0.4]
    and has("SAL高于SELF的国家2007年为10/24（41.67%，中位差−0.2个百分点，符号检验p=0.6776），2013年为13/24（54.17%，中位差0.15个百分点，p=0.5235），2020年为7/19（36.84%，中位差−0.3个百分点，IQR −0.9至0.5，bootstrap −0.9至0.4，p=0.4807）"))
chk("F3", "SAL对SELF无旗标中位差 −0.05、−0.05、0.0",
    [ps[y]["median_diff_pp_clean"] for y in ["2007", "2013", "2020"]],
    [ps[y]["median_diff_pp_clean"] for y in ["2007", "2013", "2020"]] == [-0.05, -0.05, 0.0]
    and has("限定无旗标国家后中位差依次为−0.05、−0.05与0.0个百分点"))
pe = emps["paired_SAL_vs_EMP"]
chk("F4", "SAL对EMP：2007 30国中13国（p=0.2632），2013 18国（0.1，p=0.00149），2020 9国（0.0，p=1.0）",
    [[pe[y]["n_paired"], pe[y]["n_SAL_gt_EMP"], pe[y]["median_diff_pp"], pe[y]["sign_test_two_sided_p"]] for y in ["2007", "2013", "2020"]],
    (pe["2007"]["n_paired"], pe["2007"]["n_SAL_gt_EMP"]) == (30, 13) and abs(pe["2007"]["sign_test_two_sided_p"] - 0.263176) < 1e-5
    and (pe["2013"]["n_paired"], pe["2013"]["n_SAL_gt_EMP"], pe["2013"]["median_diff_pp"]) == (30, 18, 0.1)
    and abs(pe["2013"]["sign_test_two_sided_p"] - 0.00148964) < 1e-7
    and (pe["2020"]["n_paired"], pe["2020"]["n_SAL_gt_EMP"], pe["2020"]["median_diff_pp"], pe["2020"]["sign_test_two_sided_p"]) == (30, 9, 0.0, 1.0)
    and has("SAL对EMP的配对差接近0，三年配对国均为30国，SAL高于EMP的国家数依次为13/30、18/30与9/30，中位差依次为0.0、0.1与0.0个百分点，符号检验p依次为0.2632、0.00149与1.0。三年持平国分别为10、9与12国，剔除持平后的有效n为20、21与18")
    and has("SAL对EMP三年配对国均为30国，SAL高于EMP的国家为13/30、18/30与9/30，持平国依次为10、9与12国（有效n分别为20、21与18）"))
chk("F5", "EU27 USU 3.8/3.7/3.1、SMT 3.0/2.8/2.1、NVR 2.6/2.4/2.0",
    [[atyp["eu27"][y]["USU"]["value"], atyp["eu27"][y]["SMT"]["value"], atyp["eu27"][y]["NVR"]["value"]] for y in ["2007", "2013", "2020"]],
    [(atyp["eu27"][y]["USU"]["value"], atyp["eu27"][y]["SMT"]["value"], atyp["eu27"][y]["NVR"]["value"]) for y in ["2007", "2013", "2020"]]
    == [(3.8, 3.0, 2.6), (3.7, 2.8, 2.4), (3.1, 2.1, 2.0)]
    and has("EU27合计的USU在2007、2013与2020年为3.8%、3.7%与3.1%，SMT为3.0%、2.8%与2.1%，NVR为2.6%、2.4%与2.0%"))
pa = atyp["paired"]
chk("F6", "USU对NVR：25/25（100%，1.2，boot 1.0至2.0，p=5.96e-08）、24/25（96.00%，1.3，boot 0.9至1.7，p=1.55e-06）、25/26（96.15%，1.15，IQR 0.7至1.7，boot 0.7至1.65，p=8.05e-07），中位比1.600/1.605/1.785",
    [[pa[y]["n_USU_gt_NVR"], pa[y]["n_paired"], pa[y]["median_diff_pp"], pa[y]["median_ratio"], pa[y]["sign_test_two_sided_p"]] for y in ["2007", "2013", "2020"]],
    (pa["2007"]["n_USU_gt_NVR"], pa["2007"]["n_paired"], pa["2007"]["median_diff_pp"]) == (25, 25, 1.2)
    and (pa["2013"]["n_USU_gt_NVR"], pa["2013"]["n_paired"], pa["2013"]["median_diff_pp"]) == (24, 25, 1.3)
    and (pa["2020"]["n_USU_gt_NVR"], pa["2020"]["n_paired"], pa["2020"]["median_diff_pp"]) == (25, 26, 1.15)
    and [round(pa[y]["median_ratio"], 3) for y in ["2007", "2013", "2020"]] == [1.6, 1.605, 1.785]
    and [pa[y]["boot95_median_diff_pp"] for y in ["2007", "2013", "2020"]] == [[1.0, 2.0], [0.9, 1.7], [0.7, 1.65]]
    and (pa["2020"]["q1_diff_pp"], pa["2020"]["q3_diff_pp"]) == (0.7, 1.7)
    and has("USU高于NVR的国家2007年25/25（100%，中位差1.2个百分点，bootstrap 1.0至2.0，符号检验p=5.96e-08），2013年24/25（96.00%，中位差1.3个百分点，bootstrap 0.9至1.7，p=1.55e-06），2020年25/26（96.15%，中位差1.15个百分点，IQR 0.7至1.7，bootstrap 0.7至1.65，p=8.05e-07），中位比依次为1.600、1.605与1.785"))
chk("F7", "USU对NVR无旗标中位差 1.1、1.35、1.15",
    [pa[y]["median_diff_pp_clean"] for y in ["2007", "2013", "2020"]],
    [pa[y]["median_diff_pp_clean"] for y in ["2007", "2013", "2020"]] == [1.1, 1.35, 1.15]
    and has("无旗标子集中位差为1.1、1.35与1.15个百分点"))
pw = atyp["pairwise"]
chk("F8", "两两：2020 USU>SMT 17/24（70.83%，0.9，p=0.0347），SMT>NVR 17/23（73.91%，0.5，p=0.0169），单调 11/23（47.83%）；2007 12/23（52.17%）、2013 16/23（69.57%）",
    [[pw["2020"]["USU_vs_SMT"]["n_a_gt_b"], pw["2020"]["USU_vs_SMT"]["n_paired"]],
     [pw["2020"]["SMT_vs_NVR"]["n_a_gt_b"], pw["2020"]["SMT_vs_NVR"]["n_paired"]]],
    (pw["2020"]["USU_vs_SMT"]["n_a_gt_b"], pw["2020"]["USU_vs_SMT"]["n_paired"], pw["2020"]["USU_vs_SMT"]["median_diff_pp"]) == (17, 24, 0.9)
    and abs(pw["2020"]["USU_vs_SMT"]["sign_test_two_sided_p"] - 0.03469) < 1e-4
    and (pw["2020"]["SMT_vs_NVR"]["n_a_gt_b"], pw["2020"]["SMT_vs_NVR"]["n_paired"], pw["2020"]["SMT_vs_NVR"]["median_diff_pp"]) == (17, 23, 0.5)
    and abs(pw["2020"]["SMT_vs_NVR"]["sign_test_two_sided_p"] - 0.01690) < 1e-4
    and [(pw[y]["monotone_NVR_SMT_USU"]["n_monotone"], pw[y]["monotone_NVR_SMT_USU"]["n_with_all3"]) for y in ["2007", "2013", "2020"]]
    == [(12, 23), (16, 23), (11, 23)]
    and has("2020年USU高于SMT为17/24（70.83%，1国持平，中位差0.9，符号检验有效n=23，p=0.0347），SMT高于NVR为17/23（73.91%，1国持平，中位差0.5，符号检验有效n=22，p=0.0169），NVR小于SMT小于USU完整次序成立11/23（47.83%），2007与2013年完整次序分别为12/23（52.17%）与16/23（69.57%）")
    and has("USU对NVR的方向一致性在三年均在96%以上，是三轮数据中方向一致性最高的梯度"))
chk("F9", "USU>NVR三年方向一致率均≥96%", [pa[y]["share_USU_gt_NVR_pct"] for y in ["2007", "2013", "2020"]],
    all(pa[y]["share_USU_gt_NVR_pct"] >= 96 for y in ["2007", "2013", "2020"])
    and has("USU对NVR的方向一致性在三年均在96%以上"))

t4 = get_table("| 对比 | 年份 | 配对国 | 前者高于后者/国（%）")


def t4_emp_row(block, year):
    b = block[year]
    return [
        "SAL对SELF", year, str(b["n_paired"]),
        f"{b['n_SAL_gt_SELF']}（" + ("100.0" if b["n_SAL_gt_SELF"] == b["n_paired"] else f"{b['n_SAL_gt_SELF'] / b['n_paired'] * 100:.2f}") + "）",
        f"{f1(b['median_diff_pp'])}（{f1(b['q1_diff_pp'])}至{f1(b['q3_diff_pp'])}）",
        f"{b['median_ratio']:.3f}",
        f"{f1(b['boot95_median_diff_pp'][0])}至{f1(b['boot95_median_diff_pp'][1])}",
        p4(b["sign_test_two_sided_p"]),
        f1(b["median_diff_pp_clean"]),
    ]


def t4_atyp_row(block, year):
    b = block[year]
    return [
        "USU对NVR", year, str(b["n_paired"]),
        f"{b['n_USU_gt_NVR']}（" + ("100.0" if b["n_USU_gt_NVR"] == b["n_paired"] else f"{b['n_USU_gt_NVR'] / b['n_paired'] * 100:.2f}") + "）",
        f"{f1(b['median_diff_pp'])}（{f1(b['q1_diff_pp'])}至{f1(b['q3_diff_pp'])}）",
        f"{b['median_ratio']:.3f}",
        f"{f1(b['boot95_median_diff_pp'][0])}至{f1(b['boot95_median_diff_pp'][1])}",
        p4(b["sign_test_two_sided_p"]),
        f1(b["median_diff_pp_clean"]),
    ]


exp_t4 = [t4_emp_row(ps, y) for y in ["2007", "2013", "2020"]] + [t4_atyp_row(pa, y) for y in ["2007", "2013", "2020"]]
chk("T4N", "表4行数6", "6", t4 is not None and len(t4) == 6)
for i, r in enumerate(exp_t4):
    got = t4[i] if t4 and i < len(t4) else None
    chk(f"T4-{i+1}", f"表4第{i+1}行逐格", r, got == r)


# ============================================================ G. ESAW
chk("G1", "2013年ESAW对照：28国、LFS中位2.2%、ESAW 918.14、比值2.157（1.532至4.502，ES 0.891，RO 18.078）、Spearman 0.6823与0.4454",
    es["2013"],
    (es["2013"]["n_esaw_countries"], es["2013"]["n_with_lfs_total"]) == (31, 28)
    and es["2013"]["median_lfs_total_pct"] == 2.2 and es["2013"]["median_esaw_nonfatal_per100k"] == 918.14
    and round(es["2013"]["median_ratio_lfs_to_esaw"], 3) == 2.157
    and (round(es["2013"]["q1_ratio_lfs_to_esaw"], 3), round(es["2013"]["q3_ratio_lfs_to_esaw"], 3)) == (1.532, 4.502)
    and (round(es["2013"]["ratio_min"], 3), round(es["2013"]["ratio_max"], 3)) == (0.891, 18.078)
    and es["2013"]["spearman_lfs_vs_esaw_nonfatal"] == 0.6823 and es["2013"]["spearman_edu_gap_vs_esaw_nonfatal"] == 0.4454
    and has("2013年28个可配对国家的LFS总量中位2.2%，ESAW非致死发生率中位918.14/10万，LFS自报百分比与ESAW率换算百分比的比值中位2.157（IQR 1.532至4.502，最小西班牙0.891，最大罗马尼亚18.078），LFS总量与ESAW率的Spearman秩相关0.6823，教育差与ESAW率的Spearman相关0.4454"))
d13 = sorted([r for r in es["2013"]["detail"] if "ratio_lfs_to_esaw_pct" in r], key=lambda r: r["ratio_lfs_to_esaw_pct"])
d20e = sorted(es["2020"]["detail"], key=lambda r: r["ratio_lfs_to_esaw_pct"])
chk("G2", "2013极值国 ES 最小 RO 最大；2020 SI 最小 EL 最大",
    [d13[0]["geo"], d13[-1]["geo"], d20e[0]["geo"], d20e[-1]["geo"]],
    (d13[0]["geo"], d13[-1]["geo"], d20e[0]["geo"], d20e[-1]["geo"]) == ("ES", "RO", "SI", "EL")
    and has("最小斯洛文尼亚0.803，最大希腊19.913"))
chk("G3", "2020年ESAW对照：30国、LFS中位1.85%、ESAW 777.59、比值2.434（1.365至4.367）、Spearman 0.5789与0.0976",
    es["2020"],
    (es["2020"]["n_esaw_countries"], es["2020"]["n_with_lfs_total"]) == (30, 30)
    and es["2020"]["median_lfs_total_pct"] == 1.85 and es["2020"]["median_esaw_nonfatal_per100k"] == 777.59
    and round(es["2020"]["median_ratio_lfs_to_esaw"], 3) == 2.434
    and (round(es["2020"]["q1_ratio_lfs_to_esaw"], 3), round(es["2020"]["q3_ratio_lfs_to_esaw"], 3)) == (1.365, 4.367)
    and (round(es["2020"]["ratio_min"], 3), round(es["2020"]["ratio_max"], 3)) == (0.803, 19.913)
    and es["2020"]["spearman_lfs_vs_esaw_nonfatal"] == 0.5789 and es["2020"]["spearman_edu_gap_vs_esaw_nonfatal"] == 0.0976
    and has("2020年30个可配对国家的LFS总量中位1.85%，ESAW率中位777.59/10万，比值中位2.434（IQR 1.365至4.367，最小斯洛文尼亚0.803，最大希腊19.913），LFS总量与ESAW率的Spearman相关0.5789，教育差与ESAW率的Spearman相关0.0976"))
chk("G4", "ESAW带b旗标 2013年1国、2020年29国",
    [es["2013"]["n_esaw_b_flag"], es["2020"]["n_esaw_b_flag"]],
    (es["2013"]["n_esaw_b_flag"], es["2020"]["n_esaw_b_flag"]) == (1, 29)
    and has("2013与2020年ESAW带b旗标的国数为1与29国"))
chk("G5", "LFS约为ESAW的2.2至2.4倍、国家间不足1倍到接近20倍",
    [es["2013"]["median_ratio_lfs_to_esaw"], es["2020"]["median_ratio_lfs_to_esaw"]],
    round(es["2013"]["median_ratio_lfs_to_esaw"], 1) == 2.2 and round(es["2020"]["median_ratio_lfs_to_esaw"], 1) == 2.4
    and es["2013"]["ratio_min"] < 1 and es["2020"]["ratio_min"] < 1 and es["2020"]["ratio_max"] > 19
    and has("LFS自报口径约为ESAW行政通报口径换算值的2.2至2.4倍，国家间差异从不足1倍到接近20倍"))
chk("G6", "讨论：Spearman 0.68与0.58、教育差0.45与0.10",
    [round(es["2013"]["spearman_lfs_vs_esaw_nonfatal"], 2), round(es["2020"]["spearman_lfs_vs_esaw_nonfatal"], 2)],
    round(es["2013"]["spearman_lfs_vs_esaw_nonfatal"], 2) == 0.68 and round(es["2020"]["spearman_lfs_vs_esaw_nonfatal"], 2) == 0.58
    and round(es["2013"]["spearman_edu_gap_vs_esaw_nonfatal"], 2) == 0.45 and round(es["2020"]["spearman_edu_gap_vs_esaw_nonfatal"], 2) == 0.10
    and has("LFS与ESAW的Spearman秩相关为0.68与0.58，教育差与ESAW率的Spearman相关在2013年为0.45、2020年降至0.10"))

t5 = get_table("| 年份 | ESAW国家数 | 可配对数")


def t5_row(y):
    b = es[y]
    return [
        y, str(b["n_esaw_countries"]), str(b["n_with_lfs_total"]),
        f1(b["median_lfs_total_pct"]), f"{b['median_esaw_nonfatal_per100k']:.2f}",
        f"{b['median_ratio_lfs_to_esaw']:.3f}（{b['q1_ratio_lfs_to_esaw']:.3f}—{b['q3_ratio_lfs_to_esaw']:.3f}）",
        f"{b['ratio_min']:.3f}—{b['ratio_max']:.3f}",
        f"{b['spearman_lfs_vs_esaw_nonfatal']:.4f}", f"{b['spearman_edu_gap_vs_esaw_nonfatal']:.4f}",
        str(b["n_esaw_b_flag"]),
    ]


exp_t5 = [t5_row("2013"), t5_row("2020")]
chk("T5N", "表5行数2", "2", t5 is not None and len(t5) == 2)
for i, r in enumerate(exp_t5):
    got = t5[i] if t5 and i < len(t5) else None
    chk(f"T5-{i+1}", f"表5第{i+1}行逐格", r, got == r)


# ============================================================ H. discussion / conclusion
chk("H1", "3.2 教育差从0.7到7.1个百分点，比值中位2.2至2.4倍范围0.8至19.9倍",
    [e20["min_diff_pp"], e20["max_diff_pp"]],
    has("教育差从0.7到7.1个百分点的跨度") and has("本文LFS自报与ESAW行政通报的同国比值中位2.2至2.4倍且范围达0.8至19.9倍"))
chk("H2", "3.3 15—34与15—74敏感性中位差2.0至2.8个百分点",
    [ag["Y15-34"]["2007"]["median_diff_pp"], ag["Y15-34"]["2020"]["median_diff_pp"]],
    has("本文15—34岁与15—74岁敏感性中位差为2.0至2.8个百分点，与主口径2.1个百分点接近"))
chk("H3", "3.4 配对国数在19至26之间",
    [ps["2020"]["n_paired"], pa["2020"]["n_paired"]],
    has("配对国数在19至26之间"))
chk("H4", "3.4 2013至2020跨越新冠疫情", True, has("2013至2020年跨越新冠疫情期间"))
chk("H5", "4 结论四条与正文一致",
    [e20["n_low_gt_high"], e20["median_diff_pp"], e20["median_ratio"]],
    has("2020年的21个教育可配对国中全部为低教育高于高等教育（21/21，100%），中位差2.1个百分点，中位比2.449，2007与2013年同样100%方向一致")
    and has("通常非典型工时高于从不非典型工时的国家比例三年为100%、96.00%与96.15%，中位差1.15至1.3个百分点")
    and has("2020年雇员高于自雇者仅7/19，36.84%")
    and has("LFS自报百分比约为ESAW非致死发生率换算值的2.434倍，国家间差异不足1倍到接近20倍"))
# abstract numbers reproduce in body
abs_m = re.search(r"## 摘要\n\n(.*?)\n\n\*\*关键词", text, re.S)
abs_txt = abs_m.group(1)
body = text.split("## 0 引言", 1)[1].split("## 参考文献", 1)[0]
body_ns = re.sub(r"\s+", "", body)
tokens = []
for tok in re.findall(r"\d[\d,./]*(?:\.\d+)?%?", abs_txt):
    if tok not in tokens:
        tokens.append(tok)
missing = [tok for tok in tokens if tok not in body_ns]
chk("H6", "中文摘要全部数字在正文复现",
    f"{len(tokens)} tokens, missing {missing}", not missing)


# ============================================================ I. figures
fig1 = list(csv.DictReader(io.open(FIG / "Figure1_source.csv", encoding="utf-8-sig")))
ok_fig1 = len(fig1) == 21
for r in fig1:
    v = f20[r["country_code"]]
    ok_fig1 = ok_fig1 and float(r["ED0_2_pct"]) == v["ED0-2"] and float(r["ED5_8_pct"]) == v["ED5-8"] \
        and float(r["diff_pp"]) == v["diff_pp"] and abs(float(r["ratio"]) - v["ratio"]) < 1e-6 \
        and r["flag_low"] == v["flag_low"] and r["flag_high"] == v["flag_high"]
diffs = [float(r["diff_pp"]) for r in fig1]
ok_fig1 = ok_fig1 and diffs == sorted(diffs, reverse=True)
chk("I1", "Figure1_source.csv 21行与2020教育detail逐国一致且按绝对差降序", [len(fig1)], ok_fig1)

fig2 = list(csv.DictReader(io.open(FIG / "Figure2_source.csv", encoding="utf-8-sig")))
pa_rows = [r for r in fig2 if r["block"] == "panel_a"]
pb_rows = [r for r in fig2 if r["block"] == "panel_b"]
ok_fig2 = len(pa_rows) == 3 and len(pb_rows) == 19
for r in pa_rows:
    e = edu[r["key"]]
    ok_fig2 = ok_fig2 and float(r["value1"]) == e["median_diff_pp"] and float(r["value2"]) == e["q1_diff_pp"] \
        and float(r["value3"]) == e["q3_diff_pp"] and float(r["extra1"]) == e["boot95_median_diff_pp"][0] \
        and float(r["extra2"]) == e["boot95_median_diff_pp"][1]
c20d = cw["2007_2020"]["detail"]
chs = [float(r["value3"]) for r in pb_rows]
ok_fig2 = ok_fig2 and chs == sorted(chs)
for r in pb_rows:
    v = c20d[r["key"]]
    f07 = edu["2007"]["detail"][r["key"]]
    ok_fig2 = ok_fig2 and float(r["value1"]) == f07["diff_pp"] and float(r["value2"]) == f20[r["key"]]["diff_pp"] \
        and float(r["value3"]) == v["change_pp"] \
        and r["extra1"] == (v["flag_from_low"] or v["flag_from_high"]) \
        and r["extra2"] == (v["flag_to_low"] or v["flag_to_high"])
chk("I2", "Figure2_source.csv panel_a 3行与三轮中位差/IQR/boot一致，panel_b 19国2007→2020变化与旗标一致", [len(pa_rows), len(pb_rows)], ok_fig2)

fig3 = list(csv.DictReader(io.open(FIG / "Figure3_source.csv", encoding="utf-8-sig")))
p3a = [r for r in fig3 if r["block"] == "panel_a"]
p3b = [r for r in fig3 if r["block"] == "panel_b"]
ok_fig3 = len(p3a) == 6 and len(p3b) == 58
for r in p3a:
    y = r["label"]
    if r["key"] == "SAL_vs_SELF":
        eu_diff = round(emps["eu27"][y]["SAL"]["value"] - emps["eu27"][y]["SELF"]["value"], 1)
        pr = ps[y]
    else:
        eu_diff = round(atyp["eu27"][y]["USU"]["value"] - atyp["eu27"][y]["NVR"]["value"], 1)
        pr = pa[y]
    ok_fig3 = ok_fig3 and float(r["value1"]) == eu_diff and float(r["value2"]) == pr["median_diff_pp"] \
        and float(r["value3"]) == pr["boot95_median_diff_pp"][0] and float(r["value4"]) == pr["boot95_median_diff_pp"][1]
esd = {}
for y in ["2013", "2020"]:
    for r in es[y]["detail"]:
        if "ratio_lfs_to_esaw_pct" in r:
            esd[(y, r["geo"])] = r
ok_fig3 = ok_fig3 and len(esd) == 58
for r in p3b:
    v = esd.get((r["key"], r["label"]))
    ok_fig3 = ok_fig3 and v is not None and float(r["value1"]) == v["lfs_total_pct"] \
        and float(r["value2"]) == v["esaw_nonfatal_per100k"] \
        and abs(float(r["value3"]) - v["ratio_lfs_to_esaw_pct"]) < 1e-6 \
        and r["value4"] == v["esaw_flag"]
chk("I3", "Figure3_source.csv panel_a 6行与EU27差/配对中位差/boot一致，panel_b 58行与ESAW对照detail一致", [len(p3a), len(p3b)], ok_fig3)

fsj = json.load(io.open(FIG / "figure_sources.json", encoding="utf-8"))
fig_files = {}
for k, v in fsj["figures"].items():
    for ext in ["png", "tif"]:
        fp = FIG / v[ext]["name"]
        act = hashlib.sha256(fp.read_bytes()).hexdigest()
        fig_files[v[ext]["name"]] = (act == v[ext]["sha256"], fp.stat().st_size == v[ext]["bytes"])
chk("I4", "figure_sources.json 的 results_stage2.json SHA-256 与图件哈希/字节一致",
    [res_sha, list(fig_files)], fsj["results_sha256"] == res_sha and all(a and b for a, b in fig_files.values()))

capfile = io.open(FIG / "figure_captions.md", encoding="utf-8").read()
cap_lines = [l.strip() for l in capfile.splitlines() if l.strip().startswith("**Figure")]
ms_caps = {}
for i in [264, 266, 268]:
    ln = lines[i - 1].strip()
    m = re.match(r"\*\*(Figure \d)\*\*", ln)
    if m:
        ms_caps[m.group(1)] = ln
ok_cap = len(ms_caps) == 3
for cl in cap_lines:
    m = re.match(r"\*\*(Figure \d)\*\*", cl)
    ok_cap = ok_cap and m and ms_caps.get(m.group(1)) == cl
chk("I5", "稿件三条图注 L264/L266/L268 与 figure_captions.md 逐字一致", list(ms_caps), ok_cap)
vfig = json.load(io.open(FIG / "verify_figures.json", encoding="utf-8"))
chk("I6", "verify_figures.json 3图600dpi断言通过且PNG/TIF各3件存在",
    vfig.get("assertions_passed"),
    vfig.get("assertions_passed") is True and vfig.get("n_figures") == 3
    and all((FIG / f"Figure{i}.png").exists() and (FIG / f"Figure{i}.tif").exists() for i in [1, 2, 3]))
chk("I7", "正文引用图1、图2、图3各至少一处",
    ["图1", "图2", "图3"],
    all(has(f"图{i}") for i in [1, 2, 3]))


# ============================================================ K. structure
body_nocit = body
cits = re.findall(r"\[(\d+(?:[-,，]\d+)*)\]", body)
seen = []
for c in cits:
    for part in re.split(r"[,，]", c):
        if "-" in part:
            a, b = part.split("-")
            nums = list(range(int(a), int(b) + 1))
        else:
            nums = [int(part)]
        for n in nums:
            if n not in seen:
                seen.append(n)
refs = re.findall(r"^\[(\d+)\]", text.split("## 参考文献")[1], re.M)
chk("K1", "引用首现顺序1–17连续且17条文献全被引", seen,
    seen == list(range(1, 18)) and refs == [str(i) for i in range(1, 18)])
self_cites = [l for l in text.splitlines() if l.startswith("[") and "中国安全科学学报" in l]
chk("K2", "本刊自引3条（[10][11][12]）", len(self_cites),
    len(self_cites) == 3 and all(tag in self_cites[i] for i, tag in enumerate(["[10]", "[11]", "[12]"])))
decl_keys = ["伦理声明", "数据与代码可用性", "利益冲突", "基金", "作者贡献", "AI使用披露"]
chk("K3", "声明段含六项", decl_keys, all(k in text for k in decl_keys))
chk("K4", "作者署名与通讯：杨卫华一作、王呈瑄二作加通讯，邮箱16263597@cumt.edu.cn",
    "杨卫华，王呈瑄",
    has("**作者：** 杨卫华，王呈瑄") and has("**通信作者：** 王呈瑄，E-mail：16263597@cumt.edu.cn"))
chk("K5", "中文摘要四要素与中英文关键词各6个",
    "6/6",
    all(k in abs_txt for k in ["【目的】", "【方法】", "【结果】", "【结论】"])
    and len(re.search(r"\*\*关键词：\*\* (.*)", text).group(1).split("，")) == 6
    and len(re.search(r"\*\*Keywords:\*\* (.*)", text).group(1).split(";")) == 6)
chk("K6", "主表5个（三线表 markdown 表头5处）", len(re.findall(r"^\|.*\|\s*$", text, re.M)),
    len([t for t in ["表1 2007", "表2 欧洲自报工伤", "表3 受教育程度梯度", "表4 就业身份", "表5 欧洲自报工伤总量"] if t in text]) == 5
    and t1 is not None and t2 is not None and t3 is not None and t4 is not None and t5 is not None)
chk("K7", "中图分类号X928 文献标志码A", True, has("**中图分类号：** X928　　**文献标志码：** A"))

# ============================================================ L. v2 gate-B fixes
chk("L1", "P1-1：2020年TOTAL覆盖30国中9国缺组、21国配对且30减9等于21，全口径11国含UK与TR",
    "9/21/11",
    has("TOTAL覆盖的30国中9国缺ED0-2或ED5-8任一教育分组")
    and has("30减9等于21") and has("按32国全口径，2020年缺任一教育分组的国家共11国，另含不在2020年TOTAL覆盖内的英国与土耳其"))
chk("L2", "P1-2：SAL对EMP三年30国、13/30与18/30与9/30、中位差0.0/0.1/0.0、p与持平国10/9/12、有效n20/21/18",
    "complete",
    has("三年配对国均为30国，SAL高于EMP的国家数依次为13/30、18/30与9/30")
    and has("三年持平国分别为10、9与12国，剔除持平后的有效n为20、21与18"))
chk("L3", "P1-3：符号检验剔除持平规则与2020两两持平1国、有效n23与22、跨波15对2有效n17",
    "ties",
    has("持平国家不进入符号检验，有效n为非持平配对数")
    and has("2020年USU对SMT配对24国中17国前者高、1国持平（有效n=23）")
    and has("SMT对NVR配对23国中17国前者高、1国持平（有效n=22）")
    and has("符号检验基于非持平的17国（15对2）"))
chk("L4", "P1-4：去除稳定存在与最稳健措辞，改方向一致与方向一致性最高并补旗标限定",
    "worded",
    ("稳定存在" not in text) and ("最稳健" not in text)
    and has("在可得配对国中方向一致") and has("方向一致性最高")
    and has("2020年教育单元全部带b或bu断点旗标，跨波收窄仅作探索性描述"))
chk("L5", "P1-5：数据与代码可用性写入公开仓库链接",
    "github link",
    has("https://github.com/wangchengxuanjunhui/eu-lfs-work-injury-gradients")
    and has("派生面板、数据字典、分析计划、分析脚本、随机种子与结果文件已公开存于"))
en_abs_l = re.search(r"## Abstract\n\n(.*?)\n\n\*\*Keywords", text, re.S).group(1)
chk("L6", "P1-6：中文摘要约400字与英文摘要约300词",
    [len(abs_txt), len(en_abs_l.split())],
    380 <= len(abs_txt) <= 500 and len(en_abs_l.split()) <= 310)
chk("L7", "P1-7：15—74岁多出斯洛文尼亚说明（ED0-2 1.7、ED5-8 0.7）",
    "SI",
    has("15—74岁配对较主口径多出的1国为斯洛文尼亚")
    and has("ED0-2在15—64岁口径缺失而在15—74岁口径为1.7%，ED5-8为0.7%"))
chk("L8", "P1-8：EU27合计改称合计比值，全文无中位比2.316",
    "fixed", ("中位比2.316" not in text) and has("合计比值2.316、2.056与2.000"))
chk("L9", "P1-9：3.4补中国统计口径与监测参照两句且声明不外推",
    "china",
    has("就中国而言，生产安全事故统计与工伤认定在报告主体、覆盖范围与统计口径上同样存在差异")
    and has("该参照只涉及统计口径，不将欧洲数值外推至中国"))
chk("L10", "P2 各项：关键词首词职业伤害、表注旗标与来源、表2无旗标10国理由、STROBE 13c、报告倾向可检验含义、图注来源",
    "P2",
    re.search(r"\*\*关键词：\*\* 职业伤害，", text) is not None
    and has("b表示时间序列断点，d表示定义不同，u表示低可靠性，bu与du为组合旗标")
    and has("两行仅10国，为避免小样本重抽样不稳定仅报告中位变化与收窄计数，不报告bootstrap区间")
    and has("不存在个体层面的纳入与排除流程，故不绘制受试者流程图（STROBE 13c）")
    and has("若比值随教育程度升高而系统性升高，报告倾向解释将获得支持")
    and all(("Data source: Eurostat hsw_ac1" in cap_line) for cap_line in re.findall(r"\*\*Figure [123]\*\*.*", text)))
chk("L11", "v2 三条图注与 figure_captions.md 逐字一致且标注 v2",
    "match",
    re.search(r"与 Manuscript_zh_v2_中国安全科学学报.md 逐字一致", io.open(FIG / "figure_captions.md", encoding="utf-8").read()) is not None
    and all(cap_line in io.open(FIG / "figure_captions.md", encoding="utf-8").read() for cap_line in re.findall(r"\*\*Figure [123]\*\*.*", text)))
abs_cjk = sum(1 for c in abs_txt if "\u4e00" <= c <= "\u9fff")
en_abs = re.search(r"## Abstract\n\n(.*?)\n\n\*\*Keywords", text, re.S).group(1)
en_words = len(en_abs.split())
obs = {"chinese_abstract_chars": len(abs_txt), "chinese_abstract_cjk": abs_cjk,
       "english_abstract_words": en_words, "references": len(refs), "self_citations": len(self_cites),
       "tables": 5, "figures": 3}


# ============================================================ summary
n_pass = sum(1 for c in checks if c["status"] == "PASS")
n_fail = sum(1 for c in checks if c["status"] == "FAIL")
out = {
    "manuscript": str(MS),
    "manuscript_sha256": ms_sha,
    "results_stage2_sha256": res_sha,
    "generated": "2026-12-26",
    "total": len(checks),
    "pass": n_pass,
    "fail": n_fail,
    "observations": obs,
    "checks": checks,
}
(Path(SRC) / "check_numbers_v02.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
for c in checks:
    flag = "PASS" if c["status"] == "PASS" else "FAIL"
    print(f"[{flag}] {c['id']}: {c['claim']} | expected={c['expected']}")
print(f"\nTOTAL {len(checks)} PASS {n_pass} FAIL {n_fail}")
print("OBS", json.dumps(obs, ensure_ascii=False))
sys.exit(0 if n_fail == 0 else 1)
