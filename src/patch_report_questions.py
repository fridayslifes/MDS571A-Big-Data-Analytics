#!/usr/bin/env python3
"""Patch build_report.py: add exact assignment question wording before answers."""
from pathlib import Path
p = Path(__file__).resolve().parent / 'build_report.py'
s = p.read_text()
# Insert a mapping from old phrase to exact PDF phrase in the para() calls that pose questions.
repl = {
 "para('Why is sort | uniq -c used instead of uniq -c alone?', bold=True, after=2)":
 "para('Question: Why is sort | uniq -c used instead of uniq -c alone?', bold=True, after=2)",
 "para('What does chmod 640 mean?', bold=True, after=2)":
 "para('Question: What does chmod 640 mean in terms of owner, group and others?', bold=True, after=2)",
 "para('Two limits of single-machine tools at 5 TB', bold=True, after=2)":
 "para('Question: Name two limits of single-machine Linux tools when the file grows to 5 TB.', bold=True, after=2)",
 "para('What does each daemon do?', bold=True, after=2)":
 "para('Question: What does each daemon in the jps output do?', bold=True, after=2)",
 "para('Why not repeat hdfs namenode -format?', bold=True, after=2)":
 "para('Question: Why must hdfs namenode -format not be repeated on a cluster that already holds data?', bold=True, after=2)",
 "para('What changes for a real multi-node cluster?', bold=True, after=2)":
 "para('Question: Which parts of the configuration change when moving from pseudo-distributed to a real multi-node cluster?', bold=True, after=2)",
 "para('Which dataset is hardest to put in a relational table?', bold=True, after=2)":
 "para('Question: Which of your three datasets is hardest to store in a relational table, and why?', bold=True, after=2)",
 "para('How did the 4Vs show up?', bold=True, after=2)":
 "para('Question: How did Volume, Velocity, Variety and Veracity each show up in your experiment?', bold=True, after=2)",
 "para('Hadoop versus an RDBMS for events.json (5 lines)', bold=True, after=2)":
 "para('Question: In 5 lines, compare Hadoop with an RDBMS for storing the events.json data.', bold=True, after=2)",
 "para('Difference between -put, -copyFromLocal and -moveFromLocal', bold=True, after=2)":
 "para('Question: Difference between -put, -copyFromLocal and -moveFromLocal.', bold=True, after=2)",
 "para('Effect of -skipTrash and is -rm recoverable?', bold=True, after=2)":
 "para('Question: What is the effect of -skipTrash? Is -rm recoverable?', bold=True, after=2)",
 "para('How is hdfs dfs -ls different, and where does /user/<RollNo> live?', bold=True, after=2)":
 "para('Question: How is hdfs dfs -ls different from the Linux ls, and where does the path /user/<RollNo> physically live?', bold=True, after=2)",
 "para('How many blocks at 128 MB and 64 MB?', bold=True, after=2)":
 "para('Question: How many blocks did a 300 MB file produce at 128 MB and at 64 MB? Show the arithmetic.', bold=True, after=2)",
 "para('NameNode versus DataNode?', bold=True, after=2)":
 "para('Question: What is stored on the NameNode and what is stored on the DataNode?', bold=True, after=2)",
 "para('Why large blocks?', bold=True, after=2)":
 "para('Question: Why does HDFS use large blocks compared with a normal Linux file system?', bold=True, after=2)",
 "para('Why can -moveFromLocal be dangerous?', bold=True, after=2)":
 "para('Question: Why can -moveFromLocal be dangerous?', bold=True, after=2)",
 "para('Difference between -cat, -tail and -text', bold=True, after=2)":
 "para('Question: What is the difference between -cat, -tail and -text?', bold=True, after=2)",
 "para('What happens when a space quota breaks mid-upload?', bold=True, after=2)":
 "para('Question: What happens when you break a space quota halfway through an upload?', bold=True, after=2)",
 "para('What does the - after -put mean?', bold=True, after=2)":
 "para('Question: What does the - after -put mean?', bold=True, after=2)",
 "para('Why does -cat show garbage for gzip but -text does not?', bold=True, after=2)":
 "para('Question: Why does -cat show garbage for a gzip file but -text does not?', bold=True, after=2)",
 "para('What does distcp run under the hood?', bold=True, after=2)":
 "para('Question: What does distcp run under the hood, and why is it faster than -cp for large data?', bold=True, after=2)",
 "para('Mapper and Reducer for \"big data big ideas\"', bold=True, after=2)":
 "para('Question: Describe in one line what the Mapper and the Reducer of WordCount emit for the line big data big ideas.', bold=True, after=2)",
 "para('Why do Map output records differ from Reduce output records?', bold=True, after=2)":
 "para('Question: Why did the Map output records counter differ from Reduce output records?', bold=True, after=2)",
 "para('What does the Combiner do?', bold=True, after=2)":
 "para('Question: What does the Combiner do and is it used in the example jar?', bold=True, after=2)",
 "para('Why sort by key between mapper and reducer?', bold=True, after=2)":
 "para('Question: Why must the data between mapper and reducer be sorted by key?', bold=True, after=2)",
 "para('Default retries and the controlling property', bold=True, after=2)":
 "para('Question: How many times does Hadoop retry a failed task by default, and which property controls it?', bold=True, after=2)",
 "para('Streaming versus Java MapReduce', bold=True, after=2)":
 "para('Question: What are the pros and cons of Streaming compared with a Java MapReduce program?', bold=True, after=2)",
 "para('Was Hadoop faster than awk for 20 MB?', bold=True, after=2)":
 "para('Question: Was Hadoop faster than awk for 20 MB? Explain the result using job start-up cost and parallelism.', bold=True, after=2)",
 "para('When would the answer change?', bold=True, after=2)":
 "para('Question: At what data size or condition would the answer change? Name two reasons that a single machine fails (memory, disk, time).', bold=True, after=2)",
 "para('How many map tasks and how is that decided?', bold=True, after=2)":
 "para('Question: How many map tasks ran for your file and how is that number decided?', bold=True, after=2)",
}
count = 0
for old, new in repl.items():
    if old not in s:
        print('NOT FOUND:', old[:70])
    else:
        s = s.replace(old, new, 1)
        count += 1
p.write_text(s)
print('patched', count, 'question headings')
