#!/usr/bin/env bash
# MDS571A Assignment 4 - HDFS shell commands.
set -u
export HADOOP_ROOT_LOGGER=WARN,console
R=25122016
cd /root/bda/a1
echo "Name: Praveen Kumar | Roll: $R"; date
echo "=== STEP 0: daemons ==="
jps

echo "=== STEP 1: directory tree ==="
hdfs dfs -mkdir -p /user/$R/a4/{input,output,archive}
hdfs dfs -ls -R /user/$R

echo "=== STEP 2: upload ==="
hdfs dfs -put sales.csv /user/$R/a4/input/
hdfs dfs -copyFromLocal ../a3/events.json /user/$R/a4/input/
hdfs dfs -ls /user/$R/a4/input

echo "=== STEP 3: read ==="
echo "--cat--"; hdfs dfs -cat /user/$R/a4/input/sales.csv | head -5
echo "--tail--"; hdfs dfs -tail /user/$R/a4/input/sales.csv
echo "--pipe head--"; hdfs dfs -cat /user/$R/a4/input/events.json | head -3

echo "=== STEP 4: copy, move, rename ==="
hdfs dfs -cp /user/$R/a4/input/sales.csv /user/$R/a4/output/sales_backup.csv
hdfs dfs -mv /user/$R/a4/output/sales_backup.csv /user/$R/a4/archive/sales_renamed.csv
hdfs dfs -ls -R /user/$R/a4/archive

echo "=== STEP 5: download and verify ==="
rm -rf /root/bda/a4/download && mkdir -p /root/bda/a4/download
hdfs dfs -get /user/$R/a4/input/sales.csv /root/bda/a4/download/
hdfs dfs -copyToLocal /user/$R/a4/input/events.json /root/bda/a4/download/
md5sum sales.csv /root/bda/a4/download/sales.csv
cmp -s sales.csv /root/bda/a4/download/sales.csv && echo "diff: files identical"

echo "=== STEP 6: getmerge ==="
hdfs dfs -getmerge /user/$R/a4/input /root/bda/a4/merged.txt
wc -l /root/bda/a4/merged.txt

echo "=== STEP 7: appendToFile ==="
echo "1001,cust1001,City1,4321" > extra.txt
hdfs dfs -appendToFile extra.txt /user/$R/a4/input/sales.csv
hdfs dfs -cat /user/$R/a4/input/sales.csv | wc -l
hdfs dfs -tail /user/$R/a4/input/sales.csv

echo "=== STEP 8: space and metadata ==="
hdfs dfs -du -h /user/$R/a4/input
hdfs dfs -df -h /
hdfs dfs -count -q /user/$R/a4/input
hdfs dfs -stat "%n %b %r %o" /user/$R/a4/input/sales.csv
hdfs dfs -checksum /user/$R/a4/input/sales.csv

echo "=== STEP 9: permissions ==="
hdfs dfs -chmod 750 /user/$R/a4/output
hdfs dfs -chown root /user/$R/a4/output
hdfs dfs -chgrp root /user/$R/a4/output
hdfs dfs -ls /user/$R/a4

echo "=== STEP 10: replication ==="
hdfs dfs -setrep -w 1 /user/$R/a4/input/sales.csv
hdfs dfs -ls /user/$R/a4/input/sales.csv

echo "=== STEP 11: delete and trash ==="
hdfs dfs -put extra.txt /user/$R/a4/output/extra.txt
hdfs dfs -rm /user/$R/a4/output/extra.txt
hdfs dfs -ls /user/root/.Trash/Current/user/$R/a4/output/ 2>/dev/null || true
hdfs dfs -rm -r /user/$R/a4/output
hdfs dfs -put extra.txt /user/$R/a4/output/temp.txt
hdfs dfs -rm -skipTrash /user/$R/a4/output/temp.txt
hdfs dfs -ls /user/$R/a4/output

echo "=== STEP 12: help ==="
hdfs dfs -help | head -25
echo "-- usage ls --"
hdfs dfs -usage ls | head -20
