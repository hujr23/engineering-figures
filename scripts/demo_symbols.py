"""Rebuild the symbol atlas and the synthetic single-line example."""
from argparse import ArgumentParser
from itertools import groupby
from pathlib import Path

from diagram import Board
from schematic_symbols import catalog, CLASSES, INK

TEAL, BLUE, GOLD = "#006E69", "#295C98", "#915620"
GREY, RULE = "#425D70", "#AAC3CA"


def atlas(out):
    items = catalog()
    rows = []
    for name, batch in groupby(items, key=lambda s: s.group):
        batch = list(batch)
        for i in range(0,len(batch),6):
            rows.append((name,batch[i:i+6]))
    top, step = 134, 151
    width, bottom = 1480, top+step*len(rows)
    b = Board(width=width,height=bottom+66,mm=232)
    def label(x,y,w,s,fs,color=INK,bold=False,align="left",h=32):
        b.label(x,y,w,h,s,size=fs,color=color,bold=bold,align=align)
    def mark(x,y,level):
        shape, color = {"entry":("ellipse",TEAL),"scheme":("box",BLUE),"legend":("diamond",GOLD)}[level]
        b.node(None,(x-5,y-5,10,10),shape=shape,stroke=color,fill=color,lw=0)
    label(36,21,700,"工程图形符号",43,bold=True,h=58)
    label(36,81,780,"ENGINEERING FIGURES     /     SCHEMATIC SYMBOLS",18,TEAL,True)
    label(850,25,592,f"{len(items):02} 个符号     /     {sum(len(s.ports) for s in items)} 个接线与定位点",23,INK,True,"right")
    for i,(key,title) in enumerate(CLASSES.items()):
        x=1040+144*i
        mark(x,96,key)
        label(x+15,80,116,title,19,GREY)
    for r,(name,items_in_row) in enumerate(rows):
        y=top+step*r
        b.line((36,y),(1444,y),color=RULE if r else INK,lw=1.1 if r else 2.1)
        label(36,y+31,150,f"{r+1:02}",17,TEAL,True)
        label(36,y+66,185,name,24,INK,True)
        for col,item in enumerate(items_in_row):
            cx=311+204*col
            b.symbol("sym-"+item.id,(cx-41,y+14,82,82),item)
            # Keep the coding mark clear of both the label and the SVG.
            mark(cx-11*len(item.zh)-9,y+119,item.level)
            label(cx-83,y+103,184,item.zh,21,INK,False,"center")
    b.line((36,bottom),(1444,bottom),color=INK,lw=2)
    label(36,bottom+14,1240,"设备外形另见图标库。工程简图按项目图例复核，开关状态和测点代号以原资料为准。",18,GREY)
    b.save(out,dpi=222)


def single_line(out):
    """No implicit direction, ratings, neutral, vector group, or protection arrangement."""
    b=Board(width=1160,height=412,mm=200)
    def label(cx,y,text,w=196,fs=20):
        b.label(cx-w/2,y,w,34,text,size=fs,bold=True)
    b.label(34,16,680,48,"双绕组与三绕组变压器接线示例",size=29,bold=True,align="left")
    b.label(696,22,430,36,"电力系统分析    /    单线图",size=18,color=TEAL,align="right",bold=True)
    # Thin separators are shapes, so every draw.io edge is a real electrical branch.
    b.node(None,(34,74.25,1092,1.5),fill=RULE,stroke="none",lw=0)
    b.symbol("G1",(51,160,110,110),"发电机",rotate=90)
    b.symbol("T1",(246,146,138,138),"双绕组变压器",rotate=270)
    b.symbol("B1",(403,133,164,164),"母线",rotate=90)
    b.symbol("T2",(584,135,160,160),"三绕组变压器",rotate=270)
    b.symbol("M1",(885,93,104,104),"电动机",rotate=270)
    b.symbol("L1",(885,233,104,104),"负荷",rotate=270)
    for start,stop,via in [
        (("G1","p"),("T1","w1"),()),
        (("T1","w2"),("B1","c"),()),
        (("B1","c"),("T2","w1"),()),
        (("T2","w3"),("M1","p"),((810,186.2),(810,145))),
        (("T2","w2"),("L1","p"),((810,243.8),(810,285))),
    ]:
        b.wire(start,stop,via=via,color=INK,lw=3)
    label(105,288,"G1  发电机")
    label(315,288,"T1  双绕组")
    label(485,90,"B1  母线")
    label(664,308,"T2  三绕组")
    label(1050,128,"M1  电动机",148)
    label(1050,268,"L1  负荷",148)
    b.node(None,(34,353.25,1092,1.5),fill=RULE,stroke="none",lw=0)
    b.label(34,364,1092,32,"合成拓扑，仅示连接关系。三角形表示负荷。未指定电压、绕组接法、潮流方向和保护装置。",
            size=17,align="left",color=GREY)
    b.save(out,dpi=260)


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    single_line(args.out/"single-line")
    atlas(args.out/"symbol-atlas")
