#!/usr/bin/env bash
# Capture the custom counter with full stdout (no logger suppression).
set -u
R=25122016
OUT=/root/logs
cd /root/bda/a8
hdfs dfs -rm -r -f /user/$R/a9/out_counter >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -input /user/$R/a8/input -output /user/$R/a9/out_counter \
  -mapper report_mapper.py -reducer reducer.py \
  -file report_mapper.py -file reducer.py > $OUT/a9_counter_full.log 2>&1
echo "exit=$?"
{
  echo "-- custom counter block --"
  sed -n '/MyGroup/,+6p' $OUT/a9_counter_full.log | head -20
  echo
  echo "-- job counters, condensed --"
  grep -E "Map output records|Reduce output records|Map input records|Reduce input groups" $OUT/a9_counter_full.log
} > $OUT/a9_counter.log
# The failed app has no aggregated logs (aggregation is off); record that honestly.
{
  echo "-- applications in a FAILED final state --"
  yarn application -list -appStates ALL 2>/dev/null | awk '/application_/ && /FAILED/'
  echo
  echo "-- per-attempt diagnostics from the client log --"
  grep -E "attempt_|Task failed|Error running child|exit code|Container killed" \
    $OUT/a9_fail.log | head -20
} > $OUT/a9_failedapp.log
echo done
