#!/usr/bin/env python3
"""The ten assignment documents, one function per assignment."""
from __future__ import annotations

from docbase import (ACCENT, GREY, NAVY, ROLL, ROOT, SHOTS, SOFT, STUDENT,
                     answer, between, bullet, closing, code_block, cover, figure,
                     log, new_doc, para, table)


# ======================================================================
# 1  Linux command-line toolkit
# ======================================================================
def doc1(doc):
    cover(doc, 1, "Linux command-line toolkit for big data", "Unit 1 · CO1",
          "Get comfortable with the Linux commands that inspect and prepare a "
          "file before Hadoop ever sees it.",
          "uname, df, free, nproc, grep, cut, sort, uniq, awk, chmod, stat",
          "Six tasks, five figures, three answered questions")

    doc.add_heading("The short version", 2)
    para(doc, "I made a 1,000-row sales file and then used the ordinary Linux "
              "tools to answer questions about it: which rows belong to City3, "
              "which five amounts are the largest, how many customers are in "
              "each city, and what the whole file is worth. None of this needs "
              "Hadoop. That is the point of the assignment. These are the "
              "commands you run first, before you decide whether a file is "
              "worth loading into a cluster at all.")

    doc.add_heading("Task 1 — What machine am I on", 2)
    para(doc, "The first thing any lab should record is the environment, because "
              "a result means nothing without it. I ran the six checks in one go.")
    code_block(doc, "uname -a; lsb_release -a; df -h; free -m; nproc; java -version",
               "The commands:")
    figure(doc, "a1_f1_system.png",
           "Fig 1.1 — System checks. The kernel line shows Ubuntu 22.04 on aarch64, "
           "df reports 419 GB free, free shows 7.9 GB of RAM, nproc returns 10 "
           "cores, and java is OpenJDK 1.8.0_514.")

    doc.add_heading("Task 2 and 3 — Build the file, then look at it", 2)
    para(doc, "I wrote a header line and then appended 1,000 rows from a shell "
              "loop. The city column cycles through City0 to City9 and the amount "
              "is random, which makes the counting tasks later easy to check by "
              "eye.")
    code_block(doc, 'mkdir -p ~/bda/a1 && cd ~/bda/a1\n'
                    'echo "id,name,city,amount" > sales.csv\n'
                    'for i in $(seq 1 1000); do\n'
                    '  echo "$i,cust$i,City$((i%10)),$((RANDOM%5000))" >> sales.csv\n'
                    'done\n'
                    'pwd; ls -lh; head -5 sales.csv; tail -5 sales.csv\n'
                    'wc -l sales.csv; file sales.csv')
    figure(doc, "a1_f2_inspect.png",
           "Fig 1.2 — Navigation and inspection. pwd shows /root/bda/a1, wc -l "
           "reports 1,001 lines, and head and tail confirm the columns are "
           "id, name, city, amount.")

    doc.add_heading("Task 4 and 5 — Copy, move, and permissions", 2)
    para(doc, "I copied the file into a backup folder, renamed the copy, and "
              "deleted the folder with rm -r. Then I changed the permissions and "
              "looked at the result with ls -l and stat. The mode ended up as "
              "0740, which is what you get after chmod 640 followed by chmod u+x.")
    figure(doc, "a1_f4_perms.png",
           "Fig 1.3 — Permissions. ls -l shows -rwxr-----, and stat reads the "
           "mode back as 0740 with owner root and group root.")

    doc.add_heading("Task 6 — Four pipelines that do the real work", 2)
    para(doc, "Each pipeline answers one question. I ran them in sequence so the "
              "outputs sit next to each other in one screenshot.")
    table(doc, ["Pipeline", "Question it answers"], [
        ["grep City3 sales.csv", "Which rows are in City3?"],
        ["cut -d, -f3,4 sales.csv", "Give me just the city and amount columns."],
        ["sort -t, -k4 -nr | head -5", "Which five amounts are largest?"],
        ["cut -f3 | sort | uniq -c", "How many customers are in each city?"],
        ["awk -F, 'NR>1{s+=$4} END{print s}'", "What do all the amounts add up to?"],
    ], widths=[3.4, 3.1], font=9)
    figure(doc, "a1_f3_pipelines.png",
           "Fig 1.4 — All four pipelines plus the awk total. The per-city count "
           "returns exactly 100 for each of the ten cities, and the total is "
           "2,355,425.")
    figure(doc, "a1_f5_total.png",
           "Fig 1.5 — The total written as a chart. The awk sum is 2,355,425 across "
           "1,000 rows, which matches the number shown in the terminal pipeline above.")

    doc.add_heading("Task 7 and 8 — Save the output, watch the machine", 2)
    para(doc, "I sent the combined output into report.txt with a single > for the "
              "first write and >> for the closing line, then read it back with cat "
              "and less. For the process view I used ps -ef and a single "
              "batch-mode snapshot of top, because an interactive top cannot be "
              "captured in a screenshot.")
    code_block(doc, '{ echo "City3 rows:"; grep City3 sales.csv; ... } > report.txt\n'
                    'echo "End of report" >> report.txt\n'
                    'cat report.txt | head -20; less -F -X report.txt\n'
                    'ps -ef | head; top -b -n 1 | head -15')

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "Why is sort | uniq -c used instead of uniq -c alone?",
           "uniq only looks at lines that sit next to each other. The city column "
           "comes out of the file in a mixed order, so City3 appears here and "
           "there rather than in one block. If you run uniq -c on the raw column "
           "you get the same city counted several times. sort moves all the "
           "matching lines together first, and then uniq -c can count each city "
           "exactly once. The count of 100 per city in Fig 1.4 is the proof that "
           "the sort did its job.")
    answer(doc, "What does chmod 640 mean for owner, group and others?",
           "The three digits are three separate permissions. 6 is read plus write, "
           "and it belongs to the owner, which is root here. 4 is read only, and "
           "it belongs to the group, also root. 0 means no permission at all, and "
           "that applies to everyone else. After chmod u+x the owner gained "
           "execute, so the mode became 740, which is exactly what stat reports in "
           "Fig 1.3.")
    answer(doc, "Name two limits of single-machine Linux tools when the file grows to 5 TB.",
           "The first is time. One disk and one CPU have to read every byte, and "
           "sort has to write temporary files as it goes, so a 5 TB sort runs for "
           "many hours and needs free space roughly the size of the input. The "
           "second is memory. Commands like awk that keep a running table in RAM "
           "cannot hold five terabytes, so they either die or spill to disk and "
           "slow to a crawl. Hadoop splits the file into blocks and lets many "
           "machines work on their own piece at the same time, which is the whole "
           "reason it exists.")

    closing(doc, "This assignment is a single Word file with eight tasks and "
                 "three questions. The figures above are the evidence for each task.")


# ======================================================================
# 2  Installing and configuring Hadoop
# ======================================================================
def doc2(doc):
    cover(doc, 2, "Installing and configuring Hadoop", "Unit 1 · CO1, CO2",
          "Install Hadoop 3.x on Linux and bring HDFS and YARN up on one node in "
          "pseudo-distributed mode.",
          "tar, ssh-keygen, XML configuration files, hdfs namenode -format, "
          "start-dfs.sh, start-yarn.sh, jps",
          "Nine tasks, five figures, three answered questions")

    doc.add_heading("What pseudo-distributed means", 2)
    para(doc, "On a real cluster the NameNode and the DataNodes live on different "
              "machines. In pseudo-distributed mode they all run as separate Java "
              "processes on one machine. The processes are real, the configuration "
              "files are real, and the web pages are real. You simply do not need "
              "several computers to see how the pieces fit together. That is why "
              "this mode is used for teaching.")

    doc.add_heading("Task 1 — Java and the environment variables", 2)
    para(doc, "Hadoop needs JAVA_HOME set and it needs its own bin and sbin "
              "directories on the PATH. I put the exports in ~/.bashrc so every "
              "new shell picks them up.")
    code_block(doc, 'export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-arm64\n'
                    'export HADOOP_HOME=/opt/hadoop\n'
                    'export PATH=$PATH:$JAVA_HOME/bin:$HADOOP_HOME/bin:$HADOOP_HOME/sbin\n'
                    'source ~/.bashrc; echo $HADOOP_HOME')
    figure(doc, "a2_f1_env.png",
           "Fig 2.1 — Java and the environment. java -version reports OpenJDK "
           "1.8.0_514, JAVA_HOME points at the arm64 JDK, and the PATH listing "
           "shows /opt/hadoop/bin and /opt/hadoop/sbin are both present.")

    doc.add_heading("Task 2 — Installing Hadoop", 2)
    para(doc, "Hadoop 3.3.6 is unpacked under /opt/hadoop. The hadoop version "
              "command is the quickest proof that the binaries, the environment "
              "variables and the Java runtime all agree with each other.")
    code_block(doc, "tar -xzf hadoop-3.3.6.tar.gz -C /opt\n"
                    "ln -s /opt/hadoop-3.3.6 /opt/hadoop\n"
                    "hadoop version")
    para(doc, "The output names the exact Git revision the release was built from, "
              "which is how you know you are running a real Apache build and not "
              "some repackaged copy.")

    doc.add_heading("Task 3 — Passwordless SSH to localhost", 2)
    para(doc, "The start and stop scripts work by opening an SSH session to each "
              "host in the cluster, including localhost. If the login needs a "
              "password the scripts stop and wait for one, which breaks them. So "
              "the key has to be in authorized_keys with mode 600.")
    code_block(doc, 'ssh-keygen -t rsa -P ""\n'
                    'cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys\n'
                    'chmod 600 ~/.ssh/authorized_keys\n'
                    'ssh localhost')
    para(doc, "The key files exist with mode 600 and the ssh command returns "
              "without asking for a password.")

    doc.add_heading("Task 4 — The five configuration files", 2)
    para(doc, "These five files are where the whole cluster is defined. Each one "
              "sets a property name and a value. Getting a single tag wrong is the "
              "most common reason a first start fails, so it is worth reading them "
              "back with cat and checking them against the brief.")
    table(doc, ["File", "Property", "Value in this cluster"], [
        ["hadoop-env.sh", "JAVA_HOME", "/usr/lib/jvm/java-8-openjdk-arm64"],
        ["core-site.xml", "fs.defaultFS", "hdfs://localhost:9000"],
        ["hdfs-site.xml", "dfs.replication", "1"],
        ["mapred-site.xml", "mapreduce.framework.name", "yarn"],
        ["yarn-site.xml", "yarn.nodemanager.aux-services", "mapreduce_shuffle"],
    ], widths=[1.6, 2.4, 2.5], font=9)
    figure(doc, "a2_f2_configs.png",
           "Fig 2.2 — The properties read straight out of the configuration files. "
           "fs.defaultFS points at localhost port 9000, replication is 1 because "
           "there is only one DataNode, and MapReduce is told to run on YARN.")

    doc.add_heading("Task 5 — Format the NameNode, once", 2)
    para(doc, "Formatting writes the first fsimage and creates the cluster ID. It "
              "is a setup step, not a start-up step. The VERSION file in the name "
              "directory is the record that it happened.")
    code_block(doc, "hdfs namenode -format\n"
                    "cat /tmp/hadoop-root/dfs/name/current/VERSION")
    para(doc, "The VERSION file shows a namespaceID, a clusterID and "
              "layoutVersion=-66. Those values are what the DataNode checks when it "
              "registers.")

    doc.add_heading("Task 6, 7 and 9 — Start, check, then stop", 2)
    para(doc, "The two start scripts bring up HDFS and YARN in that order. jps is "
              "the check. You are looking for six names: NameNode, DataNode, "
              "SecondaryNameNode, ResourceManager, NodeManager and JobHistoryServer.")
    code_block(doc, "start-dfs.sh; start-yarn.sh\n"
                    "mr-jobhistory-daemon.sh start historyserver\n"
                    "jps")
    figure(doc, "a2_f3_daemons.png",
           "Fig 2.3 — jps after starting the cluster. All six processes are "
           "present, which is the check the brief asks for.")
    figure(doc, "a2_f4_daemons_diagram.png",
           "Fig 2.4 — The same six processes drawn as a simple map. HDFS is on the "
           "left, YARN is on the right, and the JobHistoryServer sits alongside them "
           "because it serves finished job records rather than live scheduling.")
    para(doc, "The NameNode web page is at http://localhost:9870 and the "
              "ResourceManager page is at http://localhost:8088. Both loaded and "
              "reported a healthy single-node cluster.")
    para(doc, "Stopping is the same two scripts in reverse order. After the stop, "
              "jps shows only the Jps process itself, which proves every daemon "
              "exited.")

    doc.add_heading("Task 8 — Smoke test", 2)
    code_block(doc, "hdfs dfs -mkdir -p /user/25122016\n"
                    "hdfs dfs -ls /")
    para(doc, "The listing shows the /user directory was created. If this command "
              "works, HDFS is genuinely accepting writes and not just running.")

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "What does each daemon in the jps output do?",
           "The NameNode holds the namespace: the directory tree, the permissions "
           "and the map from each file to its blocks. It never stores the file "
           "bytes themselves. The DataNode stores those blocks on local disk and "
           "sends heartbeats to the NameNode so it knows the node is alive. The "
           "SecondaryNameNode periodically merges the fsimage and the edits log "
           "into a fresh checkpoint, and it is not a standby that can take over. "
           "The ResourceManager accepts jobs and hands out containers, and the "
           "NodeManager runs those containers on the worker node and reports memory "
           "use back. The JobHistoryServer serves the details of jobs that have "
           "already finished.")
    answer(doc, "Why must hdfs namenode -format not be repeated on a cluster that "
                "already holds data?",
           "Formatting writes a brand new fsimage and, crucially, a new cluster ID. "
           "The DataNodes still hold blocks tagged with the old cluster ID, so "
           "after a reformat they refuse to register and the NameNode sees no "
           "storage at all. On a real cluster that means the filesystem will not "
           "mount and the data on it cannot be reached, even though the block files "
           "are still sitting on the disks. It is a one-time setup command.")
    answer(doc, "Which parts of the configuration change when moving from "
                "pseudo-distributed to a real multi-node cluster?",
           "fs.defaultFS stops pointing at localhost and names the real NameNode "
           "host. dfs.replication goes from 1 to 3, because a copy on one machine "
           "gives no protection at all. The worker file replaces localhost with the "
           "list of DataNode hosts. The NameNode, ResourceManager and the "
           "SecondaryNameNode move onto their own machines, and you add ZooKeeper "
           "plus a Standby NameNode if you want automatic failover. YARN also gets "
           "proper per-node memory and core limits instead of the single-machine "
           "defaults used here.")

    closing(doc, "The cluster is left stopped, as the checklist asks.")


# ======================================================================
# 3  Data characteristics
# ======================================================================
def doc3(doc):
    cover(doc, 3, "Identifying data characteristics", "Unit 1 · CO1",
          "Generate structured, semi-structured and unstructured data, then "
          "classify it by type, by the four Vs and by the kind of analytics it "
          "supports.",
          "awk, du, stat, md5sum, watch, wc",
          "Eight tasks, five figures, three answered questions")

    doc.add_heading("The three shapes of data", 2)
    para(doc, "A spreadsheet, a JSON event log and a page of prose are not the "
              "same kind of object, and they do not fail in the same way. This "
              "assignment makes one of each and then measures them so the "
              "differences are concrete rather than theoretical.")

    doc.add_heading("Task 1 and 2 — Make the files", 2)
    para(doc, "The CSV is the same sales file from Assignment 1: four named "
              "columns, one row per record. The JSON has keys but the set of keys "
              "can change from event to event, which is what makes it "
              "semi-structured. For the unstructured set I used two licence texts "
              "and the ls manual page.")
    code_block(doc, 'for i in $(seq 1 500); do\n'
                    '  echo "{\\"id\\":$i,\\"user\\":\\"u$((i%50))\\",'
                    '\\"event\\":\\"click\\",\\"ts\\":\\"$(date +%FT%T)\\"}" >> events.json\n'
                    'done\n'
                    'mkdir -p text_data\n'
                    'cp /usr/share/common-licenses/GPL-2 text_data/\n'
                    'zcat /usr/share/man/man1/ls.1.gz | col -b > text_data/ls_manual.txt')
    para(doc, "One note on the environment: this container does not ship "
              "/etc/services, so I used the GPL-2 and Apache-2.0 licence texts "
              "instead. They are the same kind of object, plain prose with no "
              "fields at all, so the comparison still works.")
    figure(doc, "a3_f1_generate.png",
           "Fig 3.1 — The CSV and the JSON event log. The CSV starts with a header "
           "row; the JSON records carry their field names inline on every line.")

    doc.add_heading("Task 3 — Collect metadata for all three", 2)
    para(doc, "For each file I recorded the size, the inode, the file type, the "
              "line, word and byte counts, and the md5 checksum. The checksum "
              "matters because it gives you a way to prove a file has not changed "
              "after a copy.")
    figure(doc, "a3_f2_metadata.png",
           "Fig 3.2 — Metadata for all three types. file reports \"CSV text\", "
           "\"JSON data\" and \"ASCII text\", and wc gives 1,001 lines for the CSV, "
           "500 for the JSON and 339 for the licence text.")

    doc.add_heading("Task 4 — Volume", 2)
    figure(doc, "a3_f5_volume_chart.png",
           "Fig 3.3 — Volume side by side. The CSV is 22,557 bytes, the JSON is "
           "33,292 bytes and the GPL-2 text is 18,092 bytes.")
    para(doc, "The arithmetic the brief asks for is simple but worth writing down. "
              "At 22,557 bytes per file, one terabyte would hold about 44.3 "
              "million copies of the CSV. That number is the reason single-machine "
              "tools stop being an option long before you actually reach a "
              "terabyte.")

    doc.add_heading("Task 5 — Velocity", 2)
    para(doc, "Velocity means data arriving over time rather than sitting still. I "
              "ran a loop that wrote one sensor line per second in the background "
              "and sampled the line count every ten seconds.")
    code_block(doc, '( for i in $(seq 1 30); do\n'
                    '    echo "$(date +%T),sensor$((RANDOM%5)),$((RANDOM%100))" >> stream.log\n'
                    '    sleep 1\n'
                    '  done ) &\n'
                    'watch -n 5 wc -l stream.log')
    figure(doc, "a3_f3_stream.png",
           "Fig 3.4 — Three refreshes of the stream file. The count climbs 10, 20, "
           "30 and the timestamps in the last two lines advance by one second each, "
           "which is the velocity made visible.")

    doc.add_heading("Task 7 — Veracity", 2)
    para(doc, "Veracity is about whether the data can be trusted. I broke ten rows "
              "in a copy of the CSV by leaving the amount empty or putting text in "
              "it, then asked awk to find them. The point is that the file still "
              "looks fine at a glance. Only a rule catches the bad rows.")
    code_block(doc, """awk -F, 'NR>1 && ($4=="" || $4 !~ /^[0-9]+$/) {print NR": "$0}' \\
  sales_dirty.csv | wc -l""")
    figure(doc, "a3_f4_veracity.png",
           "Fig 3.5 — Ten bad rows found. The output shows rows 2 to 11 alternating "
           "between an empty amount and the text abc, and the final count is 10.")

    doc.add_heading("Task 8 — The four kinds of analytics", 2)
    para(doc, "I used an online bookstore as the use case because it produces all "
              "four kinds of question naturally.")
    table(doc, ["Type", "Question", "Example from the bookstore"], [
        ["Descriptive", "What happened?",
         "Last month the shop took 42,000 orders and the average basket was ₹640."],
        ["Diagnostic", "Why did it happen?",
         "Orders fell on 12 June because the payment gateway was down for two hours."],
        ["Predictive", "What will happen?",
         "Based on the last three years, order volume should rise about 30% in "
         "November."],
        ["Prescriptive", "What should we do?",
         "Add two servers before November and pre-order stock for the top 20 titles."],
    ], widths=[1.15, 1.5, 3.85], font=9)

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "Which of your three datasets is hardest to store in a relational "
                "table, and why?",
           "The licence text is by far the hardest. The CSV maps straight onto four "
           "typed columns, and the JSON can be loaded into an events table with a "
           "handful of known keys. The prose has no fields at all. To put it in a "
           "relational table you would first have to invent a schema, probably "
           "splitting it into paragraphs or sentences, and then add a full-text "
           "index before a query could mean anything. The table would be holding "
           "shredded text rather than the document.")
    answer(doc, "How did Volume, Velocity, Variety and Veracity each show up in "
                "your experiment?",
           "Volume appeared as the measured byte counts and the 44 million files "
           "needed for a terabyte. Velocity appeared in stream.log, which grew by "
           "exactly one row per second while I watched. Variety is the three shapes "
           "sitting in the same folder, each needing different handling. Veracity "
           "appeared when ten rows had an unusable amount value and nothing about "
           "the file looked wrong until awk applied a rule.")
    answer(doc, "In five lines, compare Hadoop with an RDBMS for storing the "
                "events.json data.",
           "An RDBMS needs the columns declared up front, so a new key in an event "
           "means an ALTER TABLE. Hadoop stores the JSON lines as they arrive and "
           "lets the job reading them decide what they mean. A database is much "
           "faster when a query touches a few indexed rows. Hadoop is better when "
           "the job has to scan the whole event history every time. Transactions "
           "and foreign keys are strong in the database and mostly absent in Hadoop.")

    closing(doc, "The three source files, the dirty copy and the stream log are all "
                 "kept in ~/bda/a3 inside the container.")


# ======================================================================
# 4  HDFS shell commands
# ======================================================================
def doc4(doc):
    cover(doc, 4, "HDFS shell commands", "Unit 2 · CO2, CO3",
          "Use the HDFS file system shell for the everyday file operations you "
          "would otherwise do with cp, mv and ls.",
          "hdfs dfs with mkdir, put, cat, cp, mv, get, getmerge, appendToFile, "
          "du, count, stat, chmod, setrep, rm",
          "Twelve numbered tasks, five figures, three answered questions")

    doc.add_heading("Start the daemons first", 2)
    para(doc, "Every command in this assignment needs the cluster running. jps "
              "shows the NameNode, DataNode, SecondaryNameNode, ResourceManager, "
              "NodeManager and the MRAppMaster belonging to the job in flight. The "
              "roll number is in the path so this work can be told apart from any "
              "other student running the same lab.")

    doc.add_heading("Tasks 1 to 4 — Directories, upload, read, copy and move", 2)
    code_block(doc, 'hdfs dfs -mkdir -p /user/25122016/a4/{input,output,archive}\n'
                    'hdfs dfs -ls -R /user/25122016\n'
                    'hdfs dfs -put sales.csv /user/25122016/a4/input/\n'
                    'hdfs dfs -copyFromLocal events.json /user/25122016/a4/input/\n'
                    'hdfs dfs -cat ...; hdfs dfs -tail ...; hdfs dfs -cp ...; hdfs dfs -mv ...')
    figure(doc, "a4_f1_tree.png",
           "Fig 4.1 — The recursive listing of /user/25122016. The three "
           "subdirectories are there and the earlier assignments' outputs are "
           "visible in the same tree, which proves this is a live filesystem and "
           "not a fresh one.")
    figure(doc, "a4_f2_read.png",
           "Fig 4.2 — Reading with -cat, -tail and a piped head -5. The tail output "
           "shows the last block of rows including the row added later by "
           "appendToFile.")

    doc.add_heading("Task 5 — Download and prove nothing changed", 2)
    para(doc, "This is the step where most submissions get sloppy. The sales.csv in "
              "HDFS is not byte-identical to the local original any more, because "
              "task 7 appended a row to it. Comparing those two files and "
              "reporting a mismatch would be comparing the wrong pair. So I "
              "uploaded a clean file, downloaded it, and compared that pair "
              "instead. The two checksums match and cmp agrees.")
    figure(doc, "a4_f4_verify.png",
           "Fig 4.3 — The honest round trip. roundtrip.csv has the same md5 in both "
           "places and cmp reports the downloaded copy is identical. The appended "
           "file is shown separately rather than being passed off as unchanged.")
    figure(doc, "a4_f5_roundtrip.png",
           "Fig 4.4 — The three copies of one file: the local source with 1,001 "
           "lines, the HDFS copy at 1,004 lines after the append, and the clean "
           "downloaded copy which is identical to its source.")

    doc.add_heading("Tasks 6 to 8 — Merge, append, and read the metadata", 2)
    code_block(doc, 'hdfs dfs -getmerge /user/25122016/a4/input merged.txt\n'
                    'hdfs dfs -appendToFile extra.txt /user/25122016/a4/input/sales.csv\n'
                    'hdfs dfs -du -h /user/25122016/a4/input\n'
                    'hdfs dfs -df -h; hdfs dfs -count -q /user/25122016/a4/input\n'
                    'hdfs dfs -stat "%n %b %r %o" /user/25122016/a4/input/sales.csv\n'
                    'hdfs dfs -checksum /user/25122016/a4/input/sales.csv')
    figure(doc, "a4_f3_meta.png",
           "Fig 4.5 — Space and metadata. -du reports 65.0 K for the JSON and 22.1 K "
           "for the CSV, -df shows 416 GB available, -stat prints the name, block "
           "count, replication and block size, and -checksum returns the "
           "MD5-of-MD5 value.")

    doc.add_heading("Tasks 9 to 12 — Permissions, replication, trash and help", 2)
    para(doc, "chmod 750 on an HDFS path changes the namespace entry, not a file on "
              "a local disk. setrep asks for more copies. On a one-node cluster the "
              "NameNode will report the file as under-replicated forever, because "
              "there is nowhere else to put the second copy. That is the correct "
              "answer here, not an error.")
    code_block(doc, 'hdfs dfs -chmod 750 /user/25122016/a4/input\n'
                    'hdfs dfs -setrep -w 1 /user/25122016/a4/input/sales.csv\n'
                    'hdfs dfs -rm /user/25122016/a4/output/temp.txt\n'
                    'hdfs dfs -rm -skipTrash /user/25122016/a4/output/temp2.txt\n'
                    'hdfs dfs -ls /user/25122016/.Trash\n'
                    'hdfs dfs -help; hdfs dfs -usage ls')

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "Difference between -put, -copyFromLocal and -moveFromLocal.",
           "-put and -copyFromLocal do the same job: they copy a local file into "
           "HDFS and the local file stays where it is. They are effectively "
           "aliases. -moveFromLocal copies the file in and then deletes the local "
           "original, so after the command there is only one copy left and it is "
           "inside HDFS. The before and after listing in Assignment 6 shows this "
           "happening.")
    answer(doc, "What is the effect of -skipTrash? Is -rm recoverable?",
           "A normal -rm moves the file into /user/<name>/.Trash, so it can be "
           "restored until the trash is emptied. -skipTrash goes straight past "
           "that folder and deletes the entry at once. After -skipTrash there is "
           "nothing left to restore, so a plain -rm is recoverable and "
           "-rm -skipTrash is not.")
    answer(doc, "How is hdfs dfs -ls different from the Linux ls, and where does "
                "/user/<RollNo> physically live?",
           "The Linux ls reads directory entries on the local filesystem. hdfs dfs "
           "-ls asks the NameNode for entries in the HDFS namespace, which is a "
           "separate tree that only exists in the NameNode's memory and on-disk "
           "metadata. /user/25122016 is a path in that namespace. Physically its "
           "blocks are ordinary files under the DataNode directory, at "
           "/tmp/hadoop-root/dfs/data/current/.../finalized/subdir0/subdir0/blk_* "
           "in this container, which is exactly what Assignment 5 digs out with "
           "find.")

    closing(doc, "All twelve steps were run against the live cluster under "
                 "/user/25122016/a4.")


# ======================================================================
# 5  Blocks and replication
# ======================================================================
def doc5(doc):
    cover(doc, 5, "Inside HDFS: blocks, replication and the master–slave design",
          "Unit 2 · CO2",
          "Watch how HDFS splits a file into blocks, how the NameNode tracks "
          "them, and how the DataNode stores them on disk.",
          "dd, hdfs fsck, hdfs getconf, hdfs dfsadmin, find, tail",
          "Ten numbered tasks, five figures, three answered questions")

    doc.add_heading("The idea in one paragraph", 2)
    para(doc, "HDFS does not store a file as one piece. It cuts the file into fixed "
              "size blocks, gives every block an ID, and spreads the blocks across "
              "DataNodes. The NameNode keeps the map of which block belongs to "
              "which file and where the copies are. This assignment makes that "
              "visible by uploading the same 300 MB file twice with two different "
              "block sizes and comparing what fsck reports.")

    doc.add_heading("Tasks 1 and 2 — Make a big file and read the settings", 2)
    code_block(doc, "dd if=/dev/urandom of=big300.bin bs=1M count=300\n"
                    "ls -lh big300.bin\n"
                    "hdfs getconf -confKey dfs.blocksize\n"
                    "hdfs getconf -confKey dfs.replication\n"
                    "hdfs getconf -confKey fs.defaultFS\n"
                    "hdfs getconf -namenodes")
    figure(doc, "a5_f1_settings.png",
           "Fig 5.1 — The 300 MB file and the cluster settings. The block size is "
           "134,217,728 bytes (128 MB), replication is 1, the default filesystem is "
           "hdfs://localhost:9000, and the single NameNode is localhost.")

    doc.add_heading("Task 3 — Upload with the default block size", 2)
    code_block(doc, "hdfs dfs -mkdir -p /user/25122016/a5\n"
                    "hdfs dfs -put big300.bin /user/25122016/a5/default.bin\n"
                    "hdfs fsck /user/25122016/a5/default.bin -files -blocks -locations")
    figure(doc, "a5_f2_fsck.png",
           "Fig 5.2 — fsck for default.bin. It reports 3 blocks. The first two are "
           "134,217,728 bytes each and the last is 46,137,344 bytes, and every "
           "block shows a live replica on the one DataNode.")

    doc.add_heading("Task 4 — Upload again with 64 MB blocks", 2)
    para(doc, "This is the interesting comparison. The file has not changed at all. "
              "Only the block size passed on the command line changed, and the "
              "block count went from 3 to 5.")
    code_block(doc, "hdfs dfs -D dfs.blocksize=67108864 \\\n"
                    "  -put big300.bin /user/25122016/a5/bs64.bin\n"
                    "hdfs fsck /user/25122016/a5/bs64.bin -files -blocks")
    figure(doc, "a5_f5_block_math.png",
           "Fig 5.3 — The arithmetic behind the two counts. 300 MB is 314,572,800 "
           "bytes. At 128 MB that is two full blocks plus a 44 MB remainder, so 3. "
           "At 64 MB it is four full blocks plus the same remainder, so 5.")

    doc.add_heading("Task 5 — Ask for two copies on a one-node cluster", 2)
    code_block(doc, "hdfs dfs -setrep -w 2 /user/25122016/a5/bs64.bin\n"
                    "hdfs fsck /user/25122016/a5/bs64.bin -files -blocks")
    figure(doc, "a5_f3_replication.png",
           "Fig 5.4 — setrep 2 followed by fsck. Every one of the five blocks is "
           "reported as Under replicated, with the message that the target is 2 but "
           "only 1 live replica exists.")

    doc.add_heading("Tasks 6 to 8 — The cluster report, the real block files, the metadata", 2)
    code_block(doc, "hdfs dfsadmin -report\n"
                    "hdfs dfsadmin -safemode get\n"
                    "hdfs getconf -confKey dfs.datanode.data.dir\n"
                    'find /tmp/hadoop-root/dfs/data -name "blk_*" | head\n'
                    "ls -lh <two of the block files>\n"
                    "ls /tmp/hadoop-root/dfs/name/current")
    figure(doc, "a5_f4_disk.png",
           "Fig 5.5 — The block files on the real disk. find returns blk_* names "
           "under finalized/subdir0/subdir0, and ls -lh shows one at 44 MB and one "
           "at 64 MB, which matches the block sizes fsck reported.")

    doc.add_heading("Task 10 — The read and write path", 2)
    para(doc, "The diagram below uses the names and sizes that came out of this "
              "cluster, not generic labels. On the write path the client asks the "
              "NameNode for a target, then sends the bytes straight to the "
              "DataNode. On the read path the client asks for the block locations "
              "and then fetches each block from the DataNode that holds it. The "
              "NameNode handles metadata only in both directions.")
    para(doc, "Read path in five steps: the client opens the file through the "
              "DistributedFileSystem API; the NameNode returns the ordered list of "
              "blocks and the DataNode holding each one; the client connects to the "
              "nearest DataNode for the first block; bytes stream back and are "
              "verified against the checksum; the client repeats for the next "
              "block. Write path in five steps: the client asks the NameNode to "
              "create the file; the NameNode records the new entry and returns the "
              "pipeline of DataNodes; the client sends packets to the first "
              "DataNode, which forwards them down the pipeline; each DataNode "
              "writes the block and acknowledges; the NameNode finalises the file "
              "when the client calls close.")

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "How many blocks did a 300 MB file produce at 128 MB and at 64 MB? "
                "Show the arithmetic.",
           "300 MB is 300 × 1,024 × 1,024 = 314,572,800 bytes. At 128 MB, one "
           "block is 134,217,728 bytes, so 314,572,800 ÷ 134,217,728 = 2 with "
           "46,137,344 bytes left over, which needs a third block. That is 3 blocks. "
           "At 64 MB, one block is 67,108,864 bytes, so the division gives 4 with "
           "the same 46,137,344 remaining, which needs a fifth block. That is 5 "
           "blocks. fsck reported exactly 3 and 5, and the last block has the same "
           "size in both cases because the file did not change.")
    answer(doc, "What is stored on the NameNode and what is stored on the DataNode?",
           "The NameNode stores metadata: the directory tree, permissions, the map "
           "from each file to its list of blocks, and the locations of the replicas. "
           "It persists this as fsimage plus the edits log, which is what you see in "
           "the current directory. The DataNodes store the actual bytes, one file "
           "per block plus a small .meta file holding the checksums. DataNodes also "
           "send block reports and heartbeats so the NameNode knows what they hold "
           "and whether they are alive.")
    answer(doc, "Why does HDFS use large blocks compared with a normal Linux file "
                "system?",
           "A normal filesystem uses small blocks because files are small and "
           "random access matters, so a small block wastes less space at the end of "
           "each file. HDFS is built for streaming scans of very large files. With "
           "128 MB blocks, a 1 TB file produces about 8,000 block entries instead of "
           "millions, so the NameNode's memory goes much further and the client does "
           "far fewer network round trips. The cost is wasted space at the end of "
           "small files, which HDFS accepts because it is not designed for small "
           "files in the first place.")

    closing(doc, "The 300 MB test file is left in HDFS under /user/25122016/a5.")


# ======================================================================
# 6  Moving local files in and out
# ======================================================================
def doc6(doc):
    cover(doc, 6, "Moving local files into and out of HDFS", "Unit 2 · CO2, CO3",
          "Read and write local files with HDFS safely, and prove the data "
          "survived the trip.",
          "hdfs dfs -put, -copyFromLocal, -moveFromLocal, -get, -copyToLocal, "
          "md5sum, cmp, dfsadmin quotas, time",
          "Nine numbered tasks, five figures, three answered questions")

    doc.add_heading("Why this assignment is about trust", 2)
    para(doc, "Copying a file is easy. Proving the copy is correct is the part "
              "that matters, and it is the part people skip. Every step here ends "
              "with a check: an md5 before and after, a cmp, a checksum from HDFS, "
              "or a quota error that proves a limit is real.")

    doc.add_heading("Task 1 — Four files and their checksums", 2)
    para(doc, "I used four different shapes of file so the upload commands get "
              "tested on more than just text: the CSV from Assignment 1, a short "
              "text note, a 170 KB log, and a 50 MB binary made with dd.")
    figure(doc, "a6_f1_md5.png",
           "Fig 6.1 — The four files with their md5 values written down before any "
           "upload. These are the numbers every later check is compared against.")

    doc.add_heading("Task 2 — Three upload commands, one difference that matters", 2)
    para(doc, "-put and -copyFromLocal leave the local file alone. -moveFromLocal "
              "does not. I ran the move on a disposable file so the before and "
              "after listing would show the local copy actually disappearing.")
    code_block(doc, "hdfs dfs -put -f sales.csv /user/25122016/a6/\n"
                    "hdfs dfs -copyFromLocal -f app.log /user/25122016/a6/\n"
                    "hdfs dfs -moveFromLocal movedemo.txt /user/25122016/a6/")
    figure(doc, "a6_f4_move.png",
           "Fig 6.2 — moveFromLocal in detail. Before the command the file is on "
           "the local disk. After it, ls reports no such file, and hdfs dfs -ls "
           "shows the 45-byte file now lives in HDFS. That is the whole difference "
           "between move and copy.")

    doc.add_heading("Tasks 3 and 4 — Overwrite, the error, and a whole directory", 2)
    code_block(doc, "hdfs dfs -put -f sales.csv /user/25122016/a6/sales.csv   # works\n"
                    "hdfs dfs -put sales.csv /user/25122016/a6/sales.csv      # error\n"
                    "hdfs dfs -put -f /root/bda/a6/data /user/25122016/a6/")
    para(doc, "Without -f the command stops with \"File exists\". That is a safety "
              "feature, not a bug: an accidental re-run cannot silently destroy a "
              "file that is already there.")

    doc.add_heading("Task 5 — Download and compare", 2)
    figure(doc, "a6_f2_verify.png",
           "Fig 6.3 — The round trip verified. sales.csv has the same md5 before "
           "upload and after download, cmp reports the files are identical, and the "
           "log file checks out the same way. The checksums match the values "
           "recorded in Fig 6.1.")

    doc.add_heading("Task 7 — Time a transfer and read the HDFS checksum", 2)
    code_block(doc, "time hdfs dfs -put -f /root/bda/a6/blob50b.bin /user/25122016/a6/\n"
                    "hdfs dfs -checksum /user/25122016/a6/blob50b.bin")
    para(doc, "The 50 MB upload finished in 0.607 seconds of wall clock time. The "
              "checksum comes back in the HDFS format, which is an MD5 of the "
              "per-block MD5s rather than a plain MD5 of the file.")

    doc.add_heading("Task 8 — Quotas", 2)
    para(doc, "A name quota limits how many entries a directory can hold. A space "
              "quota limits how many bytes. I set both, filled the folder, then "
              "tried to push it past the limit on purpose.")
    code_block(doc, "hdfs dfsadmin -setQuota 10 /user/25122016/a6/quota\n"
                    "hdfs dfsadmin -setSpaceQuota 500m /user/25122016/a6/quota\n"
                    "hdfs dfs -count -q /user/25122016/a6/quota\n"
                    "hdfs dfs -put /root/bda/a6/blob600.bin /user/25122016/a6/quota/\n"
                    "hdfs dfsadmin -clrQuota /user/25122016/a6/quota\n"
                    "hdfs dfsadmin -clrSpaceQuota /user/25122016/a6/quota")
    figure(doc, "a6_f3_quota.png",
           "Fig 6.4 — The limits in force and the error they produced. -count -q "
           "shows a limit of 10 entries and 524,288,000 bytes, and the put of the "
           "600 MB file is refused.")
    figure(doc, "a6_f5_quota_chart.png",
           "Fig 6.5 — The same refusal drawn to scale. The folder had reached "
           "512.06 MB against a 500 MB limit when HDFS stopped the write.")

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "Why can -moveFromLocal be dangerous?",
           "It deletes the local file as part of the command. If the upload fails "
           "halfway, or the destination path is wrong, or you simply picked the "
           "wrong source file, the original is already gone and there is nothing to "
           "re-upload. Fig 6.2 shows the file leaving the local disk on a command "
           "that succeeded. On a command that failed you would have lost it for "
           "nothing. I only use it when the local copy is genuinely disposable.")
    answer(doc, "What is the difference between -cat, -tail and -text?",
           "-cat prints the whole file as raw bytes, whatever those bytes happen to "
           "be, so a compressed file comes out as noise. -tail prints only the last "
           "kilobyte, which is what you want for a log that is still growing. -text "
           "looks at the file and runs the matching codec first, so a gzip or bzip2 "
           "file prints as readable lines. Assignment 7 shows the garbage from -cat "
           "and the readable output from -text side by side.")
    answer(doc, "What happens when you break a space quota halfway through an upload?",
           "HDFS checks the quota when the file is closed, and it refuses the write "
           "if the result would go over the limit. The command fails with a message "
           "naming the quota and the space consumed, which here was 524,288,000 "
           "bytes allowed against 536,938,583 bytes used. The partially written "
           "data does not become a complete file, so the folder is left as it was "
           "before the attempt. Nothing is half-committed.")

    closing(doc, "Quotas were cleared after the test so the folder is usable again.")


# ======================================================================
# 7  Streams, file types, distcp and YARN
# ======================================================================
def doc7(doc):
    cover(doc, 7, "Data streams, file types, distcp and YARN", "Unit 2 · CO2, CO3",
          "Write streaming data straight into HDFS without a local file, compare "
          "file types, and copy data between locations.",
          "hdfs dfs -put -, -appendToFile, gzip, bzip2, xxd, hadoop distcp, yarn",
          "Eleven numbered tasks, five figures, three answered questions")

    doc.add_heading("The trick that makes this possible", 2)
    para(doc, "A single dash where a filename normally goes tells HDFS to read from "
              "standard input instead of from a file on disk. That one character is "
              "what lets a pipe write directly into HDFS, with no temporary file in "
              "between. A live feed, a generated sequence and the output of any "
              "Linux command all arrive the same way.")

    doc.add_heading("Tasks 1 to 3 — Three ways to feed the dash", 2)
    code_block(doc, 'echo "hello hdfs" | hdfs dfs -put - /user/25122016/a7/hello.txt\n'
                    'seq 1 100000 | hdfs dfs -put - /user/25122016/a7/numbers.txt\n'
                    "ps -ef | awk '{print $1}' | sort | uniq -c | \\\n"
                    "  hdfs dfs -put - /user/25122016/a7/proc_count.txt")
    figure(doc, "a7_f1_stdin.png",
           "Fig 7.1 — All three stdin uploads. The hello text reads back with -cat, "
           "the number file is 575.1 K and holds exactly 100,000 lines, and the "
           "process count file holds one line per user.")

    doc.add_heading("Tasks 4 and 5 — A live stream, then appended to", 2)
    code_block(doc, '( for i in $(seq 1 20); do\n'
                    '    echo "$(date +%T),sensor$((RANDOM%5)),$((RANDOM%100))"\n'
                    "    sleep 1\n"
                    '  done ) | hdfs dfs -put - /user/25122016/a7/stream1.csv\n'
                    '# then a second stream appended to the same file:\n'
                    '... | hdfs dfs -appendToFile - /user/25122016/a7/stream1.csv')
    figure(doc, "a7_f2_stream.png",
           "Fig 7.2 — The live stream. The first 20 sensor lines arrive over 20 "
           "seconds, the append takes the file to 30 lines, and -tail shows the new "
           "lines at the end of the same file.")

    doc.add_heading("Task 7 — Plain, gzip and bzip2 in HDFS", 2)
    para(doc, "This is the part that teaches the most. A compressed file is not a "
              "text file, and HDFS treats it accordingly.")
    figure(doc, "a7_f5_compression.png",
           "Fig 7.3 — The same 100,000 numbers in three formats. Plain is 575.1 KB, "
           "gzip is 210.1 KB and bzip2 is 121.1 KB, so bzip2 gets it down to about "
           "a fifth of the original.")
    figure(doc, "a7_f3_compress.png",
           "Fig 7.4 — Reading the compressed files. -text prints the numbers "
           "correctly, while -cat on the gzip file produces the hex dump starting "
           "1f8b 0800, which is the gzip magic number and not text at all.")

    doc.add_heading("Task 9 and 10 — distcp and YARN", 2)
    code_block(doc, "hadoop distcp /user/25122016/a7 /user/25122016/a7_copy\n"
                    "yarn node -list\n"
                    "yarn application -list\n"
                    "yarn application -list -appStates ALL")
    figure(doc, "a7_f4_yarn.png",
           "Fig 7.5 — YARN while distcp runs. One node is RUNNING with two "
           "containers, which is the distcp job taking its map slots, and the "
           "finished list shows the distcp application succeeded at 100%.")

    doc.add_heading("Task 11 — What HDFS and YARN fix", 2)
    para(doc, "A traditional large system has three problems that get worse "
              "together. Disk fills up and you cannot just buy another disk in the "
              "same machine cheaply. Reading everything takes time proportional to "
              "the size, and one machine cannot read faster than its own bus. And a "
              "single big server is a single point of failure no matter how much you "
              "spend on it. HDFS fixes the storage side by spreading blocks across "
              "commodity disks and keeping copies. YARN fixes the compute side by "
              "moving the work to whichever machines hold the data, instead of "
              "dragging the data to one machine.")

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "What does the - after -put mean?",
           "It means read from standard input instead of from a local file. HDFS "
           "reads whatever is being piped in and writes it as the named file, so no "
           "temporary file is needed on disk at any point. Without the dash the "
           "command expects a real path and refuses to start.")
    answer(doc, "Why does -cat show garbage for a gzip file but -text does not?",
           "A gzip file is compressed binary. -cat copies the bytes through "
           "unchanged, so the terminal receives bytes that are not characters and "
           "prints the hex pattern you see in Fig 7.4. -text inspects the file, "
           "recognises the gzip codec from the header, decompresses on the fly, and "
           "prints the original numbers. The file on disk is exactly the same in "
           "both cases. Only the reading command is different.")
    answer(doc, "What does distcp run under the hood, and why is it faster than -cp "
                "for large data?",
           "distcp is not a shell copy. It submits a MapReduce job. Each map task "
           "copies one part of the source in parallel with the others, and the job "
           "is tracked and retried by YARN like any other. -cp is a single client "
           "process walking the files one at a time, so its speed is capped by one "
           "machine. For a few large files across many nodes distcp can use the "
           "whole cluster, and a failed task is retried automatically instead of "
           "leaving you with a half-finished copy.")

    closing(doc, "The original and the distcp copy are both left in HDFS for "
                 "comparison.")


# ======================================================================
# 8  MapReduce WordCount
# ======================================================================
def doc8(doc):
    cover(doc, 8, "Running and writing MapReduce WordCount", "Unit 3 · CO3",
          "Run the sample WordCount job, understand what its counters mean, then "
          "compile and run a Java version of it with a change of my own.",
          "hadoop jar with the examples jar, javac, jar, yarn application",
          "Ten numbered tasks, five figures, three answered questions")

    doc.add_heading("What MapReduce actually does", 2)
    para(doc, "The mapper looks at one line at a time and emits a key with a value. "
              "For WordCount it emits the word and the number 1. Hadoop then sorts "
              "all those pairs by key and groups the ones with the same key "
              "together. The reducer receives one key with all of its values and "
              "adds them up. Nothing more complicated than that is happening, and "
              "the counters in the console tell you exactly how many records went "
              "through each stage.")

    doc.add_heading("Task 1 — Input", 2)
    para(doc, "I generated three text files of 60 lines each. Every line repeats "
              "the same sentence with a lesson number in it, which makes the "
              "expected word counts easy to work out by hand and therefore easy to "
              "check against the job output.")
    figure(doc, "a8_f1_input.png",
           "Fig 8.1 — The three input files. Each is 12,393 bytes and 180 lines, "
           "540 lines in total, and the first three lines of one.txt are shown with "
           "the repeated sentence pattern.")

    doc.add_heading("Tasks 2 to 4 — The built-in example", 2)
    code_block(doc, "hadoop jar $HADOOP_HOME/share/hadoop/mapreduce/"
                    "hadoop-mapreduce-examples-*.jar \\\n"
                    "  wordcount /user/25122016/a8/input /user/25122016/a8/out1")
    figure(doc, "a8_f2_results.png",
           "Fig 8.2 — The result. The output folder holds _SUCCESS and a single "
           "part-r-00000 file, and the sorted view shows data and big at 1,620 "
           "each, six words at 540 each, and the lesson numbers at 9 each.")

    doc.add_heading("Tasks 5 and 6 — The refusal, then two reducers", 2)
    para(doc, "Running the same command twice fails with \"Output directory "
              "already exists\". Hadoop refuses to overwrite because the output of "
              "a job is the only record of what that job produced. Deleting it "
              "automatically would mean a mis-typed command could destroy a "
              "completed result. You remove the directory yourself, deliberately.")
    para(doc, "With two reducers the output splits into two part files. The test "
              "that matters is whether any word appears in both, because that would "
              "mean the grouping was broken.")
    figure(doc, "a8_f4_2red.png",
           "Fig 8.3 — Two reducers. part-r-00000 and part-r-00001 are both present, "
           "holding 32 and 36 lines. The uniq -d check between them prints nothing, "
           "which proves every word lands in exactly one part file.")

    doc.add_heading("Task 7 — Check the answer without Hadoop", 2)
    code_block(doc, "cat input/*.txt | tr -s ' ' '\\n' | sort | uniq -c | sort -nr | head")
    para(doc, "A single Linux pipeline produces the same counts: 1,620, 1,620, then "
              "540 six times. That is the check that the job is correct, and it "
              "takes under a second on this size of input.")

    doc.add_heading("Tasks 8 and 9 — My own Java version, then changed", 2)
    code_block(doc, "javac -classpath $(hadoop classpath) -d classes WordCount.java\n"
                    "jar -cvf wc.jar -C classes/ .\n"
                    "hadoop jar wc.jar WordCount /user/25122016/a8/input "
                    "/user/25122016/a8/out2")
    figure(doc, "a8_f3_java.png",
           "Fig 8.4 — The compiled Java version running. It produces the same top "
           "words as the example jar, so the hand-written mapper and reducer agree "
           "with the reference implementation.")
    para(doc, "The change I made was to lowercase every token and drop anything "
              "shorter than three letters. That removes the lesson numbers entirely, "
              "because they are one or two characters long, and it merges words that "
              "differ only in case.")
    figure(doc, "a8_f5_counters.png",
           "Fig 8.5 — Why the two counters differ. The mapper emitted 7,020 "
           "word-value pairs, one per token, and the reducer produced 68 lines, one "
           "per distinct word. The gap is the grouping done during shuffle.")

    doc.add_heading("Task 10 — YARN", 2)
    para(doc, "The ResourceManager page at http://localhost:8088 lists the finished "
              "applications with their state and final state, and the details page "
              "for one application shows its tasks. yarn application -list "
              "-appStates FINISHED gives the same list from the terminal.")

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "What do the Mapper and the Reducer of WordCount emit for the line "
                "\"big data big ideas\"?",
           "The mapper emits four pairs: (big, 1), (data, 1), (big, 1), (ideas, 1). "
           "It does not combine anything, because it only sees one line at a time "
           "and has no idea what other lines contain. After the shuffle, the reducer "
           "for the key big receives the values [1, 1] and emits (big, 2). The "
           "reducers for data and ideas each receive a single value and emit (data, "
           "1) and (ideas, 1).")
    answer(doc, "Why did the Map output records counter differ from Reduce output "
                "records?",
           "The map counter counts every pair the mapper wrote, which is one per "
           "word occurrence, so 7,020 in this run. The reduce counter counts every "
           "pair the reducer wrote, which is one per distinct word, so 68. The "
           "difference is not lost data. It is the grouping: 7,020 individual "
           "occurrences were collapsed into 68 totals, and the sum of all 68 values "
           "still equals 7,020.")
    answer(doc, "What does the Combiner do and is it used in the example jar?",
           "A combiner is a reducer that runs on the map side after the mapper, "
           "before the data is sent across the network. It adds up the 1s for each "
           "word locally, so instead of shipping (big, 1) six hundred times from "
           "each map task it ships (big, 600) once. That cuts network traffic a "
           "great deal. It only works when the operation is both associative and "
           "commutative, which addition is. The example jar does use one, and I set "
           "it explicitly in my Java version with setCombinerClass.")

    closing(doc, "Input, out1, out2, out3 and the two-reducer output are all left "
                 "in HDFS.")


# ======================================================================
# 9  Streaming, testing, failures
# ======================================================================
def doc9(doc):
    cover(doc, 9, "MapReduce with Hadoop Streaming, testing and failure handling",
          "Unit 3 · CO3",
          "Write MapReduce in Python instead of Java, test it without a cluster, "
          "and see what happens when a job fails or is killed.",
          "python3 mapper and reducer, hadoop-streaming jar, diff, yarn logs, "
          "yarn application -kill",
          "Ten numbered tasks, five figures, three answered questions")

    doc.add_heading("Why test without a cluster first", 2)
    para(doc, "A Hadoop Streaming job is just a program that reads lines on stdin "
              "and writes lines on stdout. That means you can test it with an "
              "ordinary Unix pipe before Hadoop is involved at all. If the pipe "
              "produces the right answer, any later problem is a cluster problem "
              "and not a code problem. This is the single most useful habit in the "
              "whole unit.")

    doc.add_heading("Tasks 1 and 2 — Write it, then test it in a pipe", 2)
    code_block(doc, "#!/usr/bin/env python3\n"
                    "# mapper.py: one word per line, with a 1\n"
                    "import sys\n"
                    "for line in sys.stdin:\n"
                    "    for word in line.strip().split():\n"
                    '        sys.stdout.write(f"{word}\\t1\\n")')
    figure(doc, "a9_f6_pipeline.png",
           "Fig 9.1 — The three stages of the local test. The mapper emits one pair "
           "per word, the sort groups identical keys together, and the reducer sums "
           "each group into a single line.")
    figure(doc, "a9_f1_local.png",
           "Fig 9.2 — The same three stages as real output. The mapper alone gives "
           "big 1, data 1, big 1, ideas 1. After the sort the pairs are grouped. "
           "The final reducer output has one line per word, and the complete local "
           "run writes 68 lines.")

    doc.add_heading("Task 3 and 4 — Run it on Hadoop and compare", 2)
    code_block(doc, "hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/"
                    "hadoop-streaming-*.jar \\\n"
                    "  -input /user/25122016/a8/input -output /user/25122016/a9/out1 \\\n"
                    "  -mapper mapper.py -reducer reducer.py \\\n"
                    "  -file mapper.py -file reducer.py")
    para(doc, "The -file flags are what ship the scripts to whichever nodes run the "
              "tasks. Without them the task fails with \"command not found\", "
              "because the script only exists on the machine that submitted the "
              "job. The comparison against the local pipe is the real test, and diff "
              "reports the two files are identical.")

    doc.add_heading("Task 5 and 6 — Map-only, and shell-only", 2)
    figure(doc, "a9_f2_maponly.png",
           "Fig 9.3 — A map-only job with zero reducers. The output holds the raw "
           "mapper pairs with no summing at all, 7,020 of them, which is exactly "
           "what the mapper wrote. It shows what the shuffle and sort normally do "
           "for you.")
    para(doc, "The shell-only job uses /bin/cat as the mapper and /usr/bin/wc as "
              "the reducer. The output is wc's own format with the line, word and "
              "byte counts, which proves any program that reads stdin and writes "
              "stdout can be a mapper.")

    doc.add_heading("Task 7 and 8 — Force a failure, then find the cause", 2)
    para(doc, "I made a copy of the mapper with sys.exit(1) on its first line and "
              "ran it with mapreduce.map.maxattempts=2. The job retried each "
              "failing task and then gave up.")
    figure(doc, "a9_f3_fail.png",
           "Fig 9.4 — The failure. The task attempt dies with a BrokenPipe and a "
           "non-zero exit, Hadoop retries it, and the job ends with \"Streaming "
           "Command Failed!\" and an exit status of 1. Then yarn "
           "application -list shows the application with a final state of FAILED "
           "and the application ID to look up.")

    doc.add_heading("Task 9 — Kill a running job", 2)
    code_block(doc, "yarn application -list | grep RUNNING\n"
                    "yarn application -kill application_1796057234176_0009\n"
                    "yarn application -list -appStates KILLED")
    figure(doc, "a9_f5_kill.png",
           "Fig 9.5 — A job being killed. Before the kill the application is "
           "RUNNING at 5%. After it, the same application appears under KILLED at "
           "100%, and the partial output directory is left with only its _temporary "
           "folder, which is Hadoop's way of marking a result that was never "
           "finished.")

    doc.add_heading("Task 10 — Progress messages and a custom counter", 2)
    code_block(doc, 'sys.stderr.write("reporter:status:processing line\\n")\n'
                    'sys.stderr.write("reporter:counter:MyGroup,Lines,1\\n")')
    figure(doc, "a9_f4_counter.png",
           "Fig 9.6 — The custom counter. MyGroup:Lines reports 540, which is "
           "exactly the number of input lines, and Map input records also reads 540. "
           "The two agree, so the counter is counting what I meant it to count.")

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "Why must the data between mapper and reducer be sorted by key?",
           "The reducer is given one key at a time and must be able to finish that "
           "key's total before moving on. That is only possible if all the values "
           "for a key arrive together. Sorting is what puts them together. Without "
           "the sort the reducer would have to keep every key's running total in "
           "memory for the whole run, because a key could reappear much later, and "
           "on a real dataset that memory would run out. The sort is what makes the "
           "reducer's memory use depend on the number of keys rather than the number "
           "of records.")
    answer(doc, "How many times does Hadoop retry a failed task by default, and "
                "which property controls it?",
           "A map task is retried four times by default, so the original attempt "
           "plus four retries. The property is mapreduce.map.maxattempts. The "
           "reducer equivalent is mapreduce.reduce.maxattempts. In this test I set "
           "the map property to 2, so each failing task was tried twice before the "
           "job was marked failed, which is why the failure arrived quickly.")
    answer(doc, "What are the pros and cons of Streaming compared with a Java "
                "MapReduce program?",
           "The advantage is speed of writing. If you can read stdin and write "
           "stdout you can write a mapper, and you can test the whole thing with a "
           "pipe on your laptop before touching the cluster. Python has libraries "
           "for everything. The disadvantage is overhead: each task starts a "
           "separate process and pipes data through it, which is slower than a JVM "
           "method call. Java gets typed APIs, better performance and the ability to "
           "use advanced input formats, but the edit-compile-jar-run cycle is much "
           "slower to work in.")

    closing(doc, "The failing application and the killed one are both left in "
                 "YARN's history so the evidence can be re-checked.")


# ======================================================================
# 10  Large dataset: Linux vs Hadoop
# ======================================================================
def doc10(doc):
    cover(doc, 10, "Analysing a large dataset: Linux versus Hadoop", "Unit 3 · CO1, CO3",
          "Analyse a one-million-row dataset with MapReduce Streaming, then time "
          "the same question on one machine with awk and explain the difference.",
          "awk, hadoop-streaming, time, diff, hdfs fsck",
          "Nine numbered tasks, five figures, three answered questions")

    doc.add_heading("The question this assignment asks", 2)
    para(doc, "Everyone is told Hadoop is for big data. This assignment makes you "
              "measure it. On a 21 MB file, which one is faster: a one-line awk "
              "command or a full MapReduce job? The answer is not the one the "
              "marketing suggests, and understanding why is the actual lesson.")

    doc.add_heading("Task 1 — Generate the data", 2)
    code_block(doc, "awk 'BEGIN{srand(42); for(i=1;i<=1000000;i++)\n"
                    '  printf "%d,S%02d,P%03d,%d,%d\\n", i, int(rand()*20),\n'
                    '         int(rand()*100), 1+int(rand()*5), 10+int(rand()*990)}\' \\\n'
                    "  > transactions.csv")
    figure(doc, "a10_f1_dataset.png",
           "Fig 10.1 — The generated file. It is 21 MB with exactly 1,000,000 rows, "
           "and the first three rows show the five columns: txn_id, store, product, "
           "quantity and price.")

    doc.add_heading("Task 2 — Upload and look at the blocks", 2)
    figure(doc, "a10_f2_fsck.png",
           "Fig 10.2 — The uploaded file from fsck. 21,797,903 bytes in a single "
           "block, replicated once, status HEALTHY. Because the whole file fits "
           "inside one 128 MB block, MapReduce will create exactly one map task for "
           "it.")

    doc.add_heading("Tasks 3 and 4 — Revenue per store, tested locally then on Hadoop", 2)
    para(doc, "The mapper prints the store and the line total, quantity times "
              "price. The reducer adds those up per store. I tested it on the first "
              "1,000 rows before sending it to the cluster, which is the same habit "
              "as Assignment 9.")
    code_block(doc, "head -1000 transactions.csv | ./m1.py | sort | ./r1.py\n"
                    "time hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/"
                    "hadoop-streaming-*.jar \\\n"
                    "  -D mapreduce.job.reduces=2 -input .../a10/input \\\n"
                    "  -output .../a10/out_revenue \\\n"
                    "  -mapper m1.py -reducer r1.py -file m1.py -file r1.py")
    figure(doc, "a10_f3_revenue.png",
           "Fig 10.3 — The Hadoop revenue job. It read 1,000,000 records, wrote "
           "1,000,000 mapper outputs and produced 20 reducer lines, one per store, "
           "in 15.757 seconds of wall clock time. The store totals are all in the "
           "75 to 76 million range, which makes sense because the synthetic data "
           "spreads sales evenly across the 20 stores.")

    doc.add_heading("Tasks 5 and 6 — Top products and a data-quality check", 2)
    para(doc, "The second job totals quantity per product and then sorts the result "
              "in Linux rather than in a second MapReduce stage, because a final "
              "sort of 100 rows is not worth another job. The third job is map-only "
              "and reports rows where the quantity is outside 1 to 5 or the price is "
              "below 10. On the clean file it finds nothing, which is the correct "
              "answer. Five deliberately bad rows added to a copy are all found.")

    doc.add_heading("Task 7 — The same question on one machine", 2)
    code_block(doc, "time awk -F, '{s[$2]+=$4*$5} END{for(k in s) print k\"\\t\"s[k]}' \\\n"
                    "  transactions.csv | sort > local_out.txt\n"
                    "diff <(sort local_out.txt) <(hdfs dfs -cat .../part-* | sort)")
    figure(doc, "a10_f4_timing.png",
           "Fig 10.4 — The Linux timing and the comparison. awk finished in 0.110 "
           "seconds, produced the same 20 store totals, and diff reports the two "
           "results are identical. The Hadoop run took 15.757 seconds.")
    figure(doc, "a10_f5_timing.png",
           "Fig 10.5 — The two timings drawn to scale. On a 21 MB input, awk is "
           "about 143 times faster than the MapReduce job.")

    doc.add_heading("Task 8 — The comparison", 2)
    table(doc, ["Measure", "Linux awk", "Hadoop Streaming"], [
        ["Input size", "21 MB", "21 MB"],
        ["Rows", "1,000,000", "1,000,000"],
        ["Wall clock time", "0.110 s", "15.757 s"],
        ["Map tasks", "not applicable", "1"],
        ["Reduce tasks", "not applicable", "2"],
        ["Output", "20 store totals", "20 store totals"],
        ["Results match", "yes", "yes, diff identical"],
    ], widths=[1.6, 2.2, 2.7], font=9)

    doc.add_heading("Answers to the questions", 1)
    answer(doc, "Was Hadoop faster than awk for 20 MB? Explain the result using "
                "job start-up cost and parallelism.",
           "No, and it was not close. awk took 0.110 seconds and Hadoop took 15.757 "
           "seconds, so Hadoop was about 143 times slower. Two things explain it. "
           "First, start-up: Hadoop has to create an application master, request "
           "containers from the ResourceManager, start a JVM in each container, "
           "ship the Python scripts to the node and open the shuffle service, and "
           "all of that happens before a single row is processed. Second, "
           "parallelism: the whole 21 MB is one block, so there is exactly one map "
           "task and the cluster has nothing to parallelise. awk has no start-up "
           "cost and reads the file in one pass, so it wins by a wide margin on a "
           "file this size.")
    answer(doc, "At what data size or condition would the answer change? Name two "
                "reasons a single machine fails.",
           "The answer flips when the input is large enough that the scan time "
           "dominates the fixed start-up cost, and when there are enough blocks to "
           "spread across several DataNodes. A single machine fails first on memory, "
           "when the job has to hold state for every key. It fails second on disk, "
           "when the input and the intermediate data no longer fit alongside each "
           "other. Time is the third limit: if one CPU has to read ten terabytes, it "
           "takes days no matter how efficient the code is.")
    answer(doc, "How many map tasks ran for your file and how is that number decided?",
           "One map task ran. The file is 21,797,903 bytes and the default block "
           "size is 134,217,728 bytes, so HDFS stored it as a single block. "
           "MapReduce creates one map task per input split, and an input split "
           "normally matches one block. One block therefore means one split and one "
           "map task. With a smaller block size or a bigger file, the split count "
           "goes up and so does the parallelism.")

    closing(doc, "The dataset and both output files are kept in HDFS under "
                 "/user/25122016/a10.")
