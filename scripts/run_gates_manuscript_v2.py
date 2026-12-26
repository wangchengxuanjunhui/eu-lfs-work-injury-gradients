# -*- coding: utf-8 -*-
import subprocess, sys, hashlib, re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
D3 = BASE / "论文流水线" / "阶段3-LFS教育梯度"
SRC = BASE / "论文流水线" / "_src" / "round015_lfs"
PY = sys.executable
F = D3 / "Manuscript_zh_v2_中国安全科学学报.md"
WC = str(BASE / "_ops" / "scripts" / "writing_check.py")
GT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WG = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"


def run(cmd):
    p = subprocess.run(cmd, capture_output=True)
    out = (p.stdout or b"") + (p.stderr or b"")
    try:
        return p.returncode, out.decode("utf-8")
    except UnicodeDecodeError:
        return p.returncode, out.decode("gbk", errors="replace")


rc, txt = run([PY, WC, str(F)])
(SRC / "writing_check_manuscript_v2.txt").write_text(txt, encoding="utf-8", newline="\n")
print("writing_check exit", rc, "|", txt.strip().replace("\n", " | "))
rc, txt = run([PY, GT, str(F)])
(SRC / "gate_text_manuscript_v2.txt").write_text(txt, encoding="utf-8", newline="\n")
print("gate_text exit", rc, "|", txt.strip().splitlines()[-1] if txt.strip() else "")
rc, txt = run([PY, WG, str(F)])
(SRC / "_writing_gate_manuscript_v2.txt").write_text(txt, encoding="utf-8", newline="\n")
lines = [ln for ln in txt.splitlines() if any(k in ln for k in ["字数", "AI 率", "防御性", "判定", "PASS", "FAIL"])]
print("writing-gate exit", rc, "|", " || ".join(lines[:8]))
raw = F.read_bytes()
t = raw.decode("utf-8")
print("bytes", len(raw), "lines", len(t.splitlines()), "chars", len(t), "nonws", len(re.sub(r"\s", "", t)))
print("sha256", hashlib.sha256(raw).hexdigest())
m = re.search(r"## 摘要\s*\n(.*?)\n\*\*关键词", t, re.S)
ab = m.group(1).strip()
print("abstract total", len(ab), "zh", len(re.findall(r"[\u4e00-\u9fff]", ab)))
me = re.search(r"## Abstract\s*\n(.*?)\n\*\*Keywords", t, re.S)
en = me.group(1).strip()
print("en words", len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-\.]*", en)))
