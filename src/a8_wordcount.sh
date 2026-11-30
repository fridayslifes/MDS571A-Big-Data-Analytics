#!/usr/bin/env bash
# MDS571A Assignment 8 - WordCount with the example jar and Java.
set -u
export HADOOP_ROOT_LOGGER=WARN,console
R=25122016
mkdir -p /root/bda/a8/input && cd /root/bda/a8
echo "Name: Praveen Kumar | Roll: $R"; date

echo "=== STEP 1: input files ==="
for f in one two three; do
  for i in $(seq 1 60); do echo "big data big ideas with hadoop big data and mapreduce lesson $i data" >> input/$f.txt; done
done
wc -l input/*.txt
hdfs dfs -mkdir -p /user/$R/a8/input
hdfs dfs -put -f input/*.txt /user/$R/a8/input/
hdfs dfs -ls /user/$R/a8/input
hdfs dfs -cat /user/$R/a8/input/one.txt | head -3

echo "=== STEP 2: built-in wordcount ==="
hdfs dfs -rm -r -f /user/$R/a8/out1 >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-*.jar wordcount /user/$R/a8/input /user/$R/a8/out1 2>&1 | tail -35

echo "=== STEP 4: result files and top 10 ==="
hdfs dfs -ls /user/$R/a8/out1
hdfs dfs -cat /user/$R/a8/out1/part-r-00000 | sort -k2 -nr | head -10

echo "=== STEP 5: rerun error ==="
hadoop jar $HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-*.jar wordcount /user/$R/a8/input /user/$R/a8/out1 2>&1 | tail -8

echo "=== STEP 6: two reducers ==="
hdfs dfs -rm -r -f /user/$R/a8/out_2red >/dev/null 2>&1
hadoop jar $HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-*.jar -D mapreduce.job.reduces=2 wordcount /user/$R/a8/input /user/$R/a8/out_2red 2>&1 | grep -E "Map input records|Map output records|Reduce input groups|Reduce output records|Successfully" | head -10
hdfs dfs -ls /user/$R/a8/out_2red
echo "-- words appearing in both parts --"
hdfs dfs -cat /user/$R/a8/out_2red/part-* | cut -f1 | sort | uniq -d | head -10

echo "=== STEP 7: local verification ==="
cat input/*.txt | tr -s ' ' '\n' | sort | uniq -c | sort -nr | head -10

echo "=== STEP 8: own Java WordCount ==="
cat > WordCount.java <<'JAVA'
import java.io.IOException;
import java.util.StringTokenizer;
import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

public class WordCount {
  public static class TokenizerMapper extends Mapper<Object, Text, Text, IntWritable> {
    private final static IntWritable one = new IntWritable(1);
    private Text word = new Text();
    public void map(Object key, Text value, Context context) throws IOException, InterruptedException {
      StringTokenizer itr = new StringTokenizer(value.toString());
      while (itr.hasMoreTokens()) { word.set(itr.nextToken()); context.write(word, one); }
    }
  }
  public static class IntSumReducer extends Reducer<Text,IntWritable,Text,IntWritable> {
    private IntWritable result = new IntWritable();
    public void reduce(Text key, Iterable<IntWritable> values, Context context) throws IOException, InterruptedException {
      int sum = 0; for (IntWritable val : values) sum += val.get();
      result.set(sum); context.write(key, result);
    }
  }
  public static void main(String[] args) throws Exception {
    Configuration conf = new Configuration();
    Job job = Job.getInstance(conf, "word count");
    job.setJarByClass(WordCount.class);
    job.setMapperClass(TokenizerMapper.class);
    job.setCombinerClass(IntSumReducer.class);
    job.setReducerClass(IntSumReducer.class);
    job.setOutputKeyClass(Text.class);
    job.setOutputValueClass(IntWritable.class);
    FileInputFormat.addInputPath(job, new Path(args[0]));
    FileOutputFormat.setOutputPath(job, new Path(args[1]));
    System.exit(job.waitForCompletion(true) ? 0 : 1);
  }
}
JAVA
mkdir -p classes
javac -classpath $(hadoop classpath) -d classes WordCount.java
jar -cvf wc.jar -C classes/ . >/dev/null
hdfs dfs -rm -r -f /user/$R/a8/out2 >/dev/null 2>&1
hadoop jar wc.jar WordCount /user/$R/a8/input /user/$R/a8/out2 2>&1 | grep -E "Map input records|Map output records|Reduce input groups|Reduce output records" | head -8
hdfs dfs -cat /user/$R/a8/out2/part-r-00000 | sort -k2 -nr | head -5

echo "=== STEP 9: case-insensitive, ignore words shorter than 3 ==="
sed -e 's/StringTokenizer itr = new StringTokenizer(value.toString());/StringTokenizer itr = new StringTokenizer(value.toString().toLowerCase());/' \
    -e 's/while (itr.hasMoreTokens()) { word.set(itr.nextToken()); context.write(word, one); }/while (itr.hasMoreTokens()) { String t = itr.nextToken(); if (t.length() >= 3) { word.set(t); context.write(word, one); } }/' \
    WordCount.java > WordCountModified.java
sed -i 's/public class WordCount /public class WordCountModified /; s/WordCount.class/WordCountModified.class/' WordCountModified.java
mkdir -p classes_mod
javac -classpath $(hadoop classpath) -d classes_mod WordCountModified.java
jar -cvf wc_mod.jar -C classes_mod/ . >/dev/null
hdfs dfs -rm -r -f /user/$R/a8/out3 >/dev/null 2>&1
hadoop jar wc_mod.jar WordCountModified /user/$R/a8/input /user/$R/a8/out3 2>&1 | grep -E "Map output records|Reduce output records" | head -5
echo "-- diff of the two Java outputs --"
diff <(hdfs dfs -cat /user/$R/a8/out2/part-r-00000 | sort) <(hdfs dfs -cat /user/$R/a8/out3/part-r-00000 | sort) | head -20

echo "=== STEP 10: YARN job list ==="
yarn application -list -appStates FINISHED 2>&1 | tail -12
