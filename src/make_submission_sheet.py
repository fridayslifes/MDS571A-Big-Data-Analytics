#!/usr/bin/env python3
"""Create the submission sheet holding the GitHub link for the CR."""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

REPO = 'https://github.com/fridayslifes/MDS571A-Big-Data-Analytics'

wb = Workbook()
ws = wb.active
ws.title = 'Submission'

navy = '183454'
accent = '1F5E9B'
light = 'EEF3F8'

thin = Side(style='thin', color='B8C4D0')
box = Border(left=thin, right=thin, top=thin, bottom=thin)


def title(row, text):
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(name='Calibri', size=14, bold=True, color='FFFFFF')
    c.fill = PatternFill('solid', fgColor=navy)
    c.alignment = Alignment(horizontal='left', vertical='center', indent=1)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
    ws.row_dimensions[row].height = 26


def header(row, labels):
    for i, lab in enumerate(labels, start=1):
        c = ws.cell(row=row, column=i, value=lab)
        c.font = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor=accent)
        c.alignment = Alignment(horizontal='center', vertical='center')
        c.border = box
    ws.row_dimensions[row].height = 22


def row_values(row, values, bold_first=True):
    for i, v in enumerate(values, start=1):
        c = ws.cell(row=row, column=i, value=v)
        c.font = Font(name='Calibri', size=11, bold=(bold_first and i == 1))
        c.alignment = Alignment(horizontal='left', vertical='center',
                                wrap_text=True, indent=1)
        c.border = box
        if row % 2 == 0:
            c.fill = PatternFill('solid', fgColor=light)
    ws.row_dimensions[row].height = 20


title(1, 'MDS571A Big Data Analytics — Assignment Submission')

r = 3
header(r, ['Field', 'Details', '', ''])
details = [
    ('Student name', 'Praveen Kumar'),
    ('Roll number', '25122016'),
    ('Course', 'MDS571A Big Data Analytics'),
    ('Programme', 'MSc Data Science, AY 2025–2026'),
    ('Assignments covered', '1 to 10 (Units 1–3)'),
]
for i, (k, v) in enumerate(details):
    r += 1
    row_values(r, [k, v])
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)

r += 2
header(r, ['Submission', 'Link', '', ''])
r += 1
c = ws.cell(row=r, column=1, value='GitHub repository')
c.font = Font(name='Calibri', size=11, bold=True)
c.alignment = Alignment(horizontal='left', vertical='center', indent=1)
c.border = box

c = ws.cell(row=r, column=2, value=REPO)
c.hyperlink = REPO
c.font = Font(name='Calibri', size=11, color='0563C1', underline='single')
c.alignment = Alignment(horizontal='left', vertical='center', indent=1)
c.border = box
ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
ws.row_dimensions[r].height = 22

r += 1
c = ws.cell(row=r, column=1, value='Report file')
c.font = Font(name='Calibri', size=11, bold=True)
c.alignment = Alignment(horizontal='left', vertical='center', indent=1)
c.border = box
c = ws.cell(row=r, column=2,
            value='MDS571A_Assignment_Solution.docx (inside the repository)')
c.font = Font(name='Calibri', size=11)
c.alignment = Alignment(horizontal='left', vertical='center', indent=1)
c.border = box
ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)

r += 2
header(r, ['Assignment', 'Topic', 'Evidence in repository', 'Status'])
rows = [
    ('1', 'Linux command-line toolkit', 'src/a1_linux_toolkit.sh, logs/a1.log', 'Complete'),
    ('2', 'Installing and configuring Hadoop', 'docker/ configs, logs, NameNode UI capture', 'Complete'),
    ('3', 'Characteristics of big data', 'src/a3_characteristics.sh, logs/a3.log', 'Complete'),
    ('4', 'HDFS shell commands', 'src/a4_hdfs_shell.sh, logs/a4.log', 'Complete'),
    ('5', 'Blocks and replication', 'src/a5_blocks.sh, logs/a5.log', 'Complete'),
    ('6', 'Moving data in and out of HDFS', 'src/a6_transfer.sh, logs/a6.log', 'Complete'),
    ('7', 'Streams and distcp', 'src/a7_streams.sh, logs/a7.log', 'Complete'),
    ('8', 'MapReduce WordCount', 'src/a8_wordcount.sh, src/WordCount.java, logs/a8.log', 'Complete'),
    ('9', 'Hadoop Streaming', 'src/a9_streaming.sh, src/mapper.py, src/reducer.py', 'Complete'),
    ('10', 'Large dataset handling', 'src/a10_large_dataset.sh, logs/a10.log', 'Complete'),
]
for i, vals in enumerate(rows):
    r += 1
    row_values(r, list(vals))

r += 2
c = ws.cell(row=r, column=1,
            value='All ten assignments were run on a live Ubuntu 22.04 + Hadoop 3.3.6 '
                  'pseudo-distributed cluster. Logs and screenshots in the repository '
                  'come from those runs.')
c.font = Font(name='Calibri', size=10, italic=True, color='5A6470')
c.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
ws.row_dimensions[r].height = 30

ws.column_dimensions['A'].width = 24
ws.column_dimensions['B'].width = 38
ws.column_dimensions['C'].width = 42
ws.column_dimensions['D'].width = 12
ws.freeze_panes = 'A3'

out = str(Path(__file__).resolve().parent.parent / 'MDS571A_Submission_25122016.xlsx')
wb.save(out)
print('saved', out)
