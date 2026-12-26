"""Original, illustrative engineering diagrams. Edit coordinates and links here."""
from argparse import ArgumentParser
from pathlib import Path
from math import pi, sin
from diagram import Board
from figure_style import BLUE, RED, GREEN, GOLD, INK

GREY = "#556E7F"
SKY, MINT, SAND = "#EAF4FA", "#E3F4F0", "#FEF0DF"

def ventilation(folder):
    """Two thresholds with a deadband. All logical links bind to node ports."""
    b=Board(height=407)
    b.node("read",(20,137,155,74),"读取室内\nCO₂ 浓度",fill=INK,color="white",bold=True)
    b.node("high",(223,114,180,120),"高于上限？",shape="diamond",fill=SKY,stroke=BLUE)
    b.node("low",(458,114,180,120),"低于下限？",shape="diamond",fill=SKY,stroke=BLUE)
    b.node("raise",(469,21,158,58),"增大新风量",fill=MINT,stroke=GREEN,color=GREEN,bold=True)
    b.node("lower",(469,268,158,58),"减小新风量",fill=SAND,stroke=GOLD,color="#8E5411",bold=True)
    b.node("hold",(695,145,124,58),"保持风量")
    b.node("apply",(857,137,106,74),"限幅后\n执行",fill=INK,color="white",bold=True)
    b.wire(("read","E"),("high","W"))
    b.wire(("high","N"),("raise","W"),via=[(313,50)],color=GREEN)
    b.wire(("high","E"),("low","W"))
    b.wire(("low","S"),("lower","N"),color=GOLD)
    b.wire(("low","E"),("hold","W"))
    b.wire(("raise","E"),("apply","N"),via=[(910,50)],color=GREEN)
    b.wire(("hold","E"),("apply","W"))
    b.wire(("lower","E"),("apply","S"),via=[(910,297)],color=GOLD)
    for x,y,msg,c in [(320,67,"是",GREEN),(410,143,"否",INK),(554,238,"是",GOLD),(646,143,"否",INK)]:
        b.label(x,y,36,28,msg,color=c,size=17)
    b.wire(("apply",(1,.5)),("read","S"),via=[(980,174),(980,380),(97.5,380)],
           color=GREY,dash=True,lw=1.9,head=9)
    b.label(372,341,295,31,"下一采样时刻重新测量",size=17,color=GREY)
    b.save(folder/"05-ventilation")

def wall(folder):
    """One-dimensional winter envelope section. Interfacial temperatures are schematic."""
    b=Board(height=451)
    b.node("room",(30,68,271,293),stroke="none",fill="#FFF4EB")
    b.node("ambient",(688,68,282,293),stroke="none",fill="#EBF5FA")
    b.node("brick",(301,68,210,293),stroke=INK,fill="#F4F0EB",lw=2)
    b.node("insulation",(511,68,177,293),stroke=INK,fill="#FFF3CD",lw=2)
    for row in range(8):
        top=68+row*293/8
        if row:
            b.line((302,top),(510,top),color="#C3BDB4",lw=1.25)
        for xx in ([353.5,458.5] if row%2 else [406]):
            b.line((xx,top+1),(xx,top+293/8-1),color="#C3BDB4",lw=1.25)
    for j in range(8):
        y=82+j*35
        b.line((521,y+18),(546,y-3),(572,y+18),(598,y-3),(624,y+18),
               (650,y-3),(678,y+18),color="#D9BB69",lw=1.35)
    for x,w,title,c in [(31,270,"室内空气",RED),(301,210,"结构层",INK),
                         (511,177,"保温层",INK),(688,280,"室外空气",BLUE)]:
        b.label(x,14,w,41,title,bold=True,size=21,color=c)
    # Dashed boundary films and a piecewise linear solid-wall temperature.
    b.line((67,109),(225,109),(301,144),color=RED,lw=3.4,dash=True)
    b.line((301,144),(511,170),(688,297),color="white",lw=9)
    b.line((301,144),(511,170),(688,297),color=INK,lw=3.6)
    b.line((688,297),(756,323),(933,323),color=BLUE,lw=3.4,dash=True)
    for xx,yy in [(301,144),(511,170),(688,297)]:
        b.node(None,(xx-6,yy-6,12,12),shape="ellipse",fill="white",stroke=INK,lw=2.7)
    b.label(68,118,149,33,"室内温度",size=17,color=RED)
    b.label(754,284,178,32,"室外温度",size=17,color=BLUE)
    b.label(52,249,220,33,"室内侧表面换热",color=RED,size=17)
    b.wire((76,298),(257,298),lw=4.3,head=15,color=RED)
    b.label(717,110,225,35,"室外侧表面换热",color=BLUE,size=17)
    b.wire((740,164),(921,164),lw=4.3,head=15,color=BLUE)
    b.line((308,344),(680,344),lw=11,color="white")
    b.wire((308,344),(680,344),lw=4.3,head=15,color=RED)
    b.label(291,371,411,31,"热流方向",color=RED,bold=True,size=18)
    b.label(210,406,580,30,"折线表示温度沿墙厚的变化，层厚与温差均为示意",color=GREY,size=16)
    b.save(folder/"06-envelope")

def power(folder):
    """Conceptual one-line with explicit energy paths. No protective design implied."""
    b=Board(height=436)
    # Grid and transformer on the horizontal feeder.
    b.node("grid",(34,86,88,88),shape="ellipse",stroke=INK,lw=2.6)
    b.line(*[(49+i,130-14*sin(i*pi/29)) for i in range(59)],color=INK,lw=2.8)
    b.label(12,36,132,36,"公用电网",bold=True,size=20)
    b.node("hv",(219,102,56,56),shape="ellipse",lw=2.6)
    b.node("lv",(255,102,56,56),shape="ellipse",fill="none",lw=2.6)
    b.wire(("grid","E"),("hv","W"),arrow="both",head=11,lw=2.5)
    b.label(176,36,178,36,"并网变压器",bold=True,size=20)
    b.node("bus",(361,126,563,8),stroke=INK,fill=INK,lw=0)
    b.line(("lv","E"),("bus","W"),lw=2.6)
    b.label(520,52,240,38,"交流母线",size=22,bold=True)
    for x,c in [(430,GOLD),(652,GREEN),(870,BLUE)]:
        b.node(None,(x-7,123,14,14),shape="ellipse",stroke=INK,fill=INK,lw=0)
    def converter(key,x,col,title,tag):
        b.node(key,(x-46,201,92,70),stroke=col,lw=2.2)
        b.line((x-46,271),(x+46,201),color=col,lw=1.8)
        b.line(*[(x-36+i,221-6*sin(i*pi/14)) for i in range(29)],lw=2.1,color=col)
        b.line((x+8,250),(x+36,250),color=col,lw=2.2)
        b.line((x+8,258),(x+36,258),color=col,lw=1.6,dash=True)
        b.wire((key,"N"),("bus",((x-361)/563,1)),color=col,lw=2.8,arrow=tag,head=12)
        b.label(x+55,218,100,36,title,align="left",size=17,color=col)
    converter("inverter",430,GOLD,"逆变器","end")
    converter("pcs",652,GREEN,"双向变流器","both")
    # PV module with grid lines, storage cells and three-phase load symbol.
    b.node("pv",(382,318,96,52),stroke=GOLD,fill=SAND,lw=2.4)
    for xx in (406,430,454):
        b.line((xx,319),(xx,369),color=GOLD,lw=1.5)
    b.line((382,344),(478,344),color=GOLD,lw=1.5)
    b.line(("pv","N"),("inverter","S"),lw=2.6,color=GOLD)
    b.label(348,383,164,36,"分布式光伏",bold=True,size=20)
    b.node("battery",(607,317,90,54),stroke=GREEN,fill=MINT,lw=2.4)
    b.node(None,(640,310,24,7),fill=GREEN,stroke=GREEN)
    b.line((652,310),("pcs","S"),lw=2.6,color=GREEN)
    for xx in (621,644,667):
        b.node(None,(xx,327,16,34),stroke=GREEN,fill=GREEN,lw=0)
    b.label(570,383,164,36,"电池储能",bold=True,size=20)
    b.wire(("bus",((870-361)/563,1)),(870,308),lw=2.8,color=BLUE,head=12)
    b.line((830,313),(910,313),(870,371),(830,313),color=BLUE,lw=2.6)
    b.label(786,383,168,36,"建筑负荷",bold=True,size=20)
    b.wire((42,252),(111,252),color=INK,lw=2.4,head=10)
    b.label(124,234,180,36,"单向输送",size=17,align="left")
    b.wire((42,298),(111,298),color=INK,lw=2.4,head=10,arrow="both")
    b.label(124,280,180,36,"可双向交换",size=17,align="left")
    b.label(40,349,300,60,"箭头表示允许的功率方向\n省略开关及保护装置",color=GREY,size=16,align="left")
    b.save(folder/"07-microgrid")

if __name__ == "__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    for make in (ventilation,wall,power):
        make(args.out)
        print(make.__name__,flush=True)
