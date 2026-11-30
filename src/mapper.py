#!/usr/bin/env python3
"""Streaming mapper for WordCount: emits word<TAB>1."""
import sys
for line in sys.stdin:
    for word in line.strip().split():
        sys.stdout.write(f"{word}\t1\n")
