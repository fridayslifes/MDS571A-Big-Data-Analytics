#!/usr/bin/env bash
# MDS571A Assignment 10 - 1M rows, revenue per store, top products, data quality.
set -u
export HADOOP_ROOT_LOGGER=WARN,console
R=25122016
mkdir -p /root/bda/a10 && cd /root/bda/a10
echo "Name: Praveen Kumar | Roll: $R"; date

echo "=== STEP 1: generate 1,000,000 rows ==="
awk 'BEGIN{srand(42); for(i=1;i<=1000000;i++) printf "%d,S%02d,P%03d,%d,%d\n", i, int(rand()*20), int(rand()*100), 1+int(rand()*5), 10+int(rand()*990)}' > transactions.csv
ls -lh transactions.csv
wc -l transactions.csv
head -3 transactions.csv

echo "=== STEP 2: upload and blocks ==="
hdfs dfs -mkdir -p /user/$R/a10/input
hdfs dfs -put -f transactions.csv /user/$R/a10/input/
hdfs fsck /user/$R/a10/input/transactions.csv -files -blocks 2>&1 | head -12

echo "=== STEP 3: job 1 mapper/reducer, local test ==="
cat > m1.py <<'PY'
#!/usr/bin/env python3
import sys
for line in sys.stdin:
    p = line.strip().split(',')
    if len(p) == 5:
        print(f"{p[1]}\t{int(p[3])*int(p[4])}")
PY
cat > r1.py <<'PY'
#!/usr/bin/env python3
import sys
cur = None; total = 0
for line in sys.stdin:
    p = line.strip().split('\t')
    if len(p) != 2: continue
    k, v = p
    try: v = int(v)
    except ValueError: continue
    if k == cur: total += v
    else:
        if cur is not None: print(f"{cur}\t{total}")
        cur, total = k, v
if cur is not None: print(f"{cur}\t{total}")
PY
chmod +x m1.py r1.py
echo "-- local test on first 1000 rows --"
head -1000 transactions.csv | ./m1.py | sort | ./r1.py | head -10
head -1000 transactions.csv | ./m1.py | sort | ./r1.py > local_head1000.txt

echo "=== STEP 4: job 1 on Hadoop (timed) ==="
hdfs dfs -rm -r -f /user/$R/a10/out_revenue >/dev/null 2>&1
{ time hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -D mapreduce.job.reduces=2 -D mapreduce.job.name=RevenuePerStore \
  -input /user/$R/a10/input -output /user/$R/a10/out_revenue \
  -mapper m1.py -reducer r1.py -file m1.py -file r1.py ; } 2>&1 | grep -E "Map input records|Map output records|Reduce input groups|Reduce output records|real|user|sys|Successfully" | head -12
echo "-- first 20 result lines --"
hdfs dfs -cat /user/$R/a10/out_revenue/part-* | sort | head -20
echo "-- part files --"
hdfs dfs -ls /user/$R/a10/out_revenue | tail -4

echo "=== STEP 5: job 2 top products ==="
cat > m2.py <<'PY'
#!/usr/bin/env python3
import sys
for line in sys.stdin:
    p = line.strip().split(',')
    if len(p) == 5: print(f"{p[2]}\t{int(p[3])}")
PY
cp r1.py r2.py
chmod +x m2.py r2.py
hdfs dfs -rm -r -f /user/$R/a10/out_products >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -D mapreduce.job.reduces=2 -D mapreduce.job.name=TopProducts \
  -input /user/$R/a10/input -output /user/$R/a10/out_products \
  -mapper m2.py -reducer r2.py -file m2.py -file r2.py 2>&1 | grep -E "Map output records|Reduce output records|Successfully" | head -5
echo "-- top 10 products --"
hdfs dfs -cat /user/$R/a10/out_products/part-* | sort -t$'\t' -k2 -nr | head -10

echo "=== STEP 6: job 3 data quality ==="
cat > m3.py <<'PY'
#!/usr/bin/env python3
import sys
for line in sys.stdin:
    p = line.strip().split(',')
    if len(p) != 5: continue
    try: q, price = int(p[3]), int(p[4])
    except ValueError: print(line); continue
    if q < 1 or q > 5 or price < 10: print(line)
PY
chmod +x m3.py
hdfs dfs -rm -r -f /user/$R/a10/out_quality >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -D mapreduce.job.reduces=0 -D mapreduce.job.name=DataQuality \
  -input /user/$R/a10/input -output /user/$R/a10/out_quality \
  -mapper m3.py -file m3.py 2>&1 | grep -E "Map output records|Successfully" | head -5
echo "bad rows found in clean data:"
hdfs dfs -cat /user/$R/a10/out_quality/part-* | wc -l
echo "-- adding 5 bad rows --"
cp transactions.csv transactions_bad.csv
printf '999999,S01,P001,9,10\n1000000,S02,P002,0,50\n1000001,S03,P003,7,10\n1000002,S04,P004,2,5\n1000003,S05,P005,-1,100\n' >> transactions_bad.csv
hdfs dfs -put -f transactions_bad.csv /user/$R/a10/input_bad/transactions_bad.csv 2>/dev/null || { hdfs dfs -mkdir -p /user/$R/a10/input_bad; hdfs dfs -put -f transactions_bad.csv /user/$R/a10/input_bad/; }
hdfs dfs -rm -r -f /user/$R/a10/out_quality_bad >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -D mapreduce.job.reduces=0 -D mapreduce.job.name=DataQualityBad \
  -input /user/$R/a10/input_bad -output /user/$R/a10/out_quality_bad \
  -mapper m3.py -file m3.py 2>&1 | grep -E "Map output records|Successfully" | head -5
echo "bad rows found:"
hdfs dfs -cat /user/$R/a10/out_quality_bad/part-* | head -10
hdfs dfs -cat /user/$R/a10/out_quality_bad/part-* | wc -l

echo "=== STEP 7: Linux timing and diff ==="
{ time awk -F, '{s[$2]+=$4*$5} END{for(k in s) print k"\t"s[k]}' transactions.csv | sort > local_out.txt ; } 2>&1 | tail -4
echo "local result:"; head -5 local_out.txt
hdfs dfs -getmerge /user/$R/a10/out_revenue hadoop_out.txt
echo "-- diff --"
diff -s <(sort local_out.txt) <(sort hadoop_out.txt)

echo "=== STEP 8: comparison values ==="
echo "input size: $(du -h transactions.csv | cut -f1), rows: $(wc -l < transactions.csv)"
echo "map tasks: $(hdfs dfs -cat /user/$R/a10/out_revenue/part-* | wc -l) output parts, reducers: 2"
wc -l local_out.txt hadoop_out.txt
