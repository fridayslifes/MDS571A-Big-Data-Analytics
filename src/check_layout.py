#!/usr/bin/env python3
"""Layout challenge: image dimensions vs usable page width/height."""
from docx import Document
from docx.shared import Inches
from pathlib import Path
from PIL import Image

doc = Document(Path(__file__).resolve().parent.parent / 'MDS571A_Assignment_Solution.docx')
sec = doc.sections[0]
usable_w = (sec.page_width - sec.left_margin - sec.right_margin) / 914400
usable_h = (sec.page_height - sec.top_margin - sec.bottom_margin) / 914400
print(f'usable page: {usable_w:.2f} x {usable_h:.2f} in')
issues = []
for i, sh in enumerate(doc.inline_shapes):
    w = sh.width / 914400
    h = sh.height / 914400
    if w > usable_w + 0.02:
        issues.append((i, 'too wide', round(w,2)))
    if h > usable_h - 0.4:
        issues.append((i, 'too tall', round(h,2)))
print('images:', len(doc.inline_shapes))
print('max width:', round(max(s.width/914400 for s in doc.inline_shapes),2))
print('max height:', round(max(s.height/914400 for s in doc.inline_shapes),2))
print('issues:', issues if issues else 'none')
# Also confirm every figure paragraph has a caption immediately after it
paras = doc.paragraphs
missing = []
for i,p in enumerate(paras):
    if p._p.xpath('.//w:drawing'):
        nxt = ' '.join(q.text for q in paras[i+1:i+3])
        if not nxt.startswith('Fig '):
            missing.append(i)
print('images without caption:', missing if missing else 'none')
