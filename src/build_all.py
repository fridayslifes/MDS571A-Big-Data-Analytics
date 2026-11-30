#!/usr/bin/env python3
"""Build all 10 MDS571A assignment documents."""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from docbase import build  # noqa: E402
from docs import doc1, doc2, doc3, doc4, doc5, doc6, doc7, doc8, doc9, doc10  # noqa: E402

DOCS = [
    (1, "Linux command-line toolkit for big data", doc1),
    (2, "Installing and configuring Hadoop", doc2),
    (3, "Identifying data characteristics", doc3),
    (4, "HDFS shell commands", doc4),
    (5, "Inside HDFS: blocks, replication and the master-slave design", doc5),
    (6, "Moving local files into and out of HDFS", doc6),
    (7, "Data streams, file types, distcp and YARN", doc7),
    (8, "Running and writing MapReduce WordCount", doc8),
    (9, "MapReduce with Hadoop Streaming, testing and failure handling", doc9),
    (10, "Analysing a large dataset: Linux versus Hadoop", doc10),
]

def main():
    out = []
    for no, title, fn in DOCS:
        p = build(no, title, fn)
        out.append(p)
    print(f"TOTAL {len(out)} files")
    for p in out:
        print(f" {p.stat().st_size:>9}  {p.name}")

if __name__ == "__main__":
    main()
