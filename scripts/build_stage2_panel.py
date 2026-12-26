# -*- coding: utf-8 -*-
"""round-015 候选 2 — 欧洲 LFS 自报工伤教育/就业身份/非典型工时梯度
阶段 2 派生数据构建：只读官方 Eurostat 缓存，生成国家-年面板与 ESAW 国家层对照表。
输出到 论文流水线/阶段2-LFS教育梯度/。
"""
import json, hashlib, csv
from pathlib import Path
from datetime import datetime

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
PIPE = ROOT / "论文流水线"
SRC = PIPE / "_src" / "round015_radar" / "_cache_eurostat"
ESAW = PIPE / "阶段1-Eurostat事故趋同" / "_cache"
OUT = PIPE / "阶段2-LFS教育梯度"
YEARS = ["2007", "2013", "2020"]
AGG = {"EU27_2020", "EU28", "EA19", "EU27_2007", "EU15"}


def sha256_of(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Table:
    def __init__(self, path):
        self.path = path
        self.d = json.loads(path.read_text(encoding="utf-8"))
        self.names = list(self.d["dimension"].keys())
        self.cats = {}
        self.labels = {}
        for k in self.names:
            c = self.d["dimension"][k]["category"]
            idx = c.get("index", {})
            self.cats[k] = list(idx.keys())
            self.labels[k] = c.get("label", {})
        sizes = [len(self.cats[k]) for k in self.names]
        self.strides = []
        for i in range(len(sizes)):
            s = 1
            for j in range(i + 1, len(sizes)):
                s *= sizes[j]
            self.strides.append(s)
        self.value = self.d.get("value", {})
        self.status = self.d.get("status", {})

    def flat(self, kw):
        f = 0
        for i, k in enumerate(self.names):
            v = kw[k]
            f += self.cats[k].index(v) * self.strides[i]
        return str(f)

    def get(self, kw):
        f = self.flat(kw)
        return self.value.get(f), self.status.get(f)

    def label(self, dim, code):
        return self.labels[dim].get(code)


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {
        "built": datetime.now().isoformat(timespec="seconds"),
        "source_cache": str(SRC),
        "years": YEARS,
        "aggregates": sorted(AGG),
        "files": {},
    }

    # ---- hsw_ac1 education panel ----
    t1 = Table(SRC / "hsw_ac1.json")
    geos = t1.cats["geo"]
    rows = []
    for y in YEARS:
        for g in geos:
            for sex in ["T", "M", "F"]:
                for age in ["Y15-64", "Y15-34", "Y15-74"]:
                    for ed in ["TOTAL", "ED0-2", "ED3_4", "ED5-8"]:
                        kw = dict(freq="A", sex=sex, age=age, isced11=ed, unit="PC_EMP_PREEMP_M12", geo=g, time=y)
                        v, s = t1.get(kw)
                        if v is not None:
                            rows.append([y, g, t1.label("geo", g), "AGG" if g in AGG else "COUNTRY",
                                         sex, age, ed, v, s or "", t1.label("isced11", ed)])
    p1 = OUT / "lfs_ac1_edu_panel.csv"
    write_csv(p1, ["year", "geo", "geo_label", "geo_type", "sex", "age", "isced11",
                   "value", "flag", "isced11_label"], rows)
    meta["files"]["lfs_ac1_edu_panel.csv"] = {"rows": len(rows), "sha256": sha256_of(p1),
                                              "source": sha256_of(SRC / "hsw_ac1.json")}

    # ---- hsw_ac8 professional status panel ----
    t8 = Table(SRC / "hsw_ac8.json")
    rows8 = []
    for y in YEARS:
        for g in t8.cats["geo"]:
            for sex in ["T", "M", "F"]:
                for age in ["Y15-64", "Y15-34", "Y15-74"]:
                    for ws in ["EMP", "SAL", "SELF", "CFAM"]:
                        kw = dict(freq="A", sex=sex, age=age, wstatus=ws, unit="PC_EMP_PREEMP_M12", geo=g, time=y)
                        v, s = t8.get(kw)
                        if v is not None:
                            rows8.append([y, g, t8.label("geo", g), "AGG" if g in AGG else "COUNTRY",
                                          sex, age, ws, v, s or "", t8.label("wstatus", ws)])
    p8 = OUT / "lfs_ac8_wstatus_panel.csv"
    write_csv(p8, ["year", "geo", "geo_label", "geo_type", "sex", "age", "wstatus",
                   "value", "flag", "wstatus_label"], rows8)
    meta["files"]["lfs_ac8_wstatus_panel.csv"] = {"rows": len(rows8), "sha256": sha256_of(p8),
                                                  "source": sha256_of(SRC / "hsw_ac8.json")}

    # ---- hsw_ac11 atypical working time panel ----
    t11 = Table(SRC / "hsw_ac11.json")
    rows11 = []
    for y in YEARS:
        for g in t11.cats["geo"]:
            for sex in ["T", "M", "F"]:
                for age in ["Y15-64", "Y15-74"]:
                    for fr in ["TOTAL", "USU", "SMT", "NVR"]:
                        kw = dict(freq="A", sex=sex, frequenc=fr, age=age, unit="PC_EMP_PREEMP_M12", geo=g, time=y)
                        v, s = t11.get(kw)
                        if v is not None:
                            rows11.append([y, g, t11.label("geo", g), "AGG" if g in AGG else "COUNTRY",
                                           sex, age, fr, v, s or "", t11.label("frequenc", fr)])
    p11 = OUT / "lfs_ac11_frequency_panel.csv"
    write_csv(p11, ["year", "geo", "geo_label", "geo_type", "sex", "age", "frequenc",
                    "value", "flag", "frequenc_label"], rows11)
    meta["files"]["lfs_ac11_frequency_panel.csv"] = {"rows": len(rows11), "sha256": sha256_of(p11),
                                                     "source": sha256_of(SRC / "hsw_ac11.json")}

    # ---- ESAW hsw_n2 country rates 2008-2024 ----
    e1 = Table(ESAW / "hsw_n2_01_RT_INC_TOTAL_T.json")
    e2 = Table(ESAW / "hsw_n2_02_RT_INC_TOTAL.json")
    esaw_rows = []
    esaw_geos = sorted(set(e1.cats["geo"]) & set(e2.cats["geo"]), key=lambda g: (g in AGG, g))
    for y in e1.cats["time"]:
        for g in esaw_geos:
            v1, s1 = e1.get(dict(freq="A", unit="RT_INC", nace_r2="TOTAL", sex="T", geo=g, time=y))
            v2, s2 = e2.get(dict(freq="A", unit="RT_INC", nace_r2="TOTAL", geo=g, time=y))
            if v1 is not None or v2 is not None:
                esaw_rows.append([y, g, e1.label("geo", g), "AGG" if g in AGG else "COUNTRY",
                                  v1 if v1 is not None else "", s1 or "",
                                  v2 if v2 is not None else "", s2 or ""])
    pe = OUT / "esaw_n2_country_rates_2008_2024.csv"
    write_csv(pe, ["year", "geo", "geo_label", "geo_type", "nonfatal_rate_per100k", "flag_nonfatal",
                   "fatal_rate_per100k", "flag_fatal"], esaw_rows)
    meta["files"]["esaw_n2_country_rates_2008_2024.csv"] = {
        "rows": len(esaw_rows), "sha256": sha256_of(pe),
        "source_nonfatal": sha256_of(ESAW / "hsw_n2_01_RT_INC_TOTAL_T.json"),
        "source_fatal": sha256_of(ESAW / "hsw_n2_02_RT_INC_TOTAL.json"),
    }

    (OUT / "build_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
