# MDS571A Big Data Analytics — Praveen Kumar (25122016)

Hadoop lab submission for assignments 1–10: setup, HDFS, MapReduce, Streaming and a large-file comparison. Each assignment is its own Word document in [`submission/`](submission).

<div align="center">
  <img src="assets/premium_loop.gif" alt="Data flow across storage and compute nodes" width="900">
</div>

## The ten documents

The brief asks for one Word file per assignment, named `MDS571A_A<no>_<RollNo>_<Name>.docx`.

| No. | Unit | Topic | Document |
| --- | --- | --- | --- |
| 1 | 1 | Linux command-line toolkit for big data | [`MDS571A_A1_25122016_Praveen_Kumar.docx`](submission/MDS571A_A1_25122016_Praveen_Kumar.docx) |
| 2 | 1 | Installing and configuring Hadoop | [`MDS571A_A2_25122016_Praveen_Kumar.docx`](submission/MDS571A_A2_25122016_Praveen_Kumar.docx) |
| 3 | 1 | Identifying data characteristics | [`MDS571A_A3_25122016_Praveen_Kumar.docx`](submission/MDS571A_A3_25122016_Praveen_Kumar.docx) |
| 4 | 2 | HDFS shell commands | [`MDS571A_A4_25122016_Praveen_Kumar.docx`](submission/MDS571A_A4_25122016_Praveen_Kumar.docx) |
| 5 | 2 | Blocks, replication, NameNode and DataNode | [`MDS571A_A5_25122016_Praveen_Kumar.docx`](submission/MDS571A_A5_25122016_Praveen_Kumar.docx) |
| 6 | 2 | Moving local files into and out of HDFS | [`MDS571A_A6_25122016_Praveen_Kumar.docx`](submission/MDS571A_A6_25122016_Praveen_Kumar.docx) |
| 7 | 2 | Data streams, file types, distcp and YARN | [`MDS571A_A7_25122016_Praveen_Kumar.docx`](submission/MDS571A_A7_25122016_Praveen_Kumar.docx) |
| 8 | 3 | MapReduce WordCount, example and Java | [`MDS571A_A8_25122016_Praveen_Kumar.docx`](submission/MDS571A_A8_25122016_Praveen_Kumar.docx) |
| 9 | 3 | Streaming, testing and failure handling | [`MDS571A_A9_25122016_Praveen_Kumar.docx`](submission/MDS571A_A9_25122016_Praveen_Kumar.docx) |
| 10 | 3 | Large dataset analysis, Linux versus Hadoop | [`MDS571A_A10_25122016_Praveen_Kumar.docx`](submission/MDS571A_A10_25122016_Praveen_Kumar.docx) |

## Visuals

<div align="center">
  <img src="assets/premium_hero.png" alt="Abstract diagram of connected data nodes" width="900">
</div>

<table>
  <tr>
    <td><img src="assets/premium_blocks.png" alt="Blocks spread across storage nodes" width="430"></td>
    <td><img src="assets/premium_mapreduce.png" alt="Many records feeding one job and fanning out to grouped results" width="430"></td>
  </tr>
</table>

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

The Hadoop web screens are at `http://localhost:9870` for HDFS and `http://localhost:8088` for YARN. I captured both of those for the documents.

<div align="center">
  <img src="assets/premium_banner.png" alt="Abstract data flow banner" width="900">
</div>

## What data I worked with

I did not use one single dataset for everything. Each assignment used the kind of data that made sense for what it was asking:

- **Assignments 1 and 3:** the Linux commands ran on small sample files I made in `/root/bda/a1/` and `/root/bda/a3/`.
- **Assignment 4:** `sales.csv` and `events.json`, two small files I uploaded to HDFS, then downloaded again to check they matched.
- **Assignment 5:** a 300 MB file I filled with random bytes (`big300.bin`). This was for looking at blocks and replication.
- **Assignment 6:** a mix of files — `sales.csv`, a short note, a log, and a 50 MB binary. I used these to try out quotas, moving files, and permissions. The quota test writes more than 500 MB into a folder that only allows 500 MB, so it fails on purpose.
- **Assignment 7:** a sequence of 100,000 numbers plus the same data gzipped and bzip2'd, so the three file types could be compared, then copied with HDFS's own distcp tool.
- **Assignment 8:** three small text files called `one.txt`, `two.txt`, and `three.txt`. Each has 180 lines and about 300 words, so 540 lines and roughly 900 words in total. They repeat the phrase "big data with hadoop and mapreduce" with a lesson number, which makes the word counts easy to check by hand. The standard word count produced 7,020 map output records and 68 reduce outputs.
- **Assignment 9:** the same 540-line input, used with Hadoop Streaming in Python, including a mapper that fails on purpose and a custom counter.
- **Assignment 10:** `transactions.csv` with 1,000,000 rows (about 21 MB). I ran a revenue job on it and compared the result with a plain `awk` command. Both gave the same answer; Hadoop took 15.757 seconds and `awk` took 0.110 seconds. The point was to see how they compare on this size of file.

## Running the assignments

Every assignment is a shell script in `src/`. They are numbered from `a1_linux_toolkit.sh` to `a10_large_dataset.sh`. The MapReduce and Streaming code is in `src/WordCount.java`, `src/WordCountModified.java`, `src/mapper.py`, and `src/reducer.py`.

The commands I ran for each assignment are in the log files in `logs/`. The screen captures in `screenshots/` show the terminal and the Hadoop web screens while the work was happening.

The ten documents are generated from those same logs and figures by `src/build_all.py`, `src/docbase.py`, `src/docs.py`, `src/figures.py` and `src/shot.py`.

## What is in this folder

| File or folder | What it is |
| --- | --- |
| `submission/` | The ten assignment documents, named `MDS571A_A<no>_25122016_Praveen_Kumar.docx` |
| `README.md` | This file |
| `docker/` | The Dockerfile and Hadoop settings files |
| `src/` | The scripts, Java/Python code, and the document builders |
| `logs/` | The saved terminal output from the real runs |
| `screenshots/` | Screen captures of the commands, output, and Hadoop web pages |
| `assets/` | The cover band and the abstract visuals used in this README and on the cover of each document |

`MDS571A_Submission_25122016.xlsx` is kept on my own computer only. The class representative is sharing the submission sheet, so I am not putting a copy here.

## Results worth mentioning

- A 300 MB file became 3 blocks at the default 128 MB block size and 5 blocks at 64 MB. The arithmetic and the `fsck` output agree in both cases.
- Asking for two replicas on a one-node cluster left every block under-replicated, which is the correct answer when there is only one DataNode.
- The 500 MB quota stopped the write when the folder reached 512.06 MB.
- Distcp copied the test data and the two copies matched.
- Streaming worked with a Python mapper and reducer, and the failing mapper showed up in YARN as a failed application.
- On the one-million-row file, Hadoop and `awk` produced the same answer.

The examples in `logs/` and `screenshots/` are from the runs on 28–30 November 2026.
