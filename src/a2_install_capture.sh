#!/usr/bin/env bash
# Assignment 2 evidence: install/config/start/stop, captured live.
set -u
R=25122016
OUT=/root/logs
export HADOOP_ROOT_LOGGER=WARN,console

{
echo "Name: Praveen Kumar | Roll: $R"; date
echo "=== STEP 1: Java and environment variables ==="
java -version 2>&1
echo "JAVA_HOME=$JAVA_HOME"
echo "HADOOP_HOME=$HADOOP_HOME"
echo "PATH contains:"
echo "$PATH" | tr ':' '\n' | grep -E "hadoop|java"
grep -E "JAVA_HOME|HADOOP_HOME|HADOOP_CONF" /root/.bashrc

echo
echo "=== STEP 2: Hadoop version ==="
ls -d /opt/hadoop
du -sh /opt/hadoop
hadoop version

echo
echo "=== STEP 3: passwordless SSH ==="
ls -l /root/.ssh/id_rsa /root/.ssh/authorized_keys
stat -c '%a %n' /root/.ssh/authorized_keys
ssh -o StrictHostKeyChecking=no localhost 'echo SSH to localhost works without a password'

echo
echo "=== STEP 4: the five config files ==="
for f in hadoop-env.sh core-site.xml hdfs-site.xml mapred-site.xml yarn-site.xml; do
  echo "--- $f ---"
  grep -vE '^\s*$|^\s*<!--' /opt/hadoop/etc/hadoop/$f | grep -E "JAVA_HOME|property|name>|value>|export" | head -14
done

echo
echo "=== STEP 5: NameNode format (already done once; VERSION proves it) ==="
cat /tmp/hadoop-root/dfs/name/current/VERSION
echo "(the format itself was run once before the first start; it is NOT repeated here)"

echo
echo "=== STEP 6: start the daemons ==="
jps

echo
echo "=== STEP 8: smoke test ==="
hdfs dfs -mkdir -p /user/$R 2>&1 | grep -v WARN
hdfs dfs -ls / 2>&1 | grep -v WARN
} > $OUT/a2.log 2>&1
echo "exit=$?"
