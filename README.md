# MDS571A Big Data Analytics — Praveen Kumar (25122016)

Hadoop lab submission for assignments 1–10: setup, HDFS, MapReduce, Streaming and a large-file comparison. The full write-up is in `MDS571A_Assignment_Solution.docx`.

<div align="center">
  <img src="assets/hadoop-cluster.gif" alt="Animated Hadoop cluster diagram">
</div>

## What I used

I used Docker to build an Ubuntu 22.04 machine with Java 8 and Hadoop 3.3.6. Hadoop runs in pseudo-distributed mode, which means one computer acts as both the storage node and the compute node. All the setup files are in `docker/`.

To start it again:

```bash
docker build -t mds571a-hadoop:3.3.6 docker/
docker run -it --name mds571a-lab \
  -p 9870:9870 -p 8088:8088 -p 19888:19888 \
  --hostname ubuntu-hadoop mds571a-hadoop:3.3.6 bash
```

Inside the container, format HDFS once and start the services:

```bash
hdfs namenode -format
start-dfs.sh
start-yarn.sh
mr-jobhistory-daemon.sh start historyserver
```

The Hadoop web screens are at `http://localhost:9870` for HDFS and `http://localhost:8088` for YARN. I captured both of those for the report.

![Lab illustration](assets/readme_banner_crop.png)

## What data I worked with

I did not use one single dataset for everything. Each assignment used the kind of data that made sense for what it was asking:

- **Assignments 1 and 3:** the Linux commands ran on small sample files I made in `/root/bda/a1/` and `/root/bda/a3/`.
- **Assignment 4:** `sales.csv` and `events.json`, two small files I uploaded to HDFS, then downloaded again to check they matched.
- **Assignment 5:** a 128 MB file I filled with `/dev/zero` (`bs64.bin`). This was for looking at blocks and replication.
- **Assignment 6:** a mix of files — `big300.bin` (300 MB), another 300 MB part, notes, an app, and `sales.csv`. I used these to try out quotas, moving files, and permissions. The quota test writes more than 500 MB into a folder that only allows 500 MB, so it fails on purpose.
- **Assignment 7:** an 8 MB file called `blob50.dat`, copied through HDFS's own distcp tool.
- **Assignment 8:** three small text files called `one.txt`, `two.txt`, and `three.txt`. Each has 180 lines and about 300 words, so 540 lines and roughly 900 words in total. They repeat the phrase "big data with hadoop and mapreduce" with a lesson number, which makes the word counts easy to check by hand. The standard word count produced 7,020 map output records and 68 reduce outputs. My changed version lowercased the words and produced 6,480 map outputs and 8 reduce outputs.
- **Assignment 9:** `transactions.csv`, a small file with 360 rows. I used it for Hadoop Streaming with Python, including a mapper that fails on purpose and a custom counter.
- **Assignment 10:** a bigger `transactions.csv` with 1,000,000 rows (about 21 MB). I ran a Hadoop word count on it and compared it with a plain `awk` command. Both gave the same result; Hadoop took 15.757 seconds and `awk` took 0.110 seconds. The point was to see how they compare on this size of file.

## Running the assignments

Every assignment is a shell script in `src/`. They are numbered from `a1_linux_toolkit.sh` to `a10_large_dataset.sh`. The MapReduce and Streaming code is in `src/WordCount.java`, `src/WordCountModified.java`, `src/mapper.py`, and `src/reducer.py`.

The commands I ran for each assignment are in the log files in `logs/`. The screen captures in `screenshots/` show the terminal and the Hadoop web screens while the work was happening.

## What is in this folder

| File or folder | What it is |
| --- | --- |
| `MDS571A_Assignment_Solution.docx` | The full report with all ten assignments, answers, code, output, and screen captures |
| `README.md` | This file |
| `docker/` | The Dockerfile and Hadoop settings files |
| `src/` | The scripts and Java/Python code for each assignment |
| `logs/` | The saved terminal output from the real runs |
| `screenshots/` | Screen captures of the commands, output, and Hadoop web pages |
| `assets/` | The cover image and the small drawings used in the report |

`MDS571A_Submission_25122016.xlsx` is kept on my own computer only. The class representative is sharing the submission sheet, so I am not putting a copy here.

## Results worth mentioning

- HDFS block size and replication showed a file as under-replicated when I asked for two copies on a single data node.
- The 500 MB quota stopped the job when the folder went over the limit (512.06 MB).
- Distcp copied the test file and the copies matched.
- Streaming worked with a Python mapper and reducer, and the failing mapper showed up in YARN as a failed application.
- On the one-million-row file, Hadoop and `awk` produced the same answer.

The examples in `logs/` and `screenshots/` are from the runs on 28 November 2026.
