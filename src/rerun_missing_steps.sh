#!/usr/bin/env bash
# MDS571A - re-run the steps whose earlier output was lost or incomplete.
# Each block writes its own log so the report can quote real text.
set -u
export HADOOP_ROOT_LOGGER=WARN,console
R=25122016
OUT=/root/logs
mkdir -p $OUT

echo "########## A8 STEP 6: two reducers ##########"
cd /root/bda/a8
hdfs dfs -rm -r -f /user/$R/a8/out_2red >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-*.jar \
  wordcount -D mapreduce.job.reduces=2 \
  /user/$R/a8/input /user/$R/a8/out_2red 2>&1 \
  | grep -E "Map input records|Map output records|Reduce input groups|Reduce output records|reduce tasks|Successfully" \
  > $OUT/a8_2red.log
hdfs dfs -ls /user/$R/a8/out_2red 2>&1 | grep -v WARN >> $OUT/a8_2red.log
echo "-- words appearing in both parts (expect none) --" >> $OUT/a8_2red.log
hdfs dfs -cat /user/$R/a8/out_2red/part-* 2>/dev/null | cut -f1 | sort | uniq -d >> $OUT/a8_2red.log
echo "-- lines in each part --" >> $OUT/a8_2red.log
for f in 00000 00001; do
  hdfs dfs -cat /user/$R/a8/out_2red/part-r-$f 2>/dev/null | wc -l >> $OUT/a8_2red.log
done

echo "########## A9 STEP 7: forced failure ##########"
cd /root/bda/a8
sed '1a import sys; sys.exit(1)' mapper.py > bad_mapper.py
chmod +x bad_mapper.py
hdfs dfs -rm -r -f /user/$R/a9/out_fail >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -D mapreduce.map.maxattempts=2 \
  -input /user/$R/a8/input -output /user/$R/a9/out_fail \
  -mapper bad_mapper.py -reducer reducer.py \
  -file bad_mapper.py -file reducer.py > $OUT/a9_fail.log 2>&1
echo "exit status: $?" >> $OUT/a9_fail.log

echo "########## A9 STEP 8: failed app and logs ##########"
{
  yarn application -list -appStates FAILED 2>&1 | grep -v WARN
  FAILED_ID=$(yarn application -list -appStates FAILED 2>/dev/null | awk '/application_/{print $1; exit}')
  echo "Failed id: $FAILED_ID"
  yarn logs -applicationId "$FAILED_ID" 2>/dev/null | head -40
} > $OUT/a9_failedapp.log 2>&1

echo "########## A9 STEP 10: custom counter ##########"
cd /root/bda/a8
hdfs dfs -rm -r -f /user/$R/a9/out_report >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -input /user/$R/a8/input -output /user/$R/a9/out_report \
  -mapper report_mapper.py -reducer reducer.py \
  -file report_mapper.py -file reducer.py 2>&1 \
  | grep -E "MyGroup|Lines|Map output records|Reduce output records|Successfully" \
  > $OUT/a9_counter.log

echo "########## A4 STEP 5: download and verify ##########"
cd /root/bda/a4 2>/dev/null || { mkdir -p /root/bda/a4 && cd /root/bda/a4; }
rm -rf download && mkdir -p download
hdfs dfs -get -f /user/$R/a4/input/sales.csv download/ >/dev/null 2>&1
{
  echo "-- md5 of local upload source and HDFS download --"
  md5sum /root/bda/a1/sales.csv download/sales.csv
  echo "-- direct comparison --"
  cmp -s /root/bda/a1/sales.csv download/sales.csv && echo "cmp: files are identical" || echo "cmp: files differ"
} > $OUT/a4_verify.log 2>&1

echo "########## A6 STEP 2: moveFromLocal really removes the local file ##########"
cd /root/bda/a6
hdfs dfs -rm -f /user/$R/a6/movedemo.txt >/dev/null 2>&1
printf 'this file will leave the local disk\nline two\n' > movedemo.txt
{
  echo "-- before moveFromLocal --"
  ls -l movedemo.txt
  hdfs dfs -moveFromLocal movedemo.txt /user/$R/a6/ 2>&1 | grep -v WARN
  echo "-- after moveFromLocal --"
  ls -l movedemo.txt 2>&1 || echo "movedemo.txt is gone from the local disk"
  echo "-- it is now in HDFS --"
  hdfs dfs -ls /user/$R/a6/movedemo.txt 2>&1 | grep -v WARN
} > $OUT/a6_movedemo.log 2>&1

echo "done"
