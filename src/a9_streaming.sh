#!/usr/bin/env bash
# MDS571A Assignment 9 - Hadoop Streaming, local testing, failure handling.
set -u
export HADOOP_ROOT_LOGGER=WARN,console
R=25122016
cd /root/bda/a8
echo "Name: Praveen Kumar | Roll: $R"; date

echo "=== STEP 1: mapper and reducer ==="
cp /root/src/mapper.py /root/src/reducer.py .
chmod +x mapper.py reducer.py
head -2 mapper.py
head -2 reducer.py
ls -l mapper.py reducer.py

echo "=== STEP 2: local pipeline test ==="
echo "-- mapper alone --"; cat input/one.txt | ./mapper.py | head -5
echo "-- after sort --"; cat input/one.txt | ./mapper.py | sort -k1,1 | head -5
echo "-- final result --"; cat input/one.txt | ./mapper.py | sort -k1,1 | ./reducer.py | head -10
cat input/*.txt | ./mapper.py | sort -k1,1 | ./reducer.py > local_wordcount.txt
wc -l local_wordcount.txt

echo "=== STEP 3: Hadoop Streaming ==="
hdfs dfs -rm -r -f /user/$R/a9/out1 >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -input /user/$R/a8/input -output /user/$R/a9/out1 \
  -mapper mapper.py -reducer reducer.py -file mapper.py -file reducer.py 2>&1 | grep -E "Map input records|Map output records|Reduce input groups|Reduce output records|Successfully|streaming job" | head -12

echo "=== STEP 4: diff local vs Hadoop ==="
hdfs dfs -getmerge /user/$R/a9/out1 hadoop_wordcount.txt
diff -s local_wordcount.txt hadoop_wordcount.txt

echo "=== STEP 5: map-only job ==="
hdfs dfs -rm -r -f /user/$R/a9/out_maponly >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -D mapreduce.job.reduces=0 -input /user/$R/a8/input -output /user/$R/a9/out_maponly \
  -mapper mapper.py -file mapper.py 2>&1 | grep -E "Map output records|Reduce output records|Successfully" | head -6
hdfs dfs -cat /user/$R/a9/out_maponly/part-* | head -5
hdfs dfs -cat /user/$R/a9/out_maponly/part-* | wc -l

echo "=== STEP 6: shell-only job ==="
hdfs dfs -rm -r -f /user/$R/a9/out_shell >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -input /user/$R/a9/out1/part-00000 -output /user/$R/a9/out_shell \
  -mapper /bin/cat -reducer /usr/bin/wc 2>&1 | grep -E "Map output records|Reduce output records|Successfully" | head -6
hdfs dfs -cat /user/$R/a9/out_shell/part-* | head -5

echo "=== STEP 7: forced failure ==="
sed '1a import sys; sys.exit(1)' mapper.py > bad_mapper.py
chmod +x bad_mapper.py
hdfs dfs -rm -r -f /user/$R/a9/out_fail >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -D mapreduce.map.maxattempts=2 -input /user/$R/a8/input -output /user/$R/a9/out_fail \
  -mapper bad_mapper.py -reducer reducer.py -file bad_mapper.py -file reducer.py 2>&1 | grep -E "Failed|attempt|Job failed|mapreduce.Job" | tail -20

echo "=== STEP 8: failed application and logs ==="
yarn application -list -appStates FAILED 2>&1 | tail -8
FAILED_ID=$(yarn application -list -appStates FAILED 2>/dev/null | awk '/application_/{print $1; exit}')
echo "Failed id: $FAILED_ID"
yarn logs -applicationId "$FAILED_ID" 2>/dev/null | head -25

echo "=== STEP 9: kill a running job ==="
sed '2i import time; time.sleep(30)' mapper.py > slow_mapper.py
chmod +x slow_mapper.py
hdfs dfs -rm -r -f /user/$R/a9/out_kill >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -input /user/$R/a8/input -output /user/$R/a9/out_kill \
  -mapper slow_mapper.py -reducer reducer.py -file slow_mapper.py -file reducer.py > /root/logs/a9_killjob.log 2>&1 &
JOBPID=$!
sleep 12
echo "-- before kill --"
yarn application -list 2>/dev/null | grep -E "application_|streaming" | head -5
KILL_ID=$(yarn application -list 2>/dev/null | grep "RUNNING" | awk '/streamjob/{print $1; exit}')
if [ -z "$KILL_ID" ]; then KILL_ID=$(yarn application -list 2>/dev/null | grep "RUNNING" | awk '/streaming/{print $1; exit}'); fi
echo "Killing $KILL_ID"
yarn application -kill "$KILL_ID" 2>&1 | tail -5
wait $JOBPID 2>/dev/null || true
echo "-- after kill --"
yarn application -list -appStates KILLED 2>/dev/null | tail -5

echo "=== STEP 10: status and custom counter ==="
sed -e '/for line in sys.stdin:/a\    sys.stderr.write("reporter:status:processing line\\n")\n    sys.stderr.write("reporter:counter:MyGroup,Lines,1\\n")' mapper.py > report_mapper.py
chmod +x report_mapper.py
hdfs dfs -rm -r -f /user/$R/a9/out_report >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -input /user/$R/a8/input -output /user/$R/a9/out_report \
  -mapper report_mapper.py -reducer reducer.py -file report_mapper.py -file reducer.py 2>&1 | grep -E "MyGroup|Lines|Map output records|Reduce output records|Successfully" | head -12
