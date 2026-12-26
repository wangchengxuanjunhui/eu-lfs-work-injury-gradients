# -*- coding: utf-8 -*-
"""round-015 候选 2（欧洲 LFS 自报工伤受教育程度、就业身份与非典型工时梯度）
阶段 3 中文投稿稿（《中国安全科学学报》）Figure 1-3 绘制脚本。

数据来源：论文流水线/阶段2-LFS教育梯度/results_stage2.json（只读，不重算）
输出目录：论文流水线/阶段3-LFS教育梯度/figures/
  Figure1.png / Figure1.tif / Figure1_source.csv
  Figure2.png / Figure2.tif / Figure2_source.csv
  Figure3.png / Figure3.tif / Figure3_source.csv
  figure_sources.json / figure_captions.md / verify_figures.json
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
S2 = BASE / "阶段2-LFS教育梯度"
S3 = BASE / "阶段3-LFS教育梯度"
OUT = S3 / "figures"
OUT.mkdir(exist_ok=True)
RES = S2 / "results_stage2.json"

with open(RES, encoding="utf-8") as fh:
    R = json.load(fh)

CN = {
    "AT": "奥地利", "BE": "比利时", "BG": "保加利亚", "CH": "瑞士",
    "CY": "塞浦路斯", "CZ": "捷克", "DE": "德国", "DK": "丹麦",
    "EE": "爱沙尼亚", "EL": "希腊", "ES": "西班牙", "FI": "芬兰",
    "FR": "法国", "HR": "克罗地亚", "HU": "匈牙利", "IE": "爱尔兰",
    "IS": "冰岛", "IT": "意大利", "LT": "立陶宛", "LU": "卢森堡",
    "LV": "拉脱维亚", "MT": "马耳他", "NL": "荷兰", "NO": "挪威",
    "PL": "波兰", "PT": "葡萄牙", "RO": "罗马尼亚", "SE": "瑞典",
    "SI": "斯洛文尼亚", "SK": "斯洛伐克", "UK": "英国", "TR": "土耳其",
}

BLUE = "#2166ac"
ORANGE = "#d95f02"
GREY = "#666666"
LIGHTBLUE = "#9ecae1"
WAVE_COLORS = {"2007": "#9ecae1", "2013": "#4292c6", "2020": "#08519c"}
WAVES = ["2007", "2013", "2020"]

plt.rcParams.update({
    "font.family": "SimSun",
    "axes.unicode_minus": False,
    "font.size": 7.2,
    "axes.titlesize": 7.6,
    "axes.labelsize": 7.2,
    "xtick.labelsize": 6.8,
    "ytick.labelsize": 6.8,
    "legend.fontsize": 6.4,
    "figure.dpi": 150,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "mathtext.default": "regular",
})


def save(fig, stem):
    p_png = OUT / (stem + ".png")
    p_tif = OUT / (stem + ".tif")
    fig.savefig(p_png, dpi=600, bbox_inches="tight", facecolor="white", pad_inches=0.02)
    fig.savefig(p_tif, dpi=600, bbox_inches="tight", facecolor="white", pad_inches=0.02,
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
    return p_png, p_tif


def write_csv(name, header, rows):
    p = OUT / name
    with open(p, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    return p


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fmt1(v):
    v = round(float(v), 2)
    if abs(v - round(v)) < 1e-9:
        return f"{v:.1f}"
    return f"{v:.2f}"


# ------------------------------------------------------------------ 取数与断言
e07, e13, e20 = R["education"]["2007"], R["education"]["2013"], R["education"]["2020"]
assert (e07["n_paired"], e13["n_paired"], e20["n_paired"]) == (23, 21, 21)
assert (e07["median_diff_pp"], e13["median_diff_pp"], e20["median_diff_pp"]) == (2.6, 2.0, 2.1)
assert (e20["median_ED0_2"], e20["median_ED5_8"]) == (3.6, 1.4)
assert (e20["q1_diff_pp"], e20["q3_diff_pp"]) == (1.1, 2.5)
assert e20["n_low_gt_high"] == 21 and e20["share_low_gt_high_pct"] == 100.0
assert e20["wilson_low_gt_high"] == [0.8454, 1.0]
assert (e20["min_diff_pp"], e20["max_diff_pp"]) == (0.7, 7.1)
assert len(e20["detail"]) == 21
assert sum(1 for v in e20["detail"].values() if v["diff_pp"] > 0) == 21
assert all(("b" in (v["flag_low"] + v["flag_high"])) for v in e20["detail"].values())
assert e20["detail"]["CH"]["diff_pp"] == 7.1 and e20["detail"]["HU"]["diff_pp"] == 0.7

cw = R["cross_wave"]
assert [(c["from"], c["to"]) for c in cw] == [("2007", "2013"), ("2013", "2020"), ("2007", "2020")]
cw_long = cw[2]
assert cw_long["n_paired"] == 19
assert (cw_long["n_narrowed"], cw_long["n_widened"], cw_long["n_tied"]) == (15, 2, 2)
assert cw_long["median_change_pp"] == -0.5
assert abs(cw_long["sign_test_two_sided_p"] - 0.00235) < 1e-5
assert len(cw_long["detail"]) == 19
assert sum(1 for v in cw_long["detail"].values() if v["change_pp"] < 0) == 15
assert sum(1 for v in cw_long["detail"].values() if v["change_pp"] > 0) == 2
assert sum(1 for v in cw_long["detail"].values() if v["change_pp"] == 0) == 2

emp_eu = R["employment_status"]["eu27"]
aty_eu = R["atypical_time"]["eu27"]
sal_self_eu = {y: round(emp_eu[y]["SAL"]["value"] - emp_eu[y]["SELF"]["value"], 4)
               for y in ("2007", "2013", "2020")}
usu_nvr_eu = {y: round(aty_eu[y]["USU"]["value"] - aty_eu[y]["NVR"]["value"], 4)
              for y in ("2007", "2013", "2020")}
assert sal_self_eu == {"2007": 0.8, "2013": 0.7, "2020": 0.5}, sal_self_eu
assert usu_nvr_eu == {"2007": 1.2, "2013": 1.3, "2020": 1.1}, usu_nvr_eu
p_sal = R["employment_status"]["paired_SAL_vs_SELF"]
p_usu = R["atypical_time"]["paired"]
assert [(p_sal[y]["n_paired"], p_sal[y]["n_SAL_gt_SELF"]) for y in ("2007", "2013", "2020")] == \
       [(24, 10), (24, 13), (19, 7)]
assert [p_sal[y]["median_diff_pp"] for y in ("2007", "2013", "2020")] == [-0.2, 0.15, -0.3]
assert [(p_usu[y]["n_paired"], p_usu[y]["n_USU_gt_NVR"]) for y in ("2007", "2013", "2020")] == \
       [(25, 25), (25, 24), (26, 25)]
assert [p_usu[y]["median_diff_pp"] for y in ("2007", "2013", "2020")] == [1.2, 1.3, 1.15]

esaw = R["esaw_comparison"]
esaw_rows = {}
for y in ("2013", "2020"):
    rows = [r for r in esaw[y]["detail"] if r.get("lfs_total_pct") is not None]
    esaw_rows[y] = rows
assert len(esaw_rows["2013"]) == 28 and len(esaw_rows["2020"]) == 30
assert esaw["2013"]["median_lfs_total_pct"] == 2.2 and esaw["2020"]["median_lfs_total_pct"] == 1.85
assert esaw["2013"]["median_esaw_nonfatal_per100k"] == 918.14 and \
       esaw["2020"]["median_esaw_nonfatal_per100k"] == 777.59
assert abs(esaw["2013"]["median_ratio_lfs_to_esaw"] - 2.1568) < 1e-3
assert abs(esaw["2020"]["median_ratio_lfs_to_esaw"] - 2.4339) < 1e-3
assert esaw["2013"]["spearman_lfs_vs_esaw_nonfatal"] == 0.6823 and \
       esaw["2020"]["spearman_lfs_vs_esaw_nonfatal"] == 0.5789
for y in ("2013", "2020"):
    for r in esaw_rows[y]:
        assert r["geo"] in CN, r["geo"]


# ------------------------------------------------------------------ Figure 1
def figure1():
    detail = e20["detail"]
    items = sorted(detail.items(), key=lambda kv: (-kv[1]["diff_pp"], kv[0]))
    n = len(items)
    fig, ax = plt.subplots(figsize=(6.4, 6.5))

    for i, (geo, v) in enumerate(items):
        lo, hi = v["ED0-2"], v["ED5-8"]
        ax.plot([hi, lo], [i, i], color="#bbbbbb", linewidth=1.1, zorder=1)
        ax.scatter([lo], [i], s=24, color=BLUE, zorder=3, marker="o")
        ax.scatter([hi], [i], s=20, color=ORANGE, zorder=3, marker="s")
        ax.text(14.3, i, f"+{v['diff_pp']:.1f}", va="center", ha="right",
                fontsize=6.3, color="#222222")

    labels = []
    for geo, v in items:
        fl = "bu" if "bu" in (v["flag_low"] + v["flag_high"]) else "b"
        labels.append(f"{CN[geo]} {geo} [{fl}]")
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=6.5)
    ax.set_ylim(n + 0.9, -0.7)
    ax.set_xlim(0, 15.8)
    ax.set_xticks(np.arange(0, 14, 2))
    ax.set_xlabel("过去12个月自报工伤比例 / %")
    ax.set_title("2020年21个可配对国家的教育梯度（按绝对差降序）", loc="left", pad=4)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#e6e6e6", linewidth=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.text(14.3, -0.75, "绝对差/pp", ha="right", va="bottom", fontsize=6.2, color=GREY)
    ax.text(0.2, n + 0.55,
            "中位差 2.1 pp（IQR 1.1—2.5）；21/21 低教育高于高等教育；方括号内为断点旗标 b 或 bu",
            ha="left", va="center", fontsize=6.2, color="#222222")

    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=BLUE,
               markersize=4.2, label="低教育 ED0-2"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=ORANGE,
               markersize=4.0, label="高等教育 ED5-8"),
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.42, -0.085),
              ncol=2, frameon=False, fontsize=6.5)

    fig.subplots_adjust(left=0.20, right=0.985, top=0.955, bottom=0.105)
    p_png, p_tif = save(fig, "Figure1")

    header = ["country_code", "country_cn", "ED0_2_pct", "ED5_8_pct",
              "diff_pp", "ratio", "flag_low", "flag_high"]
    rows = [[geo, CN[geo], v["ED0-2"], v["ED5-8"], v["diff_pp"], v["ratio"],
             v["flag_low"], v["flag_high"]] for geo, v in items]
    csv_p = write_csv("Figure1_source.csv", header, rows)
    return p_png, p_tif, csv_p


# ------------------------------------------------------------------ Figure 2
def figure2():
    fig = plt.figure(figsize=(6.6, 3.55))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.55], wspace=0.30)
    axA = fig.add_subplot(gs[0])
    axB = fig.add_subplot(gs[1])

    # (a) median absolute difference with IQR
    waves = ["2007", "2013", "2020"]
    edus = [e07, e13, e20]
    med = [e["median_diff_pp"] for e in edus]
    q1 = [e["q1_diff_pp"] for e in edus]
    q3 = [e["q3_diff_pp"] for e in edus]
    ns = [e["n_paired"] for e in edus]
    x = np.arange(3)
    yerr = np.array([[med[i] - q1[i] for i in range(3)],
                     [q3[i] - med[i] for i in range(3)]])
    axA.errorbar(x, med, yerr=yerr, fmt="o-", color=BLUE, ecolor="#444444",
                 markersize=4.2, linewidth=1.0, elinewidth=1.0, capsize=3.0, capthick=0.8,
                 zorder=3)
    for i in range(3):
        axA.text(x[i], q3[i] + 0.18, f"{med[i]:.1f}", ha="center", va="bottom",
                 fontsize=6.5, color="#222222")
    axA.set_xticks(x)
    axA.set_xticklabels([f"{y}\n(n={n})" for y, n in zip(waves, ns)], fontsize=6.6)
    axA.set_ylim(0, 4.8)
    axA.set_xlim(-0.55, 2.55)
    axA.set_ylabel("国家配对中位差 / 个百分点")
    axA.set_title("(a) 三轮中位差及四分位距", loc="left", pad=4)
    axA.spines[["top", "right"]].set_visible(False)
    axA.grid(axis="y", color="#e6e6e6", linewidth=0.5)
    axA.set_axisbelow(True)

    # (b) paired change 2007 -> 2020 for 19 countries
    det = cw_long["detail"]
    items = sorted(det.items(), key=lambda kv: (kv[1]["change_pp"], kv[0]))
    n = len(items)
    vals = [v["change_pp"] for _, v in items]
    colors = [BLUE if v < 0 else (ORANGE if v > 0 else "#999999") for v in vals]
    ypos = np.arange(n)
    axB.barh(ypos, vals, height=0.72, color=colors, zorder=2)
    axB.axvline(0, color="#333333", linewidth=0.7, zorder=3)
    for i, v in enumerate(vals):
        va_off = -0.08 if v < 0 else 0.08
        ha = "right" if v < 0 else "left"
        axB.text(v + va_off, i, fmt1(v) if abs(v) > 1e-9 else "0.0",
                 ha=ha, va="center", fontsize=5.5, color="#222222")
    axB.set_yticks(ypos)
    axB.set_yticklabels([f"{CN[g]} {g}" for g, _ in items], fontsize=6.0)
    axB.set_ylim(n - 0.4, -1.95)
    axB.set_xlim(-2.45, 1.55)
    axB.set_xlabel("国家绝对差变化（2020减2007）/ 个百分点")
    axB.set_title("(b) 2007至2020年19个配对国的变化", loc="left", pad=4)
    axB.spines[["top", "right"]].set_visible(False)
    axB.grid(axis="x", color="#e6e6e6", linewidth=0.5)
    axB.set_axisbelow(True)
    axB.text(0.012, 0.988,
             "收窄15 / 扩大2 / 持平2，中位变化 -0.5 pp，p = 0.00235",
             transform=axB.transAxes, ha="left", va="top", fontsize=6.0, color=GREY,
             zorder=5)

    fig.subplots_adjust(left=0.095, right=0.985, top=0.915, bottom=0.17)
    p_png, p_tif = save(fig, "Figure2")

    header = ["block", "key", "label_cn", "value1", "value2", "value3", "extra1", "extra2"]
    rows = []
    for i, y in enumerate(waves):
        rows.append(["panel_a", y, f"median_diff_pp", med[i], q1[i], q3[i],
                     edus[i]["boot95_median_diff_pp"][0], edus[i]["boot95_median_diff_pp"][1]])
    for g, v in items:
        rows.append(["panel_b", g, CN[g], round(v["from"], 3), round(v["to"], 3),
                     round(v["change_pp"], 3), v["flag_from_low"], v["flag_to_low"]])
    csv_p = write_csv("Figure2_source.csv", header, rows)
    return p_png, p_tif, csv_p


# ------------------------------------------------------------------ Figure 3
def figure3():
    fig = plt.figure(figsize=(6.6, 3.75))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.42, 1.0], wspace=0.28)
    axA = fig.add_subplot(gs[0])
    axB = fig.add_subplot(gs[1])

    # (a) EU27 aggregate difference vs country-paired median difference
    waves = ["2007", "2013", "2020"]
    xpos = [0.0, 1.0, 2.0, 3.9, 4.9, 5.9]
    agg = [sal_self_eu[y] for y in waves] + [usu_nvr_eu[y] for y in waves]
    med = [p_sal[y]["median_diff_pp"] for y in waves] + [p_usu[y]["median_diff_pp"] for y in waves]
    lo = [p_sal[y]["boot95_median_diff_pp"][0] for y in waves] + \
         [p_usu[y]["boot95_median_diff_pp"][0] for y in waves]
    hi = [p_sal[y]["boot95_median_diff_pp"][1] for y in waves] + \
         [p_usu[y]["boot95_median_diff_pp"][1] for y in waves]
    w = 0.36
    xa = np.array(xpos)
    axA.bar(xa - w / 2, agg, w, color=BLUE, label="EU27 合计差", zorder=2)
    yerr = np.array([[med[i] - lo[i] for i in range(6)],
                     [hi[i] - med[i] for i in range(6)]])
    axA.bar(xa + w / 2, med, w, color=ORANGE, label="国家配对中位差", zorder=2)
    axA.errorbar(xa + w / 2, med, yerr=yerr, fmt="none", ecolor="#333333",
                 elinewidth=0.8, capsize=2.0, capthick=0.7, zorder=3)
    for i in range(6):
        # EU27 aggregate: white value inside the top of the blue bar
        axA.text(xa[i] - w / 2, agg[i] - 0.06, fmt1(agg[i]), ha="center", va="top",
                 fontsize=5.5, color="white", zorder=4)
        # paired median: above the upper error bar (or below the lower one if negative)
        if med[i] >= 0:
            axA.text(xa[i] + w / 2, hi[i] + 0.06, fmt1(med[i]), ha="center", va="bottom",
                     fontsize=5.6, color="#222222")
        else:
            axA.text(xa[i] + w / 2, lo[i] - 0.06, fmt1(med[i]), ha="center", va="top",
                     fontsize=5.6, color="#222222")
    axA.axhline(0, color="#333333", linewidth=0.7, zorder=3)
    axA.axvline(2.95, color="#cccccc", linewidth=0.6, linestyle="--", zorder=1)
    axA.set_xticks(xa)
    axA.set_xticklabels(waves * 2, fontsize=6.5)
    axA.text(1.0, -0.205, "SAL - SELF（就业身份）", transform=axA.get_xaxis_transform(),
             ha="center", va="top", fontsize=6.5)
    axA.text(4.9, -0.205, "USU - NVR（非典型工时）", transform=axA.get_xaxis_transform(),
             ha="center", va="top", fontsize=6.5)
    axA.set_ylim(-1.55, 2.45)
    axA.set_xlim(-0.75, 6.65)
    axA.set_ylabel("自报工伤比例之差 / 个百分点")
    axA.set_title("(a) EU27 合计差与国家配对中位差", loc="left", pad=4)
    axA.spines[["top", "right"]].set_visible(False)
    axA.grid(axis="y", color="#e6e6e6", linewidth=0.5)
    axA.set_axisbelow(True)
    axA.legend(loc="upper center", bbox_to_anchor=(0.5, -0.225), ncol=2,
               frameon=False, fontsize=6.3)

    # (b) LFS total % vs ESAW non-fatal rate, 2013 and 2020
    markers = {"2013": ("o", "#4292c6"), "2020": ("s", "#d95f02")}
    for y in ("2013", "2020"):
        rows = esaw_rows[y]
        xs = np.array([r["esaw_nonfatal_per100k"] for r in rows], dtype=float)
        ys = np.array([r["lfs_total_pct"] for r in rows], dtype=float)
        mk, col = markers[y]
        lab = f"{y}（n={len(rows)}，Spearman={esaw[y]['spearman_lfs_vs_esaw_nonfatal']:.3f}）"
        axB.scatter(xs, ys, s=13, marker=mk, color=col, edgecolors="white",
                    linewidths=0.35, alpha=0.9, label=lab, zorder=3)
    xref = np.array([70.0, 3200.0])
    r13 = esaw["2013"]["median_ratio_lfs_to_esaw"]
    r20 = esaw["2020"]["median_ratio_lfs_to_esaw"]
    axB.fill_between(xref, r13 * xref / 1000.0, r20 * xref / 1000.0,
                     color="#bbbbbb", alpha=0.35, zorder=1)
    axB.plot(xref, r13 * xref / 1000.0, color="#777777", linewidth=0.7, linestyle="--", zorder=2)
    axB.plot(xref, r20 * xref / 1000.0, color="#777777", linewidth=0.7, linestyle=":", zorder=2)
    axB.set_xscale("log")
    axB.set_yscale("log")
    axB.set_xlim(60, 3500)
    axB.set_ylim(0.35, 12.0)
    axB.set_xlabel("ESAW 非致死发生率 /（10万就业者）")
    axB.set_ylabel("LFS 自报工伤总量 / %")
    axB.set_title("(b) LFS 自报总量与 ESAW 发生率", loc="left", pad=4)
    axB.spines[["top", "right"]].set_visible(False)
    axB.grid(color="#eeeeee", linewidth=0.4)
    axB.set_axisbelow(True)

    ex = {"2013": {"RO": (4, -8, "left"), "ES": (-6, 7, "right")},
          "2020": {"EL": (4, -8, "left"), "SI": (-6, 7, "right")}}
    for y in ("2013", "2020"):
        d = {r["geo"]: r for r in esaw_rows[y]}
        for g, (dx, dy, ha) in ex[y].items():
            r = d[g]
            axB.annotate(f"{CN[g]} {g}", xy=(r["esaw_nonfatal_per100k"], r["lfs_total_pct"]),
                         xytext=(dx, dy), textcoords="offset points", fontsize=5.6,
                         color="#333333", ha=ha)
    axB.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#cccccc",
               fontsize=5.6, handletextpad=0.4, borderpad=0.35, labelspacing=0.3,
               framealpha=0.92)
    axB.text(0.98, 0.02, "灰色带：中位比值 2.16-2.43\n（LFS% ÷ ESAW% 换算值）",
             transform=axB.transAxes, ha="right", va="bottom", fontsize=5.6, color=GREY,
             linespacing=1.2)

    fig.subplots_adjust(left=0.085, right=0.985, top=0.92, bottom=0.275)
    p_png, p_tif = save(fig, "Figure3")

    header = ["block", "key", "label", "value1", "value2", "value3", "value4"]
    rows = []
    for i in range(6):
        comp = "SAL_vs_SELF" if i < 3 else "USU_vs_NVR"
        rows.append(["panel_a", comp, waves[i % 3], agg[i], med[i], lo[i], hi[i]])
    for y in ("2013", "2020"):
        for r in esaw_rows[y]:
            rows.append(["panel_b", y, r["geo"], r["lfs_total_pct"],
                         r["esaw_nonfatal_per100k"], r["ratio_lfs_to_esaw_pct"],
                         r["esaw_flag"]])
    csv_p = write_csv("Figure3_source.csv", header, rows)
    return p_png, p_tif, csv_p


if __name__ == "__main__":
    r1 = figure1()
    r2 = figure2()
    r3 = figure3()

    caps = """# 图注（与 Manuscript_zh_v1_中国安全科学学报.md 逐字一致）

**Figure 1** 2020年21个可配对国家低教育（ED0-2）与高等教育（ED5-8）自报工伤比例的配对比较。Each pair shows ED0-2 and ED5-8 self-reported work-related injury percentages for one country, ordered by the absolute difference. Flags b/bu indicate break in time series in 2020.

**Figure 2** 三轮受教育程度梯度的国家配对中位差与2007至2020年跨波变化。Panel a shows median absolute differences with interquartile ranges in 2007, 2013 and 2020. Panel b shows paired changes in the absolute difference between 2007 and 2020 for the 19 paired countries.

**Figure 3** 就业身份、非典型工时与ESAW国家层对照。Panel a compares EU27 aggregate differences with country-paired median differences for SAL vs SELF and USU vs NVR across three waves. Panel b shows the country-level relation between LFS self-reported total percentages and ESAW non-fatal incidence rates in 2013 and 2020.
"""
    (OUT / "figure_captions.md").write_text(caps, encoding="utf-8")

    from PIL import Image
    checks = []
    meta = {"generated_from": str(RES), "results_sha256": sha256(RES),
            "figures": {}}
    for stem, csv_path in (("Figure1", r1[2]), ("Figure2", r2[2]), ("Figure3", r3[2])):
        png = OUT / (stem + ".png")
        tif = OUT / (stem + ".tif")
        assert png.exists() and tif.exists() and csv_path.exists()
        im_png = Image.open(png)
        im_tif = Image.open(tif)
        dpi_tif = im_tif.info.get("dpi")
        dpi_png = im_png.info.get("dpi")
        dpi_tif_f = [float(x) for x in dpi_tif] if dpi_tif else None
        dpi_png_f = [float(x) for x in dpi_png] if dpi_png else None
        checks.append({"file": png.name, "size": list(im_png.size), "dpi": dpi_png_f})
        checks.append({"file": tif.name, "size": list(im_tif.size), "dpi": dpi_tif_f,
                       "compression": im_tif.info.get("compression")})
        if dpi_tif_f:
            assert abs(dpi_tif_f[0] - 600) < 1 and abs(dpi_tif_f[1] - 600) < 1, (stem, dpi_tif_f)
        meta["figures"][stem] = {
            "png": {"name": png.name, "bytes": png.stat().st_size, "sha256": sha256(png),
                    "size_px": list(im_png.size), "dpi": dpi_png_f},
            "tif": {"name": tif.name, "bytes": tif.stat().st_size, "sha256": sha256(tif),
                    "size_px": list(im_tif.size), "dpi": dpi_tif_f,
                    "compression": im_tif.info.get("compression")},
            "source_csv": {"name": csv_path.name, "bytes": csv_path.stat().st_size,
                           "sha256": sha256(csv_path)},
        }

    meta["key_values"] = {
        "education": {
            y: {k: R["education"][y][k] for k in
                ("n_paired", "median_ED0_2", "median_ED5_8", "median_diff_pp",
                 "q1_diff_pp", "q3_diff_pp", "boot95_median_diff_pp", "median_ratio")}
            for y in ("2007", "2013", "2020")},
        "cross_wave_2007_2020": {k: cw_long[k] for k in
                                 ("n_paired", "median_change_pp", "q1_change_pp", "q3_change_pp",
                                  "n_narrowed", "n_widened", "n_tied",
                                  "sign_test_two_sided_p", "boot95_median_change_pp")},
        "employment_status_paired_median_diff_pp": {y: p_sal[y]["median_diff_pp"] for y in WAVES},
        "atypical_time_paired_median_diff_pp": {y: p_usu[y]["median_diff_pp"] for y in WAVES},
        "employment_status_eu27_diff_pp": sal_self_eu,
        "atypical_time_eu27_diff_pp": usu_nvr_eu,
        "esaw": {y: {k: esaw[y][k] for k in
                     ("n_with_lfs_total", "median_lfs_total_pct", "median_esaw_nonfatal_per100k",
                      "median_ratio_lfs_to_esaw", "spearman_lfs_vs_esaw_nonfatal")}
                 for y in ("2013", "2020")},
    }
    (OUT / "figure_sources.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    verify = {"checks": checks, "n_figures": 3, "assertions_passed": True}
    (OUT / "verify_figures.json").write_text(json.dumps(verify, ensure_ascii=False, indent=2), encoding="utf-8")
    print("OK: figures written to", OUT)
    for c in checks:
        print(c)
