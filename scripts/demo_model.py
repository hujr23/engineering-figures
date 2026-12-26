"""Editable layout for examples/model.json. Coordinates belong to this sample only."""
import argparse
from pathlib import Path
from xml.etree import ElementTree as ET
import json
from diagram import Board
from figure_style import BLUE,GREEN,RED,INK
from structure import validate,audit,check

def build(out):
    spec=json.loads((Path(__file__).resolve().parents[1]/"examples/model.json").read_text(encoding="utf8"))
    validate(spec)
    b=Board(width=1190,height=408,mm=180)
    groups=spec["groups"]
    colors=[BLUE,RED,GREEN]
    frames=[(20,204),(366,462),(966,204)]
    for j,((left,width),group) in enumerate(zip(frames,groups)):
        b.node("zone"+str(j),(left,18,width,315),fill=group["color"],stroke=group["color"])
        b.node("header"+str(j),(left+14,32,width-28,42),group["label"],shape="text",
               color=colors[j],bold=True,size=24)
    layout={"weather":(38,96,168,74),"load":(38,225,168,74),"fusion":(391,130,150,135),
            "forecast":(678,151,125,93),"result":(984,151,168,93)}
    for node in spec["nodes"]:
        j=next(i for i,g in enumerate(groups) if g["label"]==node["group"])
        b.node(node["id"],layout[node["id"]],node["label"],stroke=colors[j],lw=2.3,bold=True,size=22)
    geometry=[([(333,133),(333,166)],(0,36/135),(207,85,125,40)),
              ([(333,262),(333,229)],(0,99/135),(207,268,125,40)),
              ([],"W",(542,148,135,42)),([],"W",(814,148,154,42))]
    for j,e in enumerate(spec["edges"]):
        check(e["kind"]=="solid","Sample layout supports the supplied data links")
        via,port,rect=geometry[j]
        b.wire((e["from"],"E"),(e["to"],port),via=via,color=INK,lw=2.3,head=11)
        b.node("edgeText"+str(j),rect,e["meaning"],shape="text",size=20)
    b.wire((504,368),(578,368),color=INK,lw=2.3,head=11)
    b.node("legend",(585,343,116,46),spec["legend"]["solid"],shape="text",size=20)
    b.save(out)
    # Read the actual editable objects. This check is specific to this sample's layout.
    cells=ET.parse(str(out)+".drawio").findall(".//mxCell")
    labels={i.get("id"):i.get("value") for i in cells if i.get("vertex")=="1"}
    observed={"layout":"LR","nodes":[],"groups":[],"edges":[],"legend":{"solid":labels["legend"]}}
    for cell in cells:
        key=cell.get("id")
        if key.startswith("zone"):
            fill=next(s.split("=")[1] for s in cell.get("style").split(";") if s.startswith("fillColor="))
            observed["groups"].append({"label":labels["header"+key[4:]],"color":fill})
        elif cell.get("edge")=="1" and cell.get("source"):
            check("endArrow=block;" in cell.get("style") and "dashed=0;" in cell.get("style"),"Check edge style")
            observed["edges"].append({"from":cell.get("source"),"to":cell.get("target"),"kind":"solid",
                                      "meaning":labels["edgeText"+str(len(observed["edges"]))]})
        elif cell.get("vertex")=="1" and "shape=text;" not in cell.get("style"):
            x=float(cell.find("mxGeometry").get("x"))
            j=next(i for i,(start,width) in enumerate(frames) if start<x<start+width)
            observed["nodes"].append({"id":key,"label":labels[key],"group":labels["header"+str(j)]})
    issues=audit(spec,observed)
    check(not issues,str(issues))
    Path(str(out)+".observed.json").write_text(json.dumps(observed,ensure_ascii=False,indent=2),encoding="utf8")
    print("Checked node and edge labels, directions, groups and legend in draw.io. Review the rendered image.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True,type=Path)
    build(p.parse_args().out)
