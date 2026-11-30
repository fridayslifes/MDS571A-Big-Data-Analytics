#!/usr/bin/env bash
# MDS571A Assignment 5 - blocks, replication, NameNode/DataNode.
set -u
export HADOOP_ROOT_LOGGER=WARN,console
R=25122016
cd /root
echo "Name: Praveen Kumar | Roll: $R"; date

echo "=== STEP 1: 300 MB file ==="
dd if=/dev/urandom of=/root/big300.bin bs=1M count=300 status=none
ls -lh /root/big300.bin

echo "=== STEP 2: cluster settings ==="
for k in dfs.blocksize dfs.replication fs.defaultFS; do echo -n "$k = "; hdfs getconf -confKey $k; done
echo -n "namenodes = "; hdfs getconf -namenodes

echo "=== STEP 3: default block size ==="
hdfs dfs -mkdir -p /user/$R/a5
hdfs dfs -put -f /root/big300.bin /user/$R/a5/default.bin
hdfs fsck /user/$R/a5/default.bin -files -blocks -locations 2>&1 | head -20

echo "=== STEP 4: 64 MB blocks ==="
hdfs dfs -D dfs.blocksize=67108864 -put -f /root/big300.bin /user/$R/a5/bs64.bin
hdfs fsck /user/$R/a5/bs64.bin -files -blocks 2>&1 | head -20

echo "=== STEP 5: setrep 2 on one node ==="
hdfs dfs -setrep 2 /user/$R/a5/bs64.bin
echo "Note: -w was omitted. With one DataNode the wait version never reaches 2 replicas."
hdfs fsck /user/$R/a5/bs64.bin -files -blocks 2>&1 | head -20

echo "=== STEP 6: cluster report and safemode ==="
hdfs dfsadmin -report | head -30
hdfs dfsadmin -safemode get

echo "=== STEP 7: real block files ==="
DDIR=$(hdfs getconf -confKey dfs.datanode.data.dir | cut -d, -f1 | sed 's|file://||')
echo "DataNode dir: $DDIR"
find "$DDIR" -name "blk_*" | head -8
for b in $(find "$DDIR" -name "blk_*" -size +10M | head -2); do ls -lh "$b"; done

echo "=== STEP 8: NameNode metadata and logs ==="
ND=$(find /tmp/hadoop-root/dfs -maxdepth 2 -type d -name current | head -1)
echo "NameNode current dir: $ND"
ls -lh "$ND" | head -15
echo "-- namenode log tail --"
tail -20 $HADOOP_HOME/logs/*namenode*.log
echo "-- datanode log tail --"
tail -20 $HADOOP_HOME/logs/*datanode*.log
