#!/usr/bin/env python3
"""Set the correct identity across lab scripts, logs, screenshots and report."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OLD = '25122016'
NEW = '25122016'
# Files whose text must change. Binary outputs / PDFs are left untouched.
targets = []
for folder in ('src', 'logs', 'screenshots', 'data'):
    for p in (ROOT/folder).rglob('*'):
        if p.is_file() and p.suffix.lower() in {'.sh','.py','.log','.txt','.java','.md'}:
            targets.append(p)
targets += [ROOT/'assignment_text.txt']
changed=[]
for p in targets:
    try:
        s=p.read_text(errors='replace')
    except Exception:
        continue
    if OLD in s:
        p.write_text(s.replace(OLD,NEW))
        changed.append(str(p.relative_to(ROOT)))
print('updated',len(changed),'files')
for f in changed[:30]: print(' ',f)
