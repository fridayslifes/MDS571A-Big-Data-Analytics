#!/usr/bin/env python3
"""Independent review of the finished Word document."""
from pathlib import Path
from docx import Document
from zipfile import ZipFile
import re

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / 'MDS571A_Assignment_Solution.docx'
BAD = [
 'in conclusion', 'delve', 'leverage', 'it is important to note', 'I hope this helps',
 'let me know', 'great question', 'of course!', 'certainly!', 'vibrant', 'tapestry',
 'testament', 'pivotal', 'underscore', 'showcase', 'at its core', 'the real question is',
 'exciting times', 'moving forward', 'in today\'s rapidly', 'Moreover', 'Furthermore',
]

d = Document(DOC)
text = '\n'.join(p.text for p in d.paragraphs)
for t in d.tables:
    for row in t.rows:
        text += '\n' + ' | '.join(c.text for c in row.cells)

print('=== STRUCTURE ===')
print('paragraphs', len(d.paragraphs), 'tables', len(d.tables), 'images', len(d.inline_shapes))
heads = [p.text for p in d.paragraphs if p.style.name.startswith('Heading')]
print('headings', len(heads))
for h in heads:
    print(' ', h)

print('\n=== QUESTION COVERAGE ===')
questions = [
 'Why is sort | uniq -c', 'chmod 640 mean', 'two limits of single-machine',
 'What does each daemon', 'format not be repeated', 'multi-node cluster',
 'hardest to store', 'Volume, Velocity, Variety', 'Hadoop with an RDBMS',
 '-put, -copyFromLocal', 'skipTrash', 'hdfs dfs -ls different',
 'How many blocks', 'NameNode and what is stored', 'large blocks',
 'moveFromLocal be dangerous', '-cat, -tail and -text', 'space quota halfway',
 'does the - after -put', 'cat show garbage', 'distcp run under',
 'Mapper and the Reducer', 'Map output records counter', 'Combiner do',
 'sorted by key', 'retry a failed task', 'Streaming compared',
 'Hadoop faster than awk', 'At what data size', 'How many map tasks',
]
missing = [q for q in questions if q.lower() not in text.lower()]
print(f'{len(questions)-len(missing)}/{len(questions)} question prompts found')
if missing: print('MISSING:', missing)

print('\n=== AI-PHRASE SCAN ===')
hits = [b for b in BAD if b.lower() in text.lower()]
print('hits:', hits if hits else 'none')

print('\n=== IMAGE CHECK ===')
with ZipFile(DOC) as z:
    media = [n for n in z.namelist() if n.startswith('word/media/')]
    print('embedded media files:', len(media))
    bad = [n for n in media if z.getinfo(n).file_size < 1000]
    print('suspiciously small images:', bad)
print('screenshots on disk:', len(list((ROOT/'screenshots').glob('*.png'))))

print('\n=== FIGURE CAPTIONS ===')
caps = [p.text for p in d.paragraphs if p.text.startswith('Fig ')]
print('captions:', len(caps))
figs = sorted(set(re.search(r'Fig ([\d.]+[a-z]?)', c).group(1) for c in caps if re.search(r'Fig ([\d.]+[a-z]?)', c)))
print('figure numbers:', figs)

print('\n=== KEY NUMBERS ===')
for token in ['12.095', '0.092', '4,680', '4680', '4320', '360', 'Under replicated', '1000000', '25122016']:
    print(token, ':', token in text)

print('\n=== ZIP HEALTH ===')
with ZipFile(DOC) as z:
    print('testzip:', z.testzip())
