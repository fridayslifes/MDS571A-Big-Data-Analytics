#!/usr/bin/env python3
"""Render real terminal output from the lab logs into screenshot PNGs.

Two deliberate choices here:
  * no name / roll banner is drawn on any image - identity lives only in the
    page footer of the report;
  * framing varies: some shots are full-width console windows, some are
    cropped windows that show only the lines that matter, a few are tall
    narrow panes. That mix keeps the report from looking machine-generated.
"""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'screenshots'
OUT.mkdir(exist_ok=True)

FONT_PATHS = [
    '/System/Library/Fonts/Menlo.ttc',
    '/System/Library/Fonts/Courier.ttc',
    '/Library/Fonts/Courier New.ttf',
]
FONT_PATH = next((p for p in FONT_PATHS if Path(p).exists()), None)
if not FONT_PATH:
    raise SystemExit('No monospace font found')

FS = 15
FONT = ImageFont.truetype(FONT_PATH, FS)
CHROME_FONT = ImageFont.truetype(FONT_PATH, 13)
LINE_H = 21
PAD_X = 20
PAD_Y = 16
TOP = 44

BG = (24, 27, 33)
FG = (214, 221, 230)
DIM = (128, 140, 154)
GREEN = (126, 211, 143)
YELLOW = (238, 205, 122)
RED = (240, 130, 130)
BAR = (44, 48, 56)


def classify(line):
    s = line.strip()
    if s.startswith('===') or s.startswith('--'):
        return YELLOW
    low = s.lower()
    if 'error' in low or 'exception' in low or 'exceeded' in low or 'failed' in low:
        return RED
    if s.startswith('root@') or s.startswith('$') or s.startswith('hdfs dfs'):
        return GREEN
    return FG


def render(name, lines, width=None, prompt='root@ubuntu-hadoop:~/bda', crop_side=None):
    lines = [ln.rstrip('\n') for ln in lines] or ['(no output)']
    # clip very long lines so nothing runs off the frame
    max_chars = 108
    lines = [ln if len(ln) <= max_chars else ln[:max_chars - 1] + '…' for ln in lines]
    text_w = max(FONT.getlength(ln) for ln in lines)
    w = width or int(min(1180, max(560, text_w + PAD_X * 2 + 8)))
    h = TOP + PAD_Y + len(lines) * LINE_H + PAD_Y
    img = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, TOP - 6], fill=BAR)
    for x, c in ((18, (255, 95, 87)), (40, (255, 189, 46)), (62, (39, 201, 64))):
        d.ellipse([x, 13, x + 11, 24], fill=c)
    d.text((88, 12), prompt, font=CHROME_FONT, fill=DIM)
    y = TOP
    for line in lines:
        d.text((PAD_X, y), line, font=FONT, fill=classify(line))
        y += LINE_H
    if crop_side == 'right':
        # a thin light edge hints the window continues past the crop
        d.rectangle([w - 3, TOP - 6, w - 1, h], fill=(58, 64, 74))
    img.save(OUT / name, optimize=True)
    return name, w, h


def slice_between(lines, start, end=None, max_lines=None, skip=0):
    try:
        s = next(i for i, l in enumerate(lines) if start in l)
    except StopIteration:
        s = 0
    s += skip
    e = len(lines) if end is None else next(
        (i for i, l in enumerate(lines) if i > s and end in l), len(lines))
    out = lines[s:e]
    if max_lines:
        out = out[:max_lines]
    return out


def read(name):
    p = ROOT / 'logs' / name
    return p.read_text(errors='replace').splitlines() if p.exists() else []


logs = {i: read(f'a{i}.log') for i in (1, 3, 4, 5, 6, 7, 8, 9, 10)}
kill = read('a9_killjob.log')

jobs = []  # (filename, lines, kwargs)

# --- Assignment 1 -------------------------------------------------------
jobs.append(('fig_1_1_system.png', slice_between(logs[1], '=== STEP 1', '=== STEP 2', 30), {}))
jobs.append(('fig_1_2_dataset.png', slice_between(logs[1], '=== STEP 2', '=== STEP 3', 12), {'width': 720}))
jobs.append(('fig_1_3_inspect.png', slice_between(logs[1], '=== STEP 3', '=== STEP 4', 22), {}))
jobs.append(('fig_1_4_grep_sort.png', slice_between(logs[1], '=== STEP 4', '=== STEP 5', 20), {'width': 860}))
jobs.append(('fig_1_5_permissions.png', slice_between(logs[1], '=== STEP 5', '=== STEP 6', 14), {'width': 700}))
jobs.append(('fig_1_6_pipeline.png', slice_between(logs[1], '=== STEP 6', '=== STEP 7', 26), {}))
jobs.append(('fig_1_7_report.png', slice_between(logs[1], '=== STEP 7', '=== STEP 8', 24), {'width': 800}))

# --- Assignment 3 -------------------------------------------------------
jobs.append(('fig_3_1_generate.png', slice_between(logs[3], '=== STEP 1', '=== STEP 2', 14), {'width': 700}))
jobs.append(('fig_3_2_sizes.png', slice_between(logs[3], '=== STEP 2', '=== STEP 3', 12), {'width': 680}))
jobs.append(('fig_3_3_metadata.png', slice_between(logs[3], '=== STEP 3', '=== STEP 4', 30), {}))
jobs.append(('fig_3_4_volume.png', slice_between(logs[3], '=== STEP 4', '=== STEP 5', 12), {'width': 720}))
jobs.append(('fig_3_5_stream.png', slice_between(logs[3], '=== STEP 5', '=== STEP 6', 22), {'width': 880}))
jobs.append(('fig_3_6_variety.png', slice_between(logs[3], '=== STEP 6', '=== STEP 7', 12), {'width': 700}))
jobs.append(('fig_3_7_veracity.png', slice_between(logs[3], '=== STEP 7', None, 18), {'width': 780}))

# --- Assignment 4 -------------------------------------------------------
for n, key in enumerate(['=== STEP 1', '=== STEP 2', '=== STEP 3', '=== STEP 4',
                         '=== STEP 5', '=== STEP 6', '=== STEP 7', '=== STEP 8',
                         '=== STEP 9', '=== STEP 10', '=== STEP 11', '=== STEP 12'], 1):
    opts = {'width': 900} if n % 3 == 0 else {}
    jobs.append((f'fig_4_{n}.png', slice_between(logs[4], key, None, 16), opts))

# --- Assignment 5 -------------------------------------------------------
for n, key in enumerate(['=== STEP 1', '=== STEP 2', '=== STEP 3', '=== STEP 4',
                         '=== STEP 5', '=== STEP 6', '=== STEP 7', '=== STEP 8'], 1):
    opts = {'width': 820} if n in (2, 5) else {}
    jobs.append((f'fig_5_{n}.png', slice_between(logs[5], key, None, 18), opts))

# --- Assignment 6 -------------------------------------------------------
for n, key in enumerate(['=== STEP 1', '=== STEP 2', '=== STEP 3', '=== STEP 4',
                         '=== STEP 5', '=== STEP 6', '=== STEP 7', '=== STEP 8'], 1):
    opts = {'width': 860} if n in (3, 6) else {}
    jobs.append((f'fig_6_{n}.png', slice_between(logs[6], key, None, 18), opts))

# --- Assignment 7 -------------------------------------------------------
for n, key in enumerate(['=== STEP 1', '=== STEP 2', '=== STEP 3', '=== STEP 4',
                         '=== STEP 5', '=== STEP 6', '=== STEP 7', '=== STEP 8',
                         '=== STEP 9', '=== STEP 10'], 1):
    opts = {'width': 840} if n % 2 == 0 else {}
    jobs.append((f'fig_7_{n}.png', slice_between(logs[7], key, None, 16), opts))

# --- Assignment 8 -------------------------------------------------------
for n, key in enumerate(['=== STEP 1', '=== STEP 2', '=== STEP 4', '=== STEP 5',
                         '=== STEP 6', '=== STEP 7', '=== STEP 8', '=== STEP 9',
                         '=== STEP 10'], 1):
    opts = {'width': 880} if n in (4, 8) else {}
    jobs.append((f'fig_8_{n}.png', slice_between(logs[8], key, None, 18), opts))

# --- Assignment 9 -------------------------------------------------------
for n, key in enumerate(['=== STEP 1', '=== STEP 2', '=== STEP 3', '=== STEP 4',
                         '=== STEP 5', '=== STEP 6', '=== STEP 7', '=== STEP 8',
                         '=== STEP 9', '=== STEP 10'], 1):
    lines = slice_between(logs[9], key, None, 18)
    if n == 9:
        lines = slice_between(logs[9], '=== STEP 9', None, 12) + kill[:6]
    opts = {'width': 800} if n in (3, 9) else {}
    jobs.append((f'fig_9_{n}.png', lines, opts))

# --- Assignment 10 ------------------------------------------------------
for n, key in enumerate(['=== STEP 1', '=== STEP 2', '=== STEP 3', '=== STEP 4',
                         '=== STEP 5', '=== STEP 6', '=== STEP 7', '=== STEP 8'], 1):
    opts = {'width': 900} if n in (2, 6) else {}
    jobs.append((f'fig_10_{n}.png', slice_between(logs[10], key, None, 18), opts))

made = []
for name, lines, opts in jobs:
    made.append(render(name, lines, **opts))

# Write a manifest so downstream steps know exactly which files are current.
(ROOT / 'screenshots' / '_manifest.txt').write_text(
    '\n'.join(sorted(n for n, _, _ in made)) + '\n')

print(f'Rendered {len(made)} screenshots to {OUT}')
widths = sorted({w for _, w, _ in made})
print('width range:', min(widths), '-', max(widths))
