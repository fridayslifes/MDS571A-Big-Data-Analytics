#!/usr/bin/env bash
# MDS571A Assignment 7 - streams, file types, distcp, YARN.
set -u
export HADOOP_ROOT_LOGGER=WARN,console
R=25122016
hdfs dfs -mkdir -p /user/$R/a7
cd /root
echo "Name: Praveen Kumar | Roll: $R"; date

echo "=== STEP 1: stdin upload ==="
echo "hello hdfs" | hdfs dfs -put - /user/$R/a7/hello.txt
hdfs dfs -cat /user/$R/a7/hello.txt

echo "=== STEP 2: pipe 100000 numbers ==="
seq 1 100000 | hdfs dfs -put - /user/$R/a7/numbers.txt
hdfs dfs -du -h /user/$R/a7/numbers.txt
hdfs dfs -cat /user/$R/a7/numbers.txt | wc -l

echo "=== STEP 3: pipe a linux pipeline ==="
ps -ef | awk '{print $1}' | sort | uniq -c | hdfs dfs -put - /user/$R/a7/proc_count.txt
hdfs dfs -cat /user/$R/a7/proc_count.txt

echo "=== STEP 4: live stream into HDFS ==="
( for i in $(seq 1 20); do echo "$(date +%T),sensor$((RANDOM%5)),$((RANDOM%100))"; sleep 1; done ) | hdfs dfs -put - /user/$R/a7/stream1.csv
hdfs dfs -cat /user/$R/a7/stream1.csv | head -5
hdfs dfs -cat /user/$R/a7/stream1.csv | wc -l

echo "=== STEP 5: append a stream ==="
seq 900001 900010 | hdfs dfs -appendToFile - /user/$R/a7/stream1.csv
hdfs dfs -cat /user/$R/a7/stream1.csv | wc -l
hdfs dfs -tail /user/$R/a7/stream1.csv

echo "=== STEP 6: stream out and aggregate ==="
hdfs dfs -cat /user/$R/a7/numbers.txt | awk '{s+=$1} END{print s}'

echo "=== STEP 7: gzip and bzip2 in HDFS ==="
seq 1 100000 | gzip -c | hdfs dfs -put - /user/$R/a7/numbers.gz
seq 1 100000 | bzip2 -c | hdfs dfs -put - /user/$R/a7/numbers.bz2
hdfs dfs -du -h /user/$R/a7/numbers.txt /user/$R/a7/numbers.gz /user/$R/a7/numbers.bz2
echo "--text on gzip--"; hdfs dfs -text /user/$R/a7/numbers.gz | head -3
echo "--text on bzip2--"; hdfs dfs -text /user/$R/a7/numbers.bz2 | head -3
echo "--cat on gzip (binary) --"; hdfs dfs -cat /user/$R/a7/numbers.gz | head -c 40 | xxd | head -3

echo "=== STEP 8: file type inspection ==="
hdfs dfs -ls /user/$R/a7/numbers.txt /user/$R/a7/numbers.gz /user/$R/a7/numbers.bz2
echo "--file - on streams--"
hdfs dfs -cat /user/$R/a7/numbers.txt | file -
hdfs dfs -cat /user/$R/a7/numbers.gz | file -
hdfs dfs -cat /user/$R/a7/numbers.bz2 | file -
echo "--first bytes--"
hdfs dfs -cat /user/$R/a7/numbers.gz | head -c 20 | xxd

echo "=== STEP 9: distcp ==="
hdfs dfs -rm -r -f /user/$R/a7_copy 2>/dev/null
hadoop distcp /user/$R/a7 /user/$R/a7_copy 2>&1 | tail -40
hdfs dfs -ls /user/$R/a7_copy | head -10

echo "=== STEP 10: YARN lists ==="
yarn node -list 2>&1 | tail -8
yarn application -list 2>&1 | tail -8
yarn application -list -appStates ALL 2>&1 | tail -12
