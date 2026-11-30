#!/usr/bin/env python3
"""Draw the HDFS read and write path diagram for Assignment 5 step 10."""
from PIL import Image, ImageDraw, ImageFont
p = '/System/Library/Fonts/Menlo.ttc'
f = ImageFont.truetype(p, 16)
fb = ImageFont.truetype(p, 21)
W, H = 1320, 940
img = Image.new('RGB', (W, H), (250, 251, 253))
d = ImageDraw.Draw(img)

def box(x, y, w, h, title, sub, fill, outline):
    d.rounded_rectangle([x,y,x+w,y+h], radius=12, fill=fill, outline=outline, width=2)
    d.text((x+w/2 - d.textlength(title,font=fb)/2, y+14), title, font=fb, fill=(25,35,50))
    d.text((x+w/2 - d.textlength(sub,font=f)/2, y+46), sub, font=f, fill=(70,85,100))

def arrow(x1,y1,x2,y2,label='',color=(70,90,110)):
    d.line([x1,y1,x2,y2], fill=color, width=3)
    import math
    ang = math.atan2(y2-y1, x2-x1)
    for a in (ang+2.6, ang-2.6):
        d.line([x2,y2,x2+16*math.cos(a),y2+16*math.sin(a)], fill=color, width=3)
    if label:
        mx,my=(x1+x2)/2,(y1+y2)/2
        d.text((mx+6,my-20),label,font=f,fill=(60,75,95))

d.text((35,20),'HDFS read and write path for one block (pseudo-distributed cluster)',font=fb,fill=(20,30,45))
d.text((35,52),'Cluster: ubuntu-hadoop | NameNode 172.17.0.2:9000 | DataNode 127.0.0.1:9866',font=f,fill=(90,100,115))

# WRITE
d.text((35,100),'WRITE PATH - client uploads default.bin (300 MB, 128 MB blocks)',font=fb,fill=(20,60,130))
box(35,145,260,95,'HDFS Client','hdfs dfs -put', (225,238,255),(70,120,200))
box(380,145,260,95,'NameNode','fsimage + edits', (255,238,214),(200,140,50))
box(725,145,260,95,'DataNode','blk_1073741859', (220,245,228),(60,150,90))
box(1030,145,255,95,'Local disk','finalized/subdir0', (235,235,245),(110,110,150))
arrow(295,175,380,175,'1. request')
arrow(640,175,725,175,'2. choose DN')
arrow(985,175,1030,175,'3. stream packet')
arrow(295,220,725,220,'4. data stream, no copy through NN', (90,130,190))
d.text((35,265),'The NameNode returns the target DataNode. Bytes go straight from client to DataNode; the NN never sees file data.',font=f,fill=(60,75,95))

# READ
d.text((35,330),'READ PATH - client reads a block',font=fb,fill=(20,60,130))
box(35,375,260,95,'HDFS Client','hdfs dfs -cat', (225,238,255),(70,120,200))
box(380,375,260,95,'NameNode','block -> DN map', (255,238,214),(200,140,50))
box(725,375,260,95,'DataNode','blk_1073741860', (220,245,228),(60,150,90))
box(1030,375,255,95,'Local disk','blk_* file', (235,235,245),(110,110,150))
arrow(295,400,380,400,'1. ask location')
arrow(640,400,725,400,'2. block list')
arrow(985,400,1030,400,'3. read')
arrow(725,450,295,450,'4. bytes to client', (60,150,90))
d.text((35,495),'The client contacts the DataNode directly for each block. The NameNode only supplies the block-to-DataNode map.',font=f,fill=(60,75,95))

# Observed evidence
d.text((35,555),'Observed in this lab (hdfs fsck -files -blocks -locations)',font=fb,fill=(20,30,45))
rows = [
 ('default.bin','314572800 bytes','3 block(s)','134217728 + 134217728 + 46137344'),
 ('bs64.bin','314572800 bytes','5 block(s)','67108864 x4 + 46137344'),
 ('replication','setrep 2 on 1 DataNode','Under replicated','Target 2, found 1 live replica'),
]
x=[35,260,510,740,1100]
d.rectangle([35,595,1285,628],fill=(225,232,240))
for i,t in enumerate(['File','Size','Blocks','Lengths / state']): d.text((x[i]+8,603),t,font=f,fill=(30,40,55))
for r,row in enumerate(rows):
    y=632+r*38
    for i,t in enumerate(row): d.text((x[i]+8,y+6),t,font=f,fill=(45,55,70))
    d.line([35,y+34,1285,y+34],fill=(215,222,230))
d.text((35,770),'Where the pieces live',font=fb,fill=(20,30,45))
y0 = 805
for line in [
 'NameNode: /tmp/hadoop-root/dfs/name/current  (fsimage, edits)',
 'DataNode: /tmp/hadoop-root/dfs/data/.../finalized/subdir0/subdir0/blk_*',
 'Logs: $HADOOP_HOME/logs/hadoop-root-namenode-*.log and hadoop-root-datanode-*.log',
]:
    d.text((45,y0),line,font=f,fill=(55,70,90))
    y0 += 26
(OUT / 'fig_5_10_hdfs_read_write_diagram.png').parent.mkdir(exist_ok=True)
img.crop((0,0,W,H)).save(str(OUT / 'fig_5_10_hdfs_read_write_diagram.png'))
print('diagram saved')
