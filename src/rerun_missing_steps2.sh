#!/usr/bin/env bash
# Fix-up run 2: failed-app lookup, clean md5 round trip, custom counter.
set -u
export HADOOP_ROOT_LOGGER=WARN,console
R=25122016
OUT=/root/logs

echo "########## A9 STEP 8 retry: find the FAILED final state ##########"
{
  echo "-- applications whose Final-State is FAILED --"
  yarn application -list -appStates ALL 2>/dev/null \
    | awk '/application_/ && /FAILED/ {print $1}'
  FAILED_ID=$(yarn application -list -appStates ALL 2>/dev/null \
    | awk '/application_/ && /FAILED/ {print $1; exit}')
  echo "Failed id: $FAILED_ID"
  if [ -n "$FAILED_ID" ]; then
    echo "-- yarn logs, first 40 lines --"
    yarn logs -applicationId "$FAILED_ID" 2>/dev/null | head -40
  fi
} > $OUT/a9_failedapp.log 2>&1

echo "########## A4 STEP 5 retry: honest round trip ##########"
cd /root/bda/a4
rm -rf download && mkdir -p download
{
  echo "-- why the earlier md5 differed --"
  echo "local a1/sales.csv lines: $(wc -l < /root/bda/a1/sales.csv)"
  echo "HDFS a4 sales.csv lines:  $(hdfs dfs -cat /user/$R/a4/input/sales.csv 2>/dev/null | wc -l)"
  echo "The HDFS copy grew because step 7 ran -appendToFile on it, so it is no longer"
  echo "byte-identical to the original. A clean file is used to prove the round trip."
  echo
  echo "-- clean round trip: upload, download, compare --"
  printf 'id,name,city,amount\n1,test1,City1,100\n2,test2,City2,200\n' > roundtrip.csv
  hdfs dfs -put -f roundtrip.csv /user/$R/a4/input/ 2>&1 | grep -v WARN
  hdfs dfs -get -f /user/$R/a4/input/roundtrip.csv download/ 2>&1 | grep -v WARN
  md5sum roundtrip.csv download/roundtrip.csv
  cmp -s roundtrip.csv download/roundtrip.csv \
    && echo "cmp: the downloaded copy is identical to the original" \
    || echo "cmp: files differ"
  echo
  echo "-- and the appended HDFS file, for the record --"
  md5sum /root/bda/a1/sales.csv
  hdfs dfs -checksum /user/$R/a4/input/sales.csv 2>&1 | grep -v WARN
} > $OUT/a4_verify.log 2>&1

echo "########## A9 STEP 10 retry: custom counter, full output ##########"
cd /root/bda/a8
hdfs dfs -rm -r -f /user/$R/a9/out_report >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -input /user/$R/a8/input -output /user/$R/a9/out_report \
  -mapper report_mapper.py -reducer reducer.py \
  -file report_mapper.py -file reducer.py > $OUT/a9_counter_full.log 2>&1
# keep the counter block and the counters table
grep -E "MyGroup|Lines|Map output records|Reduce output records|Successfully|status" \
  $OUT/a9_counter_full.log > $OUT/a9_counter.log
if [ ! -s $OUT/a9_counter.log ]; then
  echo "(no MyGroup lines matched; tail of the full log follows)" > $OUT/a9_counter.log
  tail -40 $OUT/a9_counter_full.log >> $OUT/a9_counter.log
fi

echo "done"
