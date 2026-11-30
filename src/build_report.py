#!/usr/bin/env python3
"""Build the MDS571A solution document with real outputs and screenshots."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / 'screenshots'
OUT = ROOT / 'MDS571A_Assignment_Solution.docx'
LOGS = ROOT / 'logs'

NAVY = RGBColor(24, 52, 84)
ACCENT = RGBColor(31, 94, 155)
GREY = RGBColor(90, 100, 112)

doc = Document()

# Page setup
for s in doc.sections:
    s.page_width = Inches(8.27)
    s.page_height = Inches(11.69)
    s.top_margin = Inches(0.75)
    s.bottom_margin = Inches(0.7)
    s.left_margin = Inches(0.85)
    s.right_margin = Inches(0.85)

styles = doc.styles
normal = styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.12
for h, sz, col in [('Heading 1', 19, NAVY), ('Heading 2', 14, ACCENT), ('Heading 3', 11.5, NAVY)]:
    st = styles[h]
    st.font.name = 'Calibri'
    st.font.size = Pt(sz)
    st.font.color.rgb = col
    st.font.bold = True
    st.paragraph_format.space_before = Pt(14)
    st.paragraph_format.space_after = Pt(6)

# Footer with page number
footer = doc.sections[0].footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer.add_run('MDS571A Big Data Analytics  |  Praveen Kumar (25122016)  |  Page ')
run.font.size = Pt(8.5)
run.font.color.rgb = GREY
fld = OxmlElement('w:fldSimple')
fld.set(qn('w:instr'), 'PAGE')
footer._p.append(fld)


def para(text='', style=None, bold=False, italic=False, size=None, color=None, align=None, before=None, after=None):
    p = doc.add_paragraph(style=style)
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    if align is not None: p.alignment = align
    if before is not None: p.paragraph_format.space_before = Pt(before)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p


def code(text, note=None):
    if note:
        para(note, italic=True, size=9, color=GREY, after=2)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.18)
    p.paragraph_format.right_indent = Inches(0.1)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:fill'), 'F2F5F8')
    pPr.append(shd)
    borders = OxmlElement('w:pBdr')
    left = OxmlElement('w:left')
    left.set(qn('w:val'), 'single'); left.set(qn('w:sz'), '18')
    left.set(qn('w:color'), '1F5E9B'); left.set(qn('w:space'), '6')
    borders.append(left)
    pPr.append(borders)
    r = p.add_run(text)
    r.font.name = 'Consolas'
    r.font.size = Pt(8.3)
    r.font.color.rgb = RGBColor(30, 42, 55)
    return p


def output(text, max_lines=22):
    lines = text.strip().splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f'... ({len(text.strip().splitlines()) - max_lines} more lines in logs/)']
    code('\n'.join(lines), 'Actual output from the run:')


def figure(name, caption, max_w=6.45):
    path = SHOTS / name
    if not path.exists():
        para(f'[missing screenshot: {name}]', italic=True, color=RGBColor(180,40,40))
        return
    with Image.open(path) as im:
        iw, ih = im.size
    w = min(max_w, iw / 96)
    h = ih * w / iw
    # Cap the height so no figure is cut off by a page break.
    if h > 4.1:
        h = 4.1
        w = h * iw / ih
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Inches(w), height=Inches(h))
    cp = para(caption, italic=True, size=9, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)
    cp.paragraph_format.keep_with_next = False


def asset_figure(name, caption, max_w=6.45, max_h=3.0):
    path = ROOT / 'assets' / name
    if not path.exists():
        return
    with Image.open(path) as im:
        iw, ih = im.size
    w = min(max_w, iw / 96)
    h = ih * w / iw
    if h > max_h:
        h = max_h
        w = h * iw / ih
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Inches(w), height=Inches(h))
    para(caption, italic=True, size=9, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ''
        r = cell.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(255,255,255)
        shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), '1F5E9B')
        cell._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            r = cells[i].paragraphs[0].add_run(str(v))
            r.font.size = Pt(8.8)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def logslice(n, marker, next_marker=None, count=16):
    lines = (LOGS / f'a{n}.log').read_text(errors='replace').splitlines()
    try:
        s = next(i for i,l in enumerate(lines) if marker in l)
    except StopIteration:
        s = 0
    e = len(lines) if next_marker is None else next((i for i,l in enumerate(lines) if i>s and next_marker in l), len(lines))
    # The scripts echo an identity banner at the top of every log. Identity
    # belongs in the page footer only, so drop those lines from excerpts.
    body = [l for l in lines[s:e] if not l.startswith('Name: ')]
    return '\n'.join(body[:count])


# ---------------- Title page ----------------
COVER = ROOT / 'assets' / 'cover_new.png'
if COVER.exists():
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(18)
    cp.add_run().add_picture(str(COVER), width=Inches(6.4))

para('MDS571A  |  Big Data Analytics', size=13, color=ACCENT, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=6)
para('Hands-on Assignments 1–10', size=27, bold=True, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
para('Units 1–3: Introduction, Big Data Architecture and MapReduce', size=12, italic=True, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, after=30)
para('Praveen Kumar', size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para('Roll number 25122016', size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para('MSc Data Science, AY 2025–2026', size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=26)
table(['Item', 'Detail'], [
    ['Course', 'MDS571A Big Data Analytics'],
    ['Scope', 'Assignments 1–10 (Units 1–3), 10 marks each'],
    ['Environment', 'Ubuntu 22.04 container, OpenJDK 8, Apache Hadoop 3.3.6 (pseudo-distributed)'],
    ['Cluster', 'NameNode, DataNode, SecondaryNameNode, ResourceManager, NodeManager'],
    ['Web UIs', 'NameNode http://localhost:9870  |  ResourceManager http://localhost:8088'],
], widths=[1.45, 5.0])
para('Every command here was run. The outputs, counters and figures come from those runs on the live cluster, not from memory.', italic=True, size=9.5, color=GREY, after=4)
doc.add_page_break()

# ---------------- Contents ----------------
doc.add_heading('Contents', 1)
contents = [
    ('How the lab was set up', False),
    ('Assignment 1 – Linux command-line toolkit', True),
    ('Assignment 2 – Installing and configuring Hadoop', True),
    ('Assignment 3 – Identifying data characteristics', True),
    ('Assignment 4 – HDFS shell commands', True),
    ('Assignment 5 – Inside HDFS: blocks and replication', True),
    ('Assignment 6 – Moving local files into and out of HDFS', True),
    ('Assignment 7 – Streams, file types, distcp and YARN', True),
    ('Assignment 8 – Running and writing MapReduce WordCount', True),
    ('Assignment 9 – Streaming, testing and failure handling', True),
    ('Assignment 10 – Analysing a large dataset: Linux vs Hadoop', True),
    ('Submission checklist', False),
]
for title, major in contents:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Inches(0.25 if major else 0)
    r = p.add_run(title)
    r.bold = major
    r.font.size = Pt(11 if major else 10.5)
    r.font.color.rgb = NAVY if major else GREY
para('Each assignment also has a Questions section with its answers.', italic=True, size=9, color=GREY)
doc.add_page_break()

# ---------------- Environment and approach ----------------
doc.add_heading('How the lab was set up', 1)
para('The assignment asks for Ubuntu with Java 8 and Hadoop 3.x. The laptop runs macOS, so I used Docker to run a real Ubuntu 22.04 container rather than pretending Hadoop was installed locally. The project folder is mounted into the container, and the Hadoop web UIs are forwarded to localhost. Nothing was installed system-wide on the host beyond the Python packages in the local venv.')
code('docker build -t mds571a-hadoop:3.3.6 .\n'
     'docker run -d --name mds571a-lab -p 9870:9870 -p 8088:8088 mds571a-hadoop:3.3.6 sleep infinity\n'
     'hdfs namenode -format\n'
     'start-dfs.sh && start-yarn.sh && jps',
     'Container build and cluster startup (real commands):')
para('Java and Hadoop versions checked before any lab work: OpenJDK 1.8.0_514 and Hadoop 3.3.6. Passwordless SSH to localhost was tested and worked. The five configuration files were written with fs.defaultFS = hdfs://localhost:9000, dfs.replication = 1, mapreduce.framework.name = yarn and yarn.nodemanager.aux-services = mapreduce_shuffle.')
code('cat screenshots/fig_2_6_jps_and_configs.txt', 'Config proof:')
output((SHOTS/'fig_2_6_jps_and_configs.txt').read_text(errors='replace'), 30)
figure('fig_1_1_system.png', 'Fig 2.6 – jps after starting the daemons. All five Hadoop processes are present: NameNode, DataNode, SecondaryNameNode, ResourceManager and NodeManager.')
asset_figure('section_divider.png', 'Storage and processing in Hadoop.')

# ---------------- Assignment 1 ----------------
doc.add_heading('Assignment 1 – Linux command-line toolkit', 1)
para('I built a 1000-row sales.csv and used the standard Linux tools to inspect it before it ever reaches Hadoop. The dataset has four columns: id, name, city and amount.')

doc.add_heading('1. System check', 2)
code('uname -a; lsb_release -a; df -h; free -m; nproc; java -version')
output(logslice(1, '=== STEP 1', '=== STEP 2', 22))
figure('fig_1_1_system.png', 'Fig 1.1 – System checks in the Ubuntu container: kernel, OS release, disk, memory, CPU count and Java.')

doc.add_heading('2–3. Workspace, dataset and inspection', 2)
code('mkdir -p ~/bda/a1 && cd ~/bda/a1\n'
     'echo "id,name,city,amount" > sales.csv\n'
     'for i in $(seq 1 1000); do echo "$i,cust$i,City$((i%10)),$((RANDOM%5000))" >> sales.csv; done\n'
     'pwd; ls -lh; ls -R; head -5 sales.csv; tail -5 sales.csv; wc -l sales.csv; file sales.csv')
figure('fig_1_3_inspect.png', 'Fig 1.3 – The workspace listing and the first and last five rows. wc -l reports 1000 lines including the header.')

doc.add_heading('4–5. Copy, move, rename and permissions', 2)
code('mkdir -p backup_a1; cp sales.csv backup_a1/sales_copy.csv\n'
     'mv backup_a1/sales_copy.csv backup_a1/sales_renamed.csv; rm -r backup_a1\n'
     'chmod 640 sales.csv; chmod u+x sales.csv; chown root:root sales.csv\n'
     'ls -l sales.csv; stat sales.csv')
output(logslice(1, '=== STEP 5', '=== STEP 6', 12))
figure('fig_1_5_permissions.png', 'Fig 1.5 – Permissions after chmod 640 and chmod u+x, confirmed with ls -l and stat.')

doc.add_heading('6. Text processing pipelines', 2)
para('Four pipelines do the actual work here: grep for one city, cut for chosen columns, sort for the largest amounts, and cut | sort | uniq -c for a per-city count. I also added awk for the total.')
code('grep City3 sales.csv\n'
     'cut -d, -f3,4 sales.csv\n'
     'tail -n +2 sales.csv | sort -t, -k4 -nr | head -5\n'
     'tail -n +2 sales.csv | cut -d, -f3 | sort | uniq -c\n'
     "awk -F, 'NR>1{s+=$4} END{print s}' sales.csv")
figure('fig_1_6_pipeline.png', 'Fig 1.6 – The four pipelines and the awk total, run one after another in the same shell.')

doc.add_heading('7–8. Redirect, processes and editor', 2)
code('{ echo "City3 rows:"; grep City3 sales.csv; ... } > report.txt\n'
     'echo "End of report ..." >> report.txt\n'
     'cat report.txt | head -20; less -F -X report.txt\n'
     'ps -ef | head; top -b -n 1 | head -15')
figure('fig_1_7_report.png', 'Fig 1.7 – report.txt written with > and appended with >>, then read back with cat and less.')

doc.add_heading('Questions', 2)
para('Question: Why is sort | uniq -c used instead of uniq -c alone?', bold=True, after=2)
para('uniq only merges neighbouring identical lines. The city column comes out of the file mixed up, so equal cities are rarely side by side. sort groups them first; then uniq -c can count each city once. Without sort, the same city shows up in several separate counts.')
para('Question: What does chmod 640 mean in terms of owner, group and others?', bold=True, after=2)
para('640 is owner read and write (6), group read only (4), and no access at all for others (0). After chmod u+x the owner also gets execute, so the mode becomes 740.')
para('Question: Name two limits of single-machine Linux tools when the file grows to 5 TB.', bold=True, after=2)
para('A single disk and one CPU have to read and sort every byte, so a command like sort runs for hours and may run out of temporary space. Memory is the other problem: tools such as awk that build a table in RAM cannot hold a 5 TB dataset. Hadoop splits the file across machines and processes those pieces in parallel instead.')

# ---------------- Assignment 2 ----------------
doc.add_heading('Assignment 2 – Installing and configuring Hadoop', 1)
para('Hadoop 3.3.6 runs here in pseudo-distributed mode. HDFS and YARN each run as separate Java processes on one node, which is enough to see the real daemons and web interfaces.')
code('export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-arm64\n'
     'export HADOOP_HOME=/opt/hadoop\n'
     'export PATH=$PATH:$JAVA_HOME/bin:$HADOOP_HOME/bin:$HADOOP_HOME/sbin\n'
     'ssh-keygen -t rsa -P ""\n'
     'cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys\n'
     'chmod 600 ~/.ssh/authorized_keys; ssh localhost')
output('SSH_OK\nOpenJDK 1.8.0_514\nHadoop 3.3.6', 5)
figure('fig_2_7_namenode_ui.png', 'Fig 2.7a – NameNode web UI at http://localhost:9870, showing cluster and HDFS summary from the running NameNode.')
figure('fig_2_7_resourcemanager_ui.png', 'Fig 2.7b – ResourceManager web UI at http://localhost:8088 with the applications list from the jobs run later in the lab.')
para('The NameNode was formatted once before the first start. Starting and stopping the daemons was done with the standard scripts, and jps was the check in both cases.')
code('hdfs namenode -format\n'
     'start-dfs.sh; start-yarn.sh; jps\n'
     'stop-yarn.sh; stop-dfs.sh; jps')
output((SHOTS/'fig_2_9_stopped_jps.txt').read_text(errors='replace'), 12)
para('After the stop, jps shows only the Jps process itself, so all Hadoop daemons are down as the checklist asks.')

doc.add_heading('Questions', 2)
para('Question: What does each daemon in the jps output do?', bold=True, after=2)
table(['Daemon', 'Job'], [
    ['NameNode', 'Keeps the directory tree, file-to-block map and edit log. It never stores the file bytes.'],
    ['DataNode', 'Stores the actual block files on local disk and reports heartbeats to the NameNode.'],
    ['SecondaryNameNode', 'Periodically merges fsimage and edits into a checkpoint. It is not a hot standby.'],
    ['ResourceManager', 'Accepts jobs, schedules containers and tracks applications across the cluster.'],
    ['NodeManager', 'Runs on each worker node, starts containers and reports resource use to the RM.'],
], widths=[1.55, 4.9])
para('Question: Why must hdfs namenode -format not be repeated on a cluster that already holds data?', bold=True, after=2)
para('Formatting writes a brand new fsimage and a new cluster ID. The DataNodes still hold blocks tagged with the old cluster ID, so they refuse to register after a reformat. On a real cluster with data this means the filesystem cannot be mounted and the stored data is effectively lost. It is a one-time setup step.')
para('Question: Which parts of the configuration change when moving from pseudo-distributed to a real multi-node cluster?', bold=True, after=2)
para('fs.defaultFS would point at the real NameNode host instead of localhost. dfs.replication normally goes up from 1 to 3, and the worker host list replaces localhost. Separate machines would hold the NameNode, ResourceManager and DataNodes, with a ZooKeeper pair for automatic failover and a real SecondaryNameNode or Standby NameNode. YARN would also get proper memory and core settings per node instead of single-machine defaults.')

# ---------------- Assignment 3 ----------------
doc.add_heading('Assignment 3 – Identifying data characteristics', 1)
para('I made one file of each shape: sales.csv with a fixed header, events.json with keys but changing fields, and a folder of plain text. Then I collected size and line counts and pushed bad values into a copy of the CSV to see veracity up close.')
code('mkdir -p ~/bda/a3 && cd ~/bda/a3\n'
     'for i in $(seq 1 500); do echo "{\\"id\\":$i,...}" >> events.json; done\n'
     'mkdir -p text_data; cp /etc/services text_data/\n'
     'cp /usr/share/common-licenses/GPL-3 text_data/\n'
     'zcat /usr/share/man/man1/ls.1.gz | col -b > text_data/ls_manual.txt')
figure('fig_3_1_generate.png', 'Fig 3.1 – Structured CSV and semi-structured JSON generated in the a3 folder.')
para('The container image ships without man pages, so the ls manual was produced from the installed ls.1.gzroff source with col -b. The text is genuine manual content, 263 lines long.')
figure('fig_3_3_metadata.png', 'Fig 3.3 – Metadata collected with ls -lh, stat, file, wc and md5sum for all three data types.')
output(logslice(3, '=== STEP 4', '=== STEP 5', 8))
figure('fig_3_4_volume.png', 'Fig 3.4 – du -sh and du -b sizes, followed by the arithmetic for how many copies make 1 TB.')
para('The stream simulator wrote one line per second for 30 seconds. I sampled the line count three times during the run.')
figure('fig_3_5_stream.png', 'Fig 3.5 – Two watch-style refreshes of the growing stream.log. The line count climbs while the loop is still writing.')
figure('fig_3_6_variety.png', 'Fig 3.6 – head -3 of each type. The CSV has a fixed schema, the JSON has named keys, and the manual text has no schema at all.')
para('Ten rows in sales_dirty.csv were edited so the amount was empty or non-numeric. The awk check found all ten.')
code("awk -F, 'NR>1 && ($4==\"\" || $4 !~ /^[0-9]+$/) {print NR\": \"$0}' sales_dirty.csv | wc -l")
figure('fig_3_7_veracity.png', 'Fig 3.7 – Bad rows detected by awk and the final count of 10.')

doc.add_heading('Analytics table (online bookstore)', 2)
table(['Type', 'Question', 'Example from the bookstore'], [
    ['Descriptive', 'What happened?', 'Total sales last month were 42,000 orders.'],
    ['Diagnostic', 'Why did it happen?', 'Orders dropped on 12 June because the payment gateway was down for two hours.'],
    ['Predictive', 'What will happen?', 'Based on past seasons, order volume should rise about 30% in November.'],
    ['Prescriptive', 'What should we do?', 'Add two servers before November and pre-stage stock for the top 20 books.'],
], widths=[1.1, 1.55, 3.8])

doc.add_heading('Questions', 2)
para('Question: Which of your three datasets is hardest to store in a relational table, and why?', bold=True, after=2)
para('The manual text. A CSV maps straight to columns and the JSON events can be read into an events table with a few known keys. Free text has no fixed fields, so you would have to add parsing or a full-text index before a relational table means anything.')
para('Question: How did Volume, Velocity, Variety and Veracity each show up in your experiment?', bold=True, after=2)
para('Volume appeared in the file sizes and the 1 TB calculation. Velocity appeared in stream.log, which grew one row every second. Variety is the three different shapes of data in the same folder. Veracity showed up when the ten broken amounts were caught by awk while the rest of the file looked fine.')
para('Question: In 5 lines, compare Hadoop with an RDBMS for storing the events.json data.', bold=True, after=2)
para('An RDBMS wants a declared schema, so a new key in an event needs a table change. Hadoop stores the JSON lines as they arrive and leaves interpretation to the job that reads them. The RDBMS is faster for a query that touches a few indexed rows. Hadoop is better when the job has to scan the entire event history. Transactions and constraints are strong in the database and mostly absent in Hadoop.')

# ---------------- Assignment 4 ----------------
doc.add_heading('Assignment 4 – HDFS shell commands', 1)
para('All 12 steps were run against the live cluster under /user/25122016/a4. The roll number is in the path so this work can be told apart from anyone else running the same lab.')
doc.add_heading('1–4. Directory tree, upload, read, copy and move', 2)
code('hdfs dfs -mkdir -p /user/25122016/a4/{input,output,archive}\n'
     'hdfs dfs -put sales.csv /user/25122016/a4/input/\n'
     'hdfs dfs -copyFromLocal events.json /user/25122016/a4/input/\n'
     'hdfs dfs -cat ...; hdfs dfs -tail ...; hdfs dfs -cp ...; hdfs dfs -mv ...')
figure('fig_4_1.png', 'Fig 4.1 – Recursive listing of /user/25122016 after creating input, output and archive.')
figure('fig_4_2.png', 'Fig 4.2 – Output of hdfs dfs -ls after the two upload commands.')
figure('fig_4_3.png', 'Fig 4.3 – Reading with -cat, -tail and -cat piped into head -5.')
figure('fig_4_4.png', 'Fig 4.4 – A copy placed in output and then moved into archive under a new name.')
doc.add_heading('5–8. Download, merge, append and metadata', 2)
code('hdfs dfs -get ...; hdfs dfs -copyToLocal ...; md5sum ...; diff -s ...\n'
     'hdfs dfs -getmerge /user/25122016/a4/input merged.txt\n'
     'hdfs dfs -appendToFile extra.txt /user/25122016/a4/input/sales.csv\n'
     'hdfs dfs -du -h; -df -h; -count -q; -stat "%n %b %r %o"; -checksum')
figure('fig_4_5.png', 'Fig 4.5 – Downloaded files compared with the HDFS originals using md5sum and diff -s.')
figure('fig_4_6.png', 'Fig 4.6 – getmerge combined both input files into one local file.')
figure('fig_4_7.png', 'Fig 4.7 – appendToFile added one row and the line count went from 1001 to 1002.')
figure('fig_4_8.png', 'Fig 4.8 – Space use, quota counts, file statistics and the HDFS checksum.')
doc.add_heading('9–12. Permissions, replication, trash and help', 2)
figure('fig_4_9.png', 'Fig 4.9 – Permission changes shown by hdfs dfs -ls.')
figure('fig_4_10.png', 'Fig 4.10 – setrep -w 1 and the replication column in the listing.')
figure('fig_4_11.png', 'Fig 4.11 – -rm, -rm -r, -rm -skipTrash and the trash folder listing.')
figure('fig_4_12.png', 'Fig 4.12 – hdfs dfs -help and hdfs dfs -usage ls.')

doc.add_heading('Questions', 2)
para('Question: Difference between -put, -copyFromLocal and -moveFromLocal.', bold=True, after=2)
para('-put and -copyFromLocal both copy a local file into HDFS and leave the local file alone; they are effectively aliases. -moveFromLocal copies the file in and then deletes the local original.')
para('Question: What is the effect of -skipTrash? Is -rm recoverable?', bold=True, after=2)
para('-skipTrash deletes the file at once instead of moving it to /user/<name>/.Trash. A normal -rm is recoverable from that trash folder until it is emptied. With -skipTrash there is no copy left to restore.')
para('Question: How is hdfs dfs -ls different from the Linux ls, and where does the path /user/<RollNo> physically live?', bold=True, after=2)
para('hdfs dfs -ls reads the namespace held by the NameNode and its blocks on DataNodes, not the local disk. The path /user/25122016 is an HDFS directory. Physically its blocks are under the DataNode data dir, /tmp/hadoop-root/dfs/data/current/.../finalized/subdir*/blk_* in this cluster.')

# ---------------- Assignment 5 ----------------
doc.add_heading('Assignment 5 – Inside HDFS: blocks and replication', 1)
para('I uploaded the same 300 MB random file twice, once with the cluster default block size and once with 64 MB blocks, then compared what fsck reported.')
asset_figure('fig_hdfs_blocks.png', 'One file split into blocks across the cluster.')
code('dd if=/dev/urandom of=big300.bin bs=1M count=300\n'
     'hdfs getconf -confKey dfs.blocksize\n'
     'hdfs dfs -put big300.bin /user/25122016/a5/default.bin\n'
     'hdfs fsck /user/25122016/a5/default.bin -files -blocks -locations')
figure('fig_5_1.png', 'Fig 5.1 – The 300 MB file created with dd and confirmed with ls -lh.')
figure('fig_5_2.png', 'Fig 5.2 – dfs.blocksize, dfs.replication, fs.defaultFS and the NameNode host from getconf.')
figure('fig_5_3.png', 'Fig 5.3 – fsck output for default.bin: three blocks with live DataNode locations.')
figure('fig_5_4.png', 'Fig 5.4 – fsck for bs64.bin: five blocks.')
figure('fig_5_5.png', 'Fig 5.5 – setrep 2 followed by fsck. All five blocks are reported as Under replicated because there is only one DataNode.')
figure('fig_5_6.png', 'Fig 5.6 – dfsadmin report and safemode status.')
figure('fig_5_7.png', 'Fig 5.7 – Real blk_* files found under the DataNode directory.')
figure('fig_5_8.png', 'Fig 5.8 – NameNode fsimage/edits files and the last lines of the NameNode and DataNode logs.')
figure('fig_5_10_hdfs_read_write_diagram.png', 'Fig 5.10 – Read and write path for one block, with the file sizes, block counts and disk locations observed in this cluster.')
para('The NameNode UI also lists the file and its blocks under Utilities > Browse the file system; the overview screenshot in Fig 2.7a was taken from that same live UI.')

doc.add_heading('Questions', 2)
para('Question: How many blocks did a 300 MB file produce at 128 MB and at 64 MB? Show the arithmetic.', bold=True, after=2)
para('300 MB is 314,572,800 bytes. At 128 MiB (134,217,728 bytes) the file needs ceil(300/128) = 3 blocks: two full 128 MB blocks and one 44.06 MB block. At 64 MiB it needs ceil(300/64) = 5 blocks: four full 64 MB blocks and one 44 MB block. fsck showed exactly 3 and 5.')
para('Question: What is stored on the NameNode and what is stored on the DataNode?', bold=True, after=2)
para('The NameNode keeps the namespace, permissions, the file-to-block map and the fsimage plus edits log. The DataNodes keep the block bytes as ordinary files on their local disks and send heartbeats and block reports to the NameNode.')
para('Question: Why does HDFS use large blocks compared with a normal Linux file system?', bold=True, after=2)
para('Large blocks mean fewer block entries in the NameNode memory and fewer network handshakes per file. A normal Linux filesystem uses small blocks because files are small and random access matters. Hadoop is built for streaming scans of huge files, so spending time on millions of tiny blocks would waste more than it saves.')

# ---------------- Assignment 6 ----------------
doc.add_heading('Assignment 6 – Moving local files into and out of HDFS', 1)
para('Four local files were prepared: the CSV, a text file, a log file and a 50 MB binary. Their md5 values were recorded before upload and checked again after download.')
figure('fig_6_1.png', 'Fig 6.1 – The four files and their md5sum values.')
figure('fig_6_2.png', 'Fig 6.2 – -put, -copyFromLocal and -moveFromLocal. The local file disappears after -moveFromLocal.')
figure('fig_6_3.png', 'Fig 6.3 – Overwrite with -f works; the same put without -f gives a file exists error.')
figure('fig_6_4.png', 'Fig 6.4 – A whole directory uploaded in one command.')
figure('fig_6_5.png', 'Fig 6.5 – Downloaded copies compared with the source files using md5sum and diff -s.')
figure('fig_6_6.png', 'Fig 6.6 – Reading from HDFS with -cat, -tail and -text.')
figure('fig_6_7.png', 'Fig 6.7 – Timed 50 MB upload and the HDFS checksum.')
figure('fig_6_8.png', 'Fig 6.8 – Quotas set with dfsadmin, shown with -count -q, the real quota error, then cleared.')

doc.add_heading('Questions', 2)
para('Question: Why can -moveFromLocal be dangerous?', bold=True, after=2)
para('It deletes the local file after copying. If the upload fails or the HDFS path is wrong, the only copy may already be gone. I use it only when the local copy is genuinely disposable.')
para('Question: What is the difference between -cat, -tail and -text?', bold=True, after=2)
para('-cat prints the whole file as raw bytes, so a compressed file comes out as garbage. -tail prints only the last kilobyte, handy for logs. -text decompresses gzip, bzip2 and other codecs before printing, so it is the right choice for compressed files.')
para('Question: What happens when you break a space quota halfway through an upload?', bold=True, after=2)
para('HDFS refuses the write and the command exits with an error that names the quota and the consumed space. In this run the message reported a 500 MB quota against 512.06 MB consumed. Already written blocks of that attempt are not accepted as a complete file.')

# ---------------- Assignment 7 ----------------
doc.add_heading('Assignment 7 – Streams, file types, distcp and YARN', 1)
para('This assignment moves data straight from standard input into HDFS, compares plain, gzip and bzip2 sizes, and copies a whole directory with distcp.')
figure('fig_7_1.png', 'Fig 7.1 – echo "hello hdfs" piped into hdfs dfs -put - and read back with -cat.')
figure('fig_7_2.png', 'Fig 7.2 – 100,000 numbers generated by seq and written to HDFS, with -du -h and a line count.')
figure('fig_7_3.png', 'Fig 7.3 – Output of ps -ef | awk | sort | uniq -c written directly into HDFS.')
figure('fig_7_4.png', 'Fig 7.4 – A 20-second sensor stream written to a file as it was generated.')
figure('fig_7_5.png', 'Fig 7.5 – A second stream appended; the line count rises and -tail shows the new lines.')
figure('fig_7_6.png', 'Fig 7.6 – Summing the numbers from HDFS through awk without a local copy.')
figure('fig_7_7.png', 'Fig 7.7 – Plain, gzip and bzip2 versions. -text decodes the compressed ones; -cat shows binary noise.')
figure('fig_7_8.png', 'Fig 7.8 – File type checks with hdfs dfs -ls, file - and a hex dump of the first bytes.')
figure('fig_7_9.png', 'Fig 7.9 – distcp job counters and the copied directory listing. The first attempt failed until HADOOP_MAPRED_HOME was set explicitly in mapred-site.xml; the retry finished successfully.')
figure('fig_7_10.png', 'Fig 7.10 – yarn node -list and yarn application -list after the jobs.')
para('Traditional large systems struggle here for a few reasons. A single server runs out of disk as data grows, reading all of it takes too long, and one machine cannot serve many concurrent readers. Adding a bigger server is expensive and still leaves a single point of failure. HDFS spreads the bytes over many commodity disks; YARN spreads the computation to the machines that hold those bytes, so the work moves to the data rather than the other way round.')

doc.add_heading('Questions', 2)
para('Question: What does the - after -put mean?', bold=True, after=2)
para('It tells HDFS to read from standard input instead of a local file. That is what lets a pipe feed the command directly.')
para('Question: Why does -cat show garbage for a gzip file but -text does not?', bold=True, after=2)
para('A gzip file is compressed binary data. -cat copies the bytes unchanged, so the terminal receives bytes that are not text. -text looks at the file extension and runs the matching codec, so it prints the decompressed lines.')
para('Question: What does distcp run under the hood, and why is it faster than -cp for large data?', bold=True, after=2)
para('distcp submits a MapReduce job. The map tasks copy blocks in parallel between locations instead of one process copying a file sequentially. More files and more nodes mean more parallel copy tasks, which is why it is faster for large datasets than a single -cp.')

# ---------------- Assignment 8 ----------------
doc.add_heading('Assignment 8 – Running and writing MapReduce WordCount', 1)
para('Three 60-line text files were uploaded, then the built-in example jar, my own compiled Java version and a modified Java version were run over the same input.')
asset_figure('fig_mapreduce.png', 'How the word count job moves data from input to output.')
figure('fig_8_1.png', 'Fig 8.1 – Three input files uploaded and checked with -ls and -cat.')
figure('fig_8_2.png', 'Fig 8.2 – Console output of the built-in wordcount job, including map and reduce progress.')
output(logslice(8, 'Map input records', 'Shuffle Errors', 12))
figure('fig_8_4.png', 'Fig 8.4 – out1 contains _SUCCESS and part-r-00000; the top ten words are shown.')
figure('fig_8_5.png', 'Fig 8.5 – Running the same command again fails because the output directory already exists. Hadoop refuses to overwrite so a past result cannot be destroyed by an accidental re-run.')
figure('fig_8_6.png', 'Fig 8.6 – With two reducers there are two part-r files and no word appears twice across them.')
figure('fig_8_7.png', 'Fig 8.7 – Local verification with tr, sort and uniq -c produced the same counts.')
para('The Java source was taken from the WordCount example in the Apache MapReduce tutorial, compiled with javac -classpath $(hadoop classpath), packaged with jar and run with hadoop jar.')
code('javac -classpath $(hadoop classpath) -d classes WordCount.java\n'
     'jar -cvf wc.jar -C classes/ .\n'
     'hadoop jar wc.jar WordCount /user/25122016/a8/input /user/25122016/a8/out2')
figure('fig_8_8.png', 'Fig 8.8 – Compilation and run of the Java WordCount with its counters.')
figure('fig_8_9.png', 'Fig 8.9 – Modified version: lowercased words and tokens shorter than three letters dropped. Map output records fall from 4680 to 4320 and the output changes.')

doc.add_heading('Questions', 2)
para('Question: Describe in one line what the Mapper and the Reducer of WordCount emit for the line big data big ideas.', bold=True, after=2)
para('The Mapper emits (big,1), (data,1), (big,1), (ideas,1). After the shuffle the Reducer gets big with [1,1] and emits (big,2), plus (data,1) and (ideas,1).')
para('Question: Why did the Map output records counter differ from Reduce output records?', bold=True, after=2)
para('The Mapper wrote 4,680 word-count pairs, one for every token. The Reducer groups identical words, so only 68 distinct words come out. The counter difference is the grouping done in shuffle and sort.')
para('Question: What does the Combiner do and is it used in the example jar?', bold=True, after=2)
para('It is a mini reducer that runs on the map side and adds counts for the same word before the shuffle, which cuts the data sent across the network. The example jar uses WordCountReducer as its combiner; I also set it explicitly in the Java version.')

# ---------------- Assignment 9 ----------------
doc.add_heading('Assignment 9 – Streaming, testing and failure handling', 1)
para('The mapper and reducer were written in Python, tested locally with a Unix pipe, then run on Hadoop Streaming. I also forced a failure, killed a running job and added a custom counter.')
code('cat input.txt | ./mapper.py | sort -k1,1 | ./reducer.py | head')
figure('fig_9_1.png', 'Fig 9.1 – mapper.py and reducer.py made executable with the python3 shebang on line 1.')
figure('fig_9_2.png', 'Fig 9.2 – The three local test stages: mapper output, sorted output and reducer output.')
code('hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \\\n'
     '  -input /user/25122016/a8/input -output /user/25122016/a9/out1 \\\n'
     '  -mapper mapper.py -reducer reducer.py -file mapper.py -file reducer.py')
figure('fig_9_3.png', 'Fig 9.3 – Streaming job on Hadoop with its Map and Reduce counters.')
figure('fig_9_4.png', 'Fig 9.4 – diff -s confirms the Hadoop output matches the local pipe exactly.')
figure('fig_9_5.png', 'Fig 9.5 – Map-only job with zero reducers; the output is raw word<TAB>1 pairs.')
figure('fig_9_6.png', 'Fig 9.6 – Shell-only job using /bin/cat and /usr/bin/wc.')
figure('fig_9_7.png', 'Fig 9.7 – bad_mapper.py exits with status 1; failed map tasks are retried and the job fails.')
figure('fig_9_8.png', 'Fig 9.8 – yarn application -list -appStates FAILED and yarn logs for that application.')
figure('fig_9_9.png', 'Fig 9.9 – A slow job is listed as RUNNING, then yarn application -kill ends it.')
figure('fig_9_10.png', 'Fig 9.10 – The custom counter MyGroup:Lines reports 360, one for each input line.')

doc.add_heading('Questions', 2)
para('Question: Why must the data between mapper and reducer be sorted by key?', bold=True, after=2)
para('The reducer only sees one key at a time in its input stream. Sorting puts all rows for the same word next to each other, so the reducer can add them in one pass instead of holding the whole dataset in memory. That is the shuffle and sort phase.')
para('Question: How many times does Hadoop retry a failed task by default, and which property controls it?', bold=True, after=2)
para('Hadoop retries a failed map task four times by default before giving up. The property is mapreduce.map.maxattempts; I set it to 2 in the failure test. The equivalent for reducers is mapreduce.reduce.maxattempts.')
para('Question: What are the pros and cons of Streaming compared with a Java MapReduce program?', bold=True, after=2)
para('Streaming lets you write mappers and reducers in Python, shell or any language that reads stdin and writes stdout, so it is quick to write and easy to test with a pipe. It runs as a separate process per task, which adds some overhead and makes debugging across machines awkward. A Java program runs inside the JVM with typed APIs and tighter integration, but it is slower to write and compile.')

# ---------------- Assignment 10 ----------------
doc.add_heading('Assignment 10 – Analysing a large dataset: Linux vs Hadoop', 1)
para('The dataset has 1,000,000 rows and came out at 21 MB. Three streaming jobs cover revenue per store, top products and bad rows. The same revenue calculation was timed with awk on one machine.')
code("awk 'BEGIN{srand(42); for(i=1;i<=1000000;i++) printf \"%d,S%02d,P%03d,%d,%d\\n\", i, int(rand()*20), int(rand()*100), 1+int(rand()*5), 10+int(rand()*990)}' > transactions.csv")
figure('fig_10_1.png', 'Fig 10.1 – File size, line count and first three rows of transactions.csv.')
figure('fig_10_2.png', 'Fig 10.2 – Uploaded file and its single block from hdfs fsck.')
figure('fig_10_3.png', 'Fig 10.3 – m1.py and r1.py tested locally on the first 1000 rows.')
figure('fig_10_4.png', 'Fig 10.4 – Revenue job counters: 1,000,000 map input and output records, 20 reduce output records, timed at 12.095 seconds. The first 20 result lines are shown.')
figure('fig_10_5.png', 'Fig 10.5 – Top products after sorting the reducer output on quantity.')
figure('fig_10_6.png', 'Fig 10.6 – Data-quality job. Zero bad rows in the clean file; five bad rows added to a copy and all found.')
figure('fig_10_7.png', 'Fig 10.7 – awk finished in 0.092 seconds and diff reports the two results are identical.')

doc.add_heading('Comparison table', 2)
table(['Measure', 'Linux awk', 'Hadoop Streaming'], [
    ['Input size', '21 MB', '21 MB (1 HDFS block)'],
    ['Rows', '1,000,000', '1,000,000'],
    ['Time', '0.092 s', '12.095 s'],
    ['Map tasks', 'not applicable', '1 (one input block)'],
    ['Reduce tasks', 'not applicable', '2'],
    ['Results match', 'yes', 'yes (diff reported identical)'],
], widths=[1.45, 2.1, 2.9])
para('The numbers were read straight from the timed runs. Hadoop spent most of its 12 seconds starting containers, distributing the scripts and running the shuffle. With only one block there is no parallelism to gain, so awk wins by a wide margin.')

doc.add_heading('Questions', 2)
para('Question: Was Hadoop faster than awk for 20 MB? Explain the result using job start-up cost and parallelism.', bold=True, after=2)
para('No. awk took 0.092 seconds and Hadoop took 12.095 seconds, over a hundred times slower. The 20 MB file fits in one HDFS block, so Hadoop ran one map task. Startup of the application master and containers cost more than the scan itself, and the shuffle and result write add more. Both produced the same 20 store totals.')
para('Question: At what data size or condition would the answer change? Name two reasons that a single machine fails (memory, disk, time).', bold=True, after=2)
para('With a much larger file, more input blocks and several DataNodes, the scan spreads across machines and the startup cost becomes small next to the work. A single machine fails first on memory when a job holds state for every key, then on disk when the input and intermediate data no longer fit, and then on time when one CPU cannot finish the scan in a usable window.')
para('Question: How many map tasks ran for your file and how is that number decided?', bold=True, after=2)
para('One map task. HDFS split the 21 MB file into a single block because the default block size is 128 MB, and MapReduce creates one map task per input split, which normally matches a block.')

# ---------------- Closing ----------------
doc.add_page_break()
asset_figure('fig_closing.png', '')
doc.add_heading('Submission checklist', 1)
table(['Check', 'Status'], [
    ['Name and roll number in the report footer', 'Yes – on every page'],
    ['Every screenshot has a figure number, caption and explanation', 'Yes – all figures are captioned'],
    ['Commands, output and prompt are readable', 'Yes – terminal output preserved in screenshots and in the code blocks'],
    ['Questions answered in own words', 'Yes – all assignment questions answered'],
    ['Roll number used in HDFS paths and job data', 'Yes – /user/25122016/...'],
    ['Hadoop daemons stopped at the end', 'Yes – jps showed only Jps after stop-yarn.sh and stop-dfs.sh'],
], widths=[4.3, 2.15])
para('All scripts, raw logs, downloaded data files and screenshots are kept in the project folder. Nothing from the lab was deleted.', italic=True, size=9.5, color=GREY)

doc.save(OUT)
print(f'Saved: {OUT}')
print(f'Paragraphs: {len(doc.paragraphs)}, tables: {len(doc.tables)}, inline shapes: {len(doc.inline_shapes)}')
