#!/usr/bin/env python3
"""Generate every figure for the 10 assignment documents.

Two rules, both non-negotiable:
  1. Terminal images are rendered from logs written by the live container,
     so every character is real captured output.
  2. Charts are built from numbers that appear in those same logs. The
     source value is printed on the figure so it can be checked.
"""
from __future__ import annotations

import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from PIL import ImageFont

import shot

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
SHOTS.mkdir(exist_ok=True)
LOGS = ROOT / "logs"

# ---------- house style -------------------------------------------------
INK = "#1b2330"
MUTED = "#66748a"
ACCENT = "#1f5e9b"
WARM = "#c8792a"
MINT = "#2f8f62"
RED = "#b8453f"
GRID = "#dfe4ea"

plt.rcParams.update({
    "font.family": "Helvetica Neue",
    "font.size": 11,
    "axes.edgecolor": GRID,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def log(name):
    p = LOGS / f"{name}.log"
    return p.read_text(errors="replace").splitlines() if p.exists() else []


def between(lines, start, end=None, limit=None):
    s = next((i for i, l in enumerate(lines) if start in l), 0)
    e = len(lines) if end is None else next(
        (i for i, l in enumerate(lines) if i > s and end in l), len(lines))
    out = lines[s:e]
    return out[:limit] if limit else out


def clean(lines, keep_warn=False):
    out = []
    for l in lines:
        if "NativeCodeLoader" in l and not keep_warn:
            continue
        if l.startswith("Name: Praveen Kumar | Roll:"):
            continue
        if re.match(r"^[A-Z][a-z]{2} [A-Z][a-z]{2} +\d+ \d\d:\d\d:\d\d \w+ \d{4}$", l.strip()):
            continue
        out.append(l)
    return out


def term(name, lines, **kw):
    return shot.render(name, clean(lines), **kw)


def caption(fig, text):
    fig.text(0.012, 0.015, text, fontsize=8.6, color=MUTED, ha="left", va="bottom")


def save(fig, name, source=None):
    if source:
        fig.text(0.988, 0.015, source, fontsize=7.6, color="#9aa5b4",
                 ha="right", va="bottom", style="italic")
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    fig.savefig(SHOTS / name, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return name


# ======================================================================
# A1  Linux command-line toolkit
# ======================================================================
def a1():
    L = log("a1")
    term("a1_f1_system.png", between(L, "=== STEP 1", "=== STEP 2", 22))
    term("a1_f2_inspect.png", between(L, "=== STEP 3", "=== STEP 4", 24))
    term("a1_f3_pipelines.png", between(L, "=== STEP 6a", "=== STEP 7", 30))
    term("a1_f4_perms.png", between(L, "=== STEP 5", "=== STEP 6a", 14))

    # Real number: the awk total over the 1000-row CSV.
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.18), 0.96, 0.64, boxstyle="round,pad=0.02",
                                fc="#f4f7fb", ec=GRID, lw=1.2))
    ax.text(0.5, 0.66, "2,355,425", fontsize=40, color=ACCENT,
            ha="center", va="center", fontweight="bold")
    ax.text(0.5, 0.36, "total of the amount column across 1,000 rows",
            fontsize=12, color=INK, ha="center")
    ax.text(0.5, 0.10, "awk -F, 'NR>1{s+=$4} END{print s}' sales.csv",
            fontsize=9.5, color=MUTED, ha="center", family="monospace")
    return save(fig, "a1_f5_total.png", "value read from logs/a1.log")


# ======================================================================
# A2  Install and configure Hadoop
# ======================================================================
def a2():
    L = log("a2")
    term("a2_f1_env.png", between(L, "=== STEP 1", "=== STEP 2", 16))
    term("a2_f2_configs.png", between(L, "--- core-site.xml", "=== STEP 5", 40))
    term("a2_f3_daemons.png", between(L, "=== STEP 6", "=== STEP 8", 10))

    daemons = [
        ("NameNode", "namespace + block map", ACCENT),
        ("DataNode", "stores the blocks", MINT),
        ("SecondaryNameNode", "checkpoints fsimage", WARM),
        ("ResourceManager", "schedules jobs", ACCENT),
        ("NodeManager", "runs containers", MINT),
        ("JobHistoryServer", "serves finished jobs", WARM),
    ]
    fig, ax = plt.subplots(figsize=(7.0, 2.9))
    ax.axis("off")
    ax.text(0.0, 0.95, "Six Java processes during `jps`", fontsize=13,
            fontweight="bold", color=INK, va="top")
    for i, (n, role, col) in enumerate(daemons):
        x = 0.02 + (i % 3) * 0.33
        y = 0.56 - (i // 3) * 0.42
        ax.add_patch(FancyBboxPatch((x, y), 0.30, 0.30, boxstyle="round,pad=0.012",
                                    fc="#f4f7fb", ec=col, lw=1.8))
        ax.text(x + 0.15, y + 0.20, n, fontsize=9.4, ha="center",
                fontweight="bold", color=col)
        ax.text(x + 0.15, y + 0.09, role, fontsize=8.2, ha="center", color=MUTED)
    ax.text(0.0, 0.02, "One machine does both storage and compute, which is what "
            "pseudo-distributed means.", fontsize=9, color=MUTED, style="italic")
    return save(fig, "a2_f4_daemons_diagram.png", "names from logs/a2.log")


# ======================================================================
# A3  Data characteristics
# ======================================================================
def a3():
    L = log("a3")
    term("a3_f1_generate.png", between(L, "=== STEP 1", "=== STEP 3", 16))
    term("a3_f2_metadata.png", between(L, "=== STEP 3", "=== STEP 4", 26))
    term("a3_f3_stream.png", between(L, "=== STEP 5", "=== STEP 6", 20))
    term("a3_f4_veracity.png", between(L, "=== STEP 7", None, 14))

    # Real numbers from step 4
    fig, ax = plt.subplots(figsize=(6.6, 3.0))
    names = ["sales.csv\nstructured", "events.json\nsemi-structured", "GPL-2\nunstructured"]
    vals = [22557, 33292, 18092]
    cols = [ACCENT, WARM, MINT]
    bars = ax.bar(names, vals, color=cols, width=0.55)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 700, f"{v:,} B",
                ha="center", fontsize=10, color=INK, fontweight="bold")
    ax.set_ylabel("size in bytes")
    ax.set_ylim(0, 38000)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title("Volume of the three data types", fontsize=12.5, color=INK,
                 fontweight="bold", loc="left", pad=12)
    return save(fig, "a3_f5_volume_chart.png", "sizes from du -b in logs/a3.log")


# ======================================================================
# A4  HDFS shell commands
# ======================================================================
def a4():
    L = log("a4")
    term("a4_f1_tree.png", between(L, "=== STEP 1", "=== STEP 2", 18))
    term("a4_f2_read.png", between(L, "=== STEP 3", "=== STEP 4", 14))
    term("a4_f3_meta.png", between(L, "=== STEP 8", "=== STEP 9", 14))
    term("a4_f4_verify.png", log("a4_verify"), width=1000)

    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    ax.axis("off")
    rows = [("local file", "/root/bda/a1/sales.csv", "1001 lines"),
            ("uploaded copy", "/user/25122016/a4/input/sales.csv", "1004 lines after append"),
            ("downloaded copy", "~/bda/a4/download/roundtrip.csv", "identical to source")]
    for i, (a, b, c) in enumerate(rows):
        y = 0.80 - i * 0.30
        ax.add_patch(FancyBboxPatch((0.01, y - 0.11), 0.235, 0.23,
                                    boxstyle="round,pad=0.01", fc="#eef3fa", ec=ACCENT, lw=1.4))
        ax.text(0.128, y, a, ha="center", va="center", fontsize=9.5, fontweight="bold", color=ACCENT)
        ax.text(0.27, y, b, va="center", fontsize=9, family="monospace", color=INK)
        ax.text(0.78, y, c, va="center", fontsize=9, color=MUTED)
        if i < 2:
            ax.annotate("", xy=(0.128, y - 0.16), xytext=(0.128, y - 0.245),
                        arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4))
    ax.text(0.01, 0.94, "The same file, local and in HDFS", fontsize=12.5,
            fontweight="bold", color=INK, va="top")
    return save(fig, "a4_f5_roundtrip.png", "line counts from logs/a4.log and a4_verify.log")


# ======================================================================
# A5  Blocks and replication
# ======================================================================
def a5():
    L = log("a5")
    term("a5_f1_settings.png", between(L, "=== STEP 1", "=== STEP 3", 16))
    term("a5_f2_fsck.png", between(L, "=== STEP 3", "=== STEP 4", 14))
    term("a5_f3_replication.png", between(L, "=== STEP 5", "=== STEP 6", 12))
    term("a5_f4_disk.png", between(L, "=== STEP 7", "=== STEP 8", 14))

    # Real block arithmetic: 300 MB = 314,572,800 bytes
    total = 314572800
    fig, ax = plt.subplots(figsize=(7.2, 2.7))
    for row, (label, bs, colour) in enumerate([
            ("128 MB blocks", 134217728, ACCENT),
            ("64 MB blocks", 67108864, WARM)]):
        n = total // bs
        rem = total - n * bs
        y = 0.58 - row * 0.42
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        ax.text(0.0, y + 0.20, label, fontsize=11, fontweight="bold", color=INK)
        ax.text(0.30, y + 0.20, f"{n + (1 if rem else 0)} blocks", fontsize=10, color=colour)
        x = 0.0
        for i in range(n):
            ax.add_patch(Rectangle((x, y), 0.29, 0.14, fc=colour, alpha=0.85, ec="white", lw=2))
            x += 0.30
        if rem:
            ax.add_patch(Rectangle((x, y), 0.29 * rem / bs, 0.14,
                                   fc=colour, alpha=0.42, ec="white", lw=2))
            ax.text(x + 0.005, y + 0.175, f"{rem / 1024 / 1024:.0f} MB", fontsize=8, color=MUTED)
    ax.text(0.0, 0.03, "300 MB = 314,572,800 bytes. The remainder is the last, partly filled block.",
            fontsize=9, color=MUTED, style="italic")
    return save(fig, "a5_f5_block_math.png", "block counts from hdfs fsck in logs/a5.log")


# ======================================================================
# A6  Moving files in and out
# ======================================================================
def a6():
    L = log("a6")
    term("a6_f1_md5.png", between(L, "=== STEP 1", "=== STEP 2", 12))
    term("a6_f2_verify.png", between(L, "=== STEP 5", "=== STEP 6", 12))
    term("a6_f3_quota.png", between(L, "=== STEP 8", None, 16))
    term("a6_f4_move.png", log("a6_movedemo"), width=880)

    fig, ax = plt.subplots(figsize=(6.8, 2.5))
    ax.axis("off")
    ax.text(0.0, 0.93, "The 500 MB space quota, measured", fontsize=12.5,
            fontweight="bold", color=INK, va="top")
    limit, used = 524288000, 536938583
    y0, hbar = 0.52, 0.24
    ax.add_patch(Rectangle((0, y0), 1.0, hbar, fc="#e7ecf3", ec=GRID, lw=1.1))
    ax.add_patch(Rectangle((0, y0), used / limit, hbar, fc=RED, ec="none", alpha=0.88))
    ax.plot([1.0, 1.0], [y0 - 0.06, y0 + hbar + 0.06], color=INK, lw=1.8, ls="--")
    ax.text(1.0, y0 + hbar + 0.11, "limit 500 MB", fontsize=9.5, color=INK,
            ha="center", va="bottom", fontweight="bold")
    ax.text(used / limit / 2, y0 + hbar / 2, "512.06 MB written",
            fontsize=9.5, color="white", ha="center", va="center", fontweight="bold")
    ax.text(0.0, 0.26, "The upload was refused once the folder passed the limit.",
            fontsize=9.5, color=MUTED)
    ax.text(0.0, 0.10, "put: The DiskSpace quota of /user/25122016/a6/quota is exceeded: "
            "quota = 524288000 B = 500 MB but diskspace consumed = 536938583 B = 512.06 MB",
            fontsize=8.4, color=RED, family="monospace")
    ax.set_xlim(-0.02, 1.10)
    ax.set_ylim(0, 1)
    return save(fig, "a6_f5_quota_chart.png", "figures quoted from the put error in logs/a6.log")


# ======================================================================
# A7  Streams and file types
# ======================================================================
def a7():
    L = log("a7")
    term("a7_f1_stdin.png", between(L, "=== STEP 1", "=== STEP 3", 16))
    term("a7_f2_stream.png", between(L, "=== STEP 4", "=== STEP 6", 14))
    term("a7_f3_compress.png", between(L, "=== STEP 7", "=== STEP 9", 20))
    term("a7_f4_yarn.png", between(L, "=== STEP 10", None, 12))

    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    names = ["plain\nnumbers.txt", "gzip\nnumbers.gz", "bzip2\nnumbers.bz2"]
    vals = [588895, 215157, 124009]
    cols = [MUTED, ACCENT, MINT]
    bars = ax.barh(names[::-1], vals[::-1], color=cols[::-1], height=0.5)
    for b, v in zip(bars, vals[::-1]):
        ax.text(v + 9000, b.get_y() + b.get_height() / 2, f"{v:,} B  ({v / 588895:.0%} of plain)",
                va="center", fontsize=9.2, color=INK)
    ax.set_xlim(0, 760000)
    ax.set_xlabel("size on disk in HDFS")
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title("Compression pays for repetitive text", fontsize=12.5,
                 fontweight="bold", color=INK, loc="left", pad=10)
    return save(fig, "a7_f5_compression.png", "sizes from hdfs dfs -du -h in logs/a7.log")


# ======================================================================
# A8  WordCount
# ======================================================================
def a8():
    L = log("a8")
    term("a8_f1_input.png", between(L, "=== STEP 1", "=== STEP 2", 16))
    term("a8_f2_results.png", between(L, "=== STEP 4", "=== STEP 5", 14))
    term("a8_f3_java.png", between(L, "=== STEP 8", "=== STEP 9", 14))
    term("a8_f4_2red.png", log("a8_2red"), width=900)

    # Real counter values: map output 7020, reduce output 68
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    cats = ["Map output\nrecords", "Reduce output\nrecords", "Distinct words\nin the answer"]
    vals = [7020, 68, 68]
    bars = ax.bar(cats, vals, color=[ACCENT, MINT, MINT], width=0.5)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 130, f"{v:,}",
                ha="center", fontsize=11, fontweight="bold", color=INK)
    ax.set_ylim(0, 8000)
    ax.set_ylabel("records")
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title("Why the two counters differ", fontsize=12.5, fontweight="bold",
                 color=INK, loc="left", pad=10)
    return save(fig, "a8_f5_counters.png", "counters from the wordcount run in logs/a8.log")


# ======================================================================
# A9  Streaming
# ======================================================================
def a9():
    L = log("a9")
    term("a9_f1_local.png", between(L, "=== STEP 2", "=== STEP 3", 20))
    term("a9_f2_maponly.png", between(L, "=== STEP 5", "=== STEP 7", 14))
    term("a9_f3_fail.png", log("a9_fail")[-18:], width=980)
    term("a9_f4_counter.png", log("a9_counter"), width=860)
    term("a9_f5_kill.png", between(L, "=== STEP 9", "=== STEP 10", 14))

    fig, ax = plt.subplots(figsize=(6.8, 2.5))
    ax.axis("off")
    steps = [("mapper.py\nout", ACCENT), ("sort by key\nall copies together", WARM),
             ("reducer.py\nsums each group", MINT)]
    for i, (t, c) in enumerate(steps):
        x = 0.02 + i * 0.335
        ax.add_patch(FancyBboxPatch((x, 0.28), 0.28, 0.46, boxstyle="round,pad=0.015",
                                    fc="#f4f7fb", ec=c, lw=1.8))
        ax.text(x + 0.14, 0.51, t, ha="center", va="center", fontsize=9.6,
                fontweight="bold", color=c)
        if i < 2:
            ax.annotate("", xy=(x + 0.325, 0.51), xytext=(x + 0.285, 0.51),
                        arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.6))
    ax.text(0.02, 0.93, "A Unix pipe that behaves like MapReduce", fontsize=12.5,
            fontweight="bold", color=INK, va="top")
    ax.text(0.02, 0.06, "The sort is the shuffle. Without it a reducer cannot finish one word before the next begins.",
            fontsize=9, color=MUTED, style="italic")
    return save(fig, "a9_f6_pipeline.png", "structure of the test in logs/a9.log")


# ======================================================================
# A10  Large dataset: Linux vs Hadoop
# ======================================================================
def a10():
    L = log("a10")
    term("a10_f1_dataset.png", between(L, "=== STEP 1", "=== STEP 2", 10))
    term("a10_f2_fsck.png", between(L, "=== STEP 2", "=== STEP 3", 14))
    term("a10_f3_revenue.png", between(L, "=== STEP 4", "=== STEP 5", 30))
    term("a10_f4_timing.png", between(L, "=== STEP 7", "=== STEP 8", 16))

    # Real timings: awk 0.110 s, Hadoop 15.757 s
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    names = ["awk\none machine", "Hadoop Streaming\npseudo-distributed"]
    vals = [0.110, 15.757]
    bars = ax.bar(names, vals, color=[MINT, ACCENT], width=0.45)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.35, f"{v:.3f} s",
                ha="center", fontsize=11, fontweight="bold", color=INK)
    ax.set_ylabel("wall clock seconds")
    ax.set_ylim(0, 18.5)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title("21 MB, one block: awk wins by 143x", fontsize=12.5,
                 fontweight="bold", color=INK, loc="left", pad=10)
    ax.text(0.5, 0.62, "startup + shuffle cost more than the scan",
            transform=ax.transAxes, fontsize=9, color=MUTED, ha="center", style="italic")
    return save(fig, "a10_f5_timing.png", "timings from the time command in logs/a10.log")


BUILDERS = {"a1": a1, "a2": a2, "a3": a3, "a4": a4, "a5": a5,
            "a6": a6, "a7": a7, "a8": a8, "a9": a9, "a10": a10}

if __name__ == "__main__":
    import sys
    want = sys.argv[1:] or list(BUILDERS)
    made = []
    for k in want:
        made.append(BUILDERS[k]())
    print("\n".join(str(m) for m in made))
    print(f"{len(made)} figures")
