#!/usr/bin/env python3
"""Streaming reducer: reads sorted word<TAB>count pairs and sums per word."""
import sys
current = None
total = 0
for line in sys.stdin:
    parts = line.strip().split('\t')
    if len(parts) != 2:
        continue
    key, value = parts
    try:
        count = int(value)
    except ValueError:
        continue
    if key == current:
        total += count
    else:
        if current is not None:
            sys.stdout.write(f"{current}\t{total}\n")
        current, total = key, count
if current is not None:
    sys.stdout.write(f"{current}\t{total}\n")
