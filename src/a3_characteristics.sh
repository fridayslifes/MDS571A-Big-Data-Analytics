#!/usr/bin/env bash
# MDS571A Assignment 3 - data characteristics.
set -u
cd /root
echo "Name: Praveen Kumar | Roll: 25122016"; date
mkdir -p ~/bda/a3 && cd ~/bda/a3

echo "=== STEP 1: structured + semi-structured ==="
cp ~/bda/a1/sales.csv .
for i in $(seq 1 500); do echo "{\"id\":$i,\"user\":\"u$((i%50))\",\"event\":\"click\",\"ts\":\"$(date +%FT%T)\"}" >> events.json; done
ls -lh sales.csv events.json
head -3 sales.csv
head -3 events.json

echo "=== STEP 2: unstructured files ==="
mkdir -p text_data
cp /etc/services text_data/
cp /usr/share/common-licenses/GPL-3 text_data/ 2>/dev/null || cp /usr/share/doc/bash/copyright text_data/
if [ -s text_data/ls_manual.txt ]; then :; elif [ -f /usr/share/man/man1/ls.1.gz ]; then zcat /usr/share/man/man1/ls.1.gz | col -b > text_data/ls_manual.txt; else man ls | col -b > text_data/ls_manual.txt; fi
ls -lh text_data
head -3 text_data/services

echo "=== STEP 3: metadata ==="
for f in sales.csv events.json text_data/services; do
  echo "--- $f ---"
  ls -lh "$f"
  stat "$f" | head -8
  file "$f"
  wc -l -w -c "$f"
  md5sum "$f"
done

echo "=== STEP 4: volume ==="
du -sh sales.csv events.json text_data
du -b sales.csv events.json text_data
python3 - <<'PY'
import os
s=os.path.getsize('sales.csv')
print(f'sales.csv = {s} bytes = {s/1024/1024:.4f} MiB')
print(f'files to make 1 TB (10^12 bytes): {10**12//s:,}')
PY

echo "=== STEP 5: velocity simulator (30 seconds) ==="
rm -f stream.log
( for i in $(seq 1 30); do echo "$(date +%T),sensor$((RANDOM%5)),$((RANDOM%100))" >> stream.log; sleep 1; done ) &
SIM=$!
for n in 1 2 3; do sleep 10; echo "--- refresh $n at $(date +%T) ---"; wc -l stream.log; tail -2 stream.log; done
wait $SIM
wc -l stream.log

echo "=== STEP 6: variety, head -3 of each type ==="
echo "--- structured sales.csv ---"; head -3 sales.csv
echo "--- semi-structured events.json ---"; head -3 events.json
echo "--- unstructured ls_manual.txt ---"; head -3 text_data/ls_manual.txt

echo "=== STEP 7: veracity ==="
cp sales.csv sales_dirty.csv
python3 - <<'PY'
import random
random.seed(7)
lines=open('sales_dirty.csv').read().splitlines()
for i in range(1,11):
    parts=lines[i].split(',')
    parts[3] = '' if i%2 else 'abc'
    lines[i]=','.join(parts)
open('sales_dirty.csv','w').write('\n'.join(lines)+'\n')
PY
awk -F, 'NR>1 && ($4=="" || $4 !~ /^[0-9]+$/) {print NR": "$0}' sales_dirty.csv
echo "count of bad rows:"
awk -F, 'NR>1 && ($4=="" || $4 !~ /^[0-9]+$/) {print}' sales_dirty.csv | wc -l
