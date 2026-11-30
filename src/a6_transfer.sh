#!/usr/bin/env bash
# MDS571A Assignment 6 - moving files in and out of HDFS.
set -u
export HADOOP_ROOT_LOGGER=WARN,console
R=25122016
mkdir -p /root/bda/a6/data && cd /root/bda/a6
echo "Name: Praveen Kumar | Roll: $R"; date

echo "=== STEP 1: four local files and md5 ==="
cp /root/bda/a1/sales.csv .
printf 'plain text file for a6\nsample line two\n' > notes.txt
( for i in $(seq 1 5000); do echo "$(date +%T.%N) INFO event $i"; done ) > app.log
dd if=/dev/urandom of=data/blob50.bin bs=1M count=50 status=none
md5sum sales.csv notes.txt app.log data/blob50.bin
ls -lh sales.csv notes.txt app.log data/blob50.bin

echo "=== STEP 2: three upload commands ==="
hdfs dfs -mkdir -p /user/$R/a6
echo "-- before moveFromLocal --"; ls -lh notes.txt
hdfs dfs -put -f sales.csv /user/$R/a6/
hdfs dfs -copyFromLocal -f app.log /user/$R/a6/
hdfs dfs -moveFromLocal data/blob50.bin /user/$R/a6/
echo "-- after moveFromLocal --"; ls -lh data/ ; echo "notes.txt still local:"; ls -lh notes.txt
# use a dedicated file for moveFromLocal demo on notes
hdfs dfs -moveFromLocal notes.txt /user/$R/a6/
echo "-- notes.txt after move --"; ls -lh notes.txt 2>&1 || echo "local notes.txt is gone"
hdfs dfs -ls /user/$R/a6

echo "=== STEP 3: -f overwrite and error ==="
hdfs dfs -put -f sales.csv /user/$R/a6/sales.csv
echo "now without -f:"
hdfs dfs -put sales.csv /user/$R/a6/sales.csv 2>&1 | head -5

echo "=== STEP 4: upload a directory ==="
hdfs dfs -put -f /root/bda/a6/data /user/$R/a6/
hdfs dfs -ls -R /user/$R/a6/data

echo "=== STEP 5: download and verify ==="
rm -rf /root/bda/a6/download && mkdir -p /root/bda/a6/download
hdfs dfs -get /user/$R/a6/sales.csv /root/bda/a6/download/
hdfs dfs -copyToLocal /user/$R/a6/app.log /root/bda/a6/download/
md5sum sales.csv /root/bda/a6/download/sales.csv
cmp -s sales.csv /root/bda/a6/download/sales.csv && echo "diff: files identical"
md5sum app.log /root/bda/a6/download/app.log

echo "=== STEP 6: read from HDFS ==="
echo "--cat--"; hdfs dfs -cat /user/$R/a6/app.log | head -3
echo "--tail--"; hdfs dfs -tail /user/$R/a6/app.log
echo "--text--"; hdfs dfs -text /user/$R/a6/app.log | head -3

echo "=== STEP 7: timed transfer ==="
echo "recreating local 50MB file for timing"
dd if=/dev/urandom of=/root/bda/a6/blob50b.bin bs=1M count=50 status=none
time hdfs dfs -put -f /root/bda/a6/blob50b.bin /user/$R/a6/blob50b.bin
hdfs dfs -checksum /user/$R/a6/blob50b.bin

echo "=== STEP 8: quotas ==="
hdfs dfs -mkdir -p /user/$R/a6/quota
hdfs dfsadmin -setQuota 10 /user/$R/a6/quota
hdfs dfsadmin -setSpaceQuota 500m /user/$R/a6/quota
hdfs dfs -count -q /user/$R/a6/quota
mkdir -p quota
cp sales.csv quota/f1.csv; cp sales.csv quota/f2.csv; cp sales.csv quota/f3.csv
hdfs dfs -put quota/f1.csv quota/f2.csv quota/f3.csv /user/$R/a6/quota/
echo "trying to exceed the 500m space quota with a 600m file:"
dd if=/dev/zero of=/root/bda/a6/blob600.bin bs=1M count=600 status=none
hdfs dfs -put /root/bda/a6/blob600.bin /user/$R/a6/quota/ 2>&1 | head -5
hdfs dfsadmin -clrQuota /user/$R/a6/quota
hdfs dfsadmin -clrSpaceQuota /user/$R/a6/quota
hdfs dfs -count -q /user/$R/a6/quota
