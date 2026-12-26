# -*- coding: utf-8 -*-
"""把 round-015 候选 2（EU-LFS 自报工伤受教育程度、就业身份与非典型工时梯度）v2 全套素材
同步到公开仓库 https://github.com/wangchengxuanjunhui/eu-lfs-work-injury-gradients 并回读验证。
"""
import base64
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
PIPE = BASE / "论文流水线"
S1 = PIPE / "阶段1-LFS教育梯度"
S2 = PIPE / "阶段2-LFS教育梯度"
S3 = PIPE / "阶段3-LFS教育梯度"
FIG = S3 / "figures"
SRC = PIPE / "_src" / "round015_lfs"
LOCAL = SRC / "public_repo_lfs"

REPO_OWNER = "wangchengxuanjunhui"
REPO_NAME = "eu-lfs-work-injury-gradients"
REPO_URL = f"https://github.com/{REPO_OWNER}/{REPO_NAME}.git"
API = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}"

TOKEN = json.loads(Path(r"C:\Users\ThinkBook\.dsh\secrets\github.json").read_text(encoding="utf-8"))["token"]

COPY = []


def add(src: Path, rel: str):
    COPY.append((src, rel))


# ---- manuscript ----
for name in [
    "Manuscript_zh_v2_中国安全科学学报.md",
    "STROBE清单_中文核对版.md",
    "Numbers_traceability.md",
]:
    add(S3 / name, "manuscript/" + name)

# ---- figures ----
for name in [
    "Figure1.png",
    "Figure1_source.csv",
    "Figure2.png",
    "Figure2_source.csv",
    "Figure3.png",
    "Figure3_source.csv",
    "figure_captions.md",
    "figure_sources.json",
    "verify_figures.json",
]:
    add(FIG / name, "figures/" + name)

# ---- data ----
for name in [
    "lfs_ac1_edu_panel.csv",
    "lfs_ac8_wstatus_panel.csv",
    "lfs_ac11_frequency_panel.csv",
    "esaw_n2_country_rates_2008_2024.csv",
    "results_stage2.json",
    "build_meta.json",
    "分析计划.md",
    "数据字典.md",
    "结果.md",
    "verify_stage2_result.json",
]:
    add(S2 / name, "data/" + name)
add(S1 / "stage1_lfs_check.json", "data/stage1_lfs_check.json")

# ---- docs ----
add(S1 / "2026-12-26-LFS教育梯度-可行性与查新简报.md", "docs/2026-12-26-LFS教育梯度-可行性与查新简报.md")
for name in [
    "创新性评估.md",
    "目标刊推荐.md",
    "本刊自引检索与核验_中国安全科学学报.md",
    "对抗自审_zh_v1.md",
    "中文投稿稿_v2_修订与核验记录.md",
    "Quality_gate_report.md",
]:
    add(S3 / name, "docs/" + name)
add(SRC / "build_manuscript_zh_v2_check.json", "docs/build_manuscript_zh_v2_check.json")
for name in [
    "gateB_zh_v1_deepseek_text.txt",
    "gateB_zh_v1_zhipu_text.txt",
    "gateB_zh_v1_kimi_text.txt",
    "gateB_zh_v1_deepseek_raw.json",
    "gateB_zh_v1_zhipu_raw.json",
    "gateB_zh_v1_kimi_raw.json",
]:
    add(S3 / name, "docs/gateB/" + name)
add(SRC / "check_numbers_v02.json", "docs/check_numbers_v02.json")

# ---- scripts ----
for name in [
    "stage1_lfs_check.py",
    "build_stage2_panel.py",
    "analysis_stage2.py",
    "verify_stage2.py",
    "make_figures_v1.py",
    "check_numbers_v02.py",
    "build_manuscript_zh_v2.py",
    "run_gates_manuscript_v2.py",
    "build_gateB_zh_v1_prompt.py",
    "run_gateB_zh_v1_vendor.py",
    "create_public_repo_lfs.py",
    "sync_public_repo_lfs_v2.py",
]:
    add(SRC / name, "scripts/" + name)

missing = [str(s) for s, _ in COPY if not s.exists()]
assert not missing, f"missing source files: {missing}"
rels = [rel for _, rel in COPY]
dups = [r for r in rels if rels.count(r) > 1]
assert not dups, f"duplicate dest: {set(dups)}"

README = """# eu-lfs-work-injury-gradients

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
- Flags: b break in time series, d definition differs, u low reliability, with bu or du for combined flags. All 2021 education cells in the 2020 paired countries carry b or bu flags, so cross-wave changes are exploratory.
- LFS self-reported percentages are compared with ESAW non-fatal incidence converted to percent (rate divided by 1,000) as a magnitude and ranking reference only, not as an equivalence test.

## Reproducibility note

The scripts were run in the author's local pipeline. They use absolute paths rooted at the local project directory and read inputs from the Stage 1 and Stage 2 directories; corresponding files are collected here under `data/`, `figures/` and `manuscript/`. Reported tables, figures and numbers match `data/results_stage2.json` and the derived panels, as documented in `manuscript/Numbers_traceability.md` and `docs/check_numbers_v02.json`.
"""
README = README.replace("All 2021 education cells", "All 2020 education cells")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, cwd=None, env=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, env=env)
    out = (p.stdout or b"") + (p.stderr or b"")
    try:
        txt = out.decode("utf-8")
    except UnicodeDecodeError:
        txt = out.decode("gbk", errors="replace")
    return p.returncode, txt


def _onexc(func, path, exc):
    os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
    func(path)


env_git = dict(os.environ)
env_git["GIT_TERMINAL_PROMPT"] = "0"
auth = base64.b64encode(("x-access-token:" + TOKEN).encode()).decode()
git_auth = ["-c", "credential.helper=", "-c", f"http.extraheader=Authorization: basic {auth}"]

if not (LOCAL / ".git").exists():
    if LOCAL.exists():
        shutil.rmtree(LOCAL, onexc=_onexc)
    rc, txt = run(["git"] + git_auth + ["clone", REPO_URL, str(LOCAL)], env=env_git)
    assert rc == 0, f"clone failed: {txt}"
rc, txt = run(["git", "fetch", "origin"], cwd=str(LOCAL), env=env_git)
assert rc == 0, f"fetch failed: {txt}"
rc, txt = run(["git", "reset", "--hard", "origin/main"], cwd=str(LOCAL), env=env_git)
assert rc == 0, f"reset failed: {txt}"
rc, txt = run(["git", "clean", "-fd"], cwd=str(LOCAL), env=env_git)
assert rc == 0, f"clean failed: {txt}"
for child in list(LOCAL.iterdir()):
    if child.name == ".git":
        continue
    if child.is_dir():
        shutil.rmtree(child, onexc=_onexc)
    else:
        os.chmod(child, stat.S_IWRITE | stat.S_IREAD)
        child.unlink()
rc, txt = run(["git", "config", "user.name", REPO_OWNER], cwd=str(LOCAL))
rc, txt = run(["git", "config", "user.email", "wcx15905213607@qq.com"], cwd=str(LOCAL))
rc, txt = run(["git", "config", "core.autocrlf", "false"], cwd=str(LOCAL))
assert rc == 0, txt

records = []
for src, rel in COPY:
    dst = LOCAL / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    h_src, h_dst = sha256(src), sha256(dst)
    assert h_src == h_dst, f"hash mismatch {rel}"
    records.append({"path": rel, "bytes": dst.stat().st_size, "sha256": h_dst})

(LOCAL / "README.md").write_text(README, encoding="utf-8", newline="\n")
records.append({"path": "README.md", "bytes": (LOCAL / "README.md").stat().st_size,
                "sha256": sha256(LOCAL / "README.md")})
records = sorted(records, key=lambda r: r["path"])

rc, txt = run(["git", "add", "-A"], cwd=str(LOCAL))
assert rc == 0, txt
msg = ("Sync v2 reproducibility package: manuscript v2, figures with sources, derived data, "
       "scripts, Gate B v1 review record and gate results")
rc, diff = run(["git", "diff", "--cached", "--quiet"], cwd=str(LOCAL))
if rc == 0:
    p = subprocess.run(["git", "log", "-1", "--pretty=%s"], cwd=str(LOCAL), capture_output=True)
    msg = p.stdout.decode("utf-8", "replace").strip()
else:
    rc, txt = run(["git", "commit", "-m", msg], cwd=str(LOCAL))
    assert rc == 0, f"commit failed: {txt}"
rc, head = run(["git", "rev-parse", "HEAD"], cwd=str(LOCAL))
HEAD_SHA = head.strip().splitlines()[-1].strip()
rc, txt = run(["git"] + git_auth + ["push", "origin", "main"], cwd=str(LOCAL), env=env_git)
assert rc == 0, f"push failed: {txt}"


def api_get(url, tries=4):
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url)
            req.add_header("User-Agent", "dsh-agent")
            req.add_header("Accept", "application/vnd.github.raw")
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 + attempt * 2)
    raise last


def gh_json(url):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "dsh-agent")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


time.sleep(3)
info = gh_json(API)
branch_info = gh_json(API + f"/branches/{info['default_branch']}")
remote_head = branch_info["commit"]["sha"]
remote_head_matches = remote_head == HEAD_SHA
tree = gh_json(API + f"/git/trees/{info['default_branch']}?recursive=1")
remote = {it["path"]: it["sha"] for it in tree["tree"] if it["type"] == "blob"}

rc, ltree = run(["git", "ls-tree", "-r", "-z", "HEAD"], cwd=str(LOCAL))
assert rc == 0, ltree
local_tree = {}
for item in ltree.split("\0"):
    if not item.strip():
        continue
    meta, path = item.split("\t", 1)
    blob = meta.split()[2]
    local_tree[path] = blob

tree_match = local_tree == remote
missing_remote = sorted(set(local_tree) - set(remote))
extra_remote = sorted(set(remote) - set(local_tree))
diff_sha = sorted(p for p in local_tree if p in remote and local_tree[p] != remote[p])


def raw_file(rel):
    # 用带 token 的 contents API 回读，避免 raw.githubusercontent.com 偶发连接重置
    c = gh_json(API + f"/contents/{urllib.parse.quote(rel)}?ref={info['default_branch']}")
    return base64.b64decode(c["content"])


readback = {}
for rel in ["README.md",
            "manuscript/Manuscript_zh_v2_中国安全科学学报.md",
            "manuscript/Numbers_traceability.md",
            "manuscript/STROBE清单_中文核对版.md",
            "docs/中文投稿稿_v2_修订与核验记录.md",
            "docs/对抗自审_zh_v1.md",
            "figures/figure_captions.md"]:
    raw = raw_file(rel)
    h_raw = hashlib.sha256(raw).hexdigest()
    h_loc = sha256(LOCAL / rel)
    readback[rel] = {"remote_sha256": h_raw, "local_sha256": h_loc, "match": h_raw == h_loc,
                     "remote_bytes": len(raw)}

blob_checks = {}
for rel in ["data/results_stage2.json",
            "figures/Figure1.png",
            "figures/Figure2.png",
            "figures/Figure3.png",
            "docs/check_numbers_v02.json"]:
    blob_sha = remote.get(rel)
    assert blob_sha, f"not in remote tree: {rel}"
    bl = gh_json(API + f"/git/blobs/{blob_sha}")
    b = base64.b64decode(bl["content"])
    blob_checks[rel] = {"remote_bytes": len(b), "local_bytes": (LOCAL / rel).stat().st_size,
                        "match": len(b) == (LOCAL / rel).stat().st_size,
                        "sha256_match": hashlib.sha256(b).hexdigest() == sha256(LOCAL / rel)}

readme_text = raw_file("README.md").decode("utf-8")
readme_checks = {
    "mentions_v2": "Manuscript v2" in readme_text,
    "mentions_sources": all(s in readme_text for s in ["HSW_AC1", "HSW_AC8", "HSW_AC11", "HSW_N2_01"]),
    "lists_manuscript_dir": "`manuscript/`" in readme_text,
    "lists_figures_dir": "`figures/`" in readme_text,
    "lists_data_dir": "`data/`" in readme_text,
    "lists_scripts_dir": "`scripts/`" in readme_text,
    "lists_docs_dir": "`docs/`" in readme_text,
    "mentions_tie_rule": "Tied countries do not enter sign tests" in readme_text,
    "mentions_bootstrap_seed": "seed 20261226" in readme_text,
    "mentions_2020_count": "leaving 21 education-paired countries" in readme_text,
}

result = {
    "ok": bool(remote_head_matches and tree_match and not missing_remote and not extra_remote and not diff_sha
               and all(v["match"] for v in readback.values())
               and all(readme_checks.values())
               and all(v["match"] and v["sha256_match"] for v in blob_checks.values())),
    "repo_url": f"https://github.com/{REPO_OWNER}/{REPO_NAME}",
    "branch": info["default_branch"],
    "pushed_at": info.get("pushed_at"),
    "remote_head": remote_head,
    "remote_head_matches": remote_head_matches,
    "commit_sha": HEAD_SHA,
    "commit_message": msg,
    "pushed_file_count": len(records),
    "total_bytes": sum(r["bytes"] for r in records),
    "files": records,
    "tree_match": tree_match,
    "missing_remote": missing_remote,
    "extra_remote": extra_remote,
    "diff_sha": diff_sha,
    "remote_file_count": len(remote),
    "readback": readback,
    "readme_checks": readme_checks,
    "blob_checks": blob_checks,
}
(SRC / "public_repo_sync_lfs_v2_result.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8"
)
print("OK:", result["ok"])
print("commit:", HEAD_SHA)
print("pushed_at:", result["pushed_at"])
print("files:", result["pushed_file_count"], "bytes:", result["total_bytes"])
print("remote_file_count:", len(remote), "tree_match:", tree_match)
print("diff_sha:", diff_sha, "missing:", missing_remote, "extra:", extra_remote)
print("readback:", {k: v["match"] for k, v in readback.items()})
print("readme_checks:", readme_checks)
print("blob_checks:", {k: (v["match"], v["sha256_match"]) for k, v in blob_checks.items()})
sys.exit(0 if result["ok"] else 1)
