"""Create editable graph sources from approved labels, and compare two graph manifests."""
import argparse
from collections import Counter
import json
import re
from pathlib import Path

def check(ok,message):
    if not ok:
        raise ValueError(message)

def valid(text):
    return isinstance(text,str) and text.strip() and all(ord(ch)>=32 for ch in text)

def validate(s):
    check(s["layout"] in ["LR","RL","TB","BT"],"Use LR, RL, TB or BT")
    groups={}
    for j,g in enumerate(s.get("groups",[])):
        check(valid(g["label"]) and g["label"] not in groups and re.fullmatch("#[0-9a-fA-F]{6}",g["color"]),"Invalid group")
        groups[g["label"]]=j
    ids={}
    for i,n in enumerate(s["nodes"]):
        check(valid(n["id"]) and n["id"] not in ids and valid(n["label"]),"Duplicate ID or invalid label")
        check(n.get("group") is None or n["group"] in groups,"Unknown group")
        check(n.get("shape","box") in ["box","diamond","ellipse"],"Unknown shape")
        ids[n["id"]]=f"N{i}"
    check(ids,"No nodes")
    for e in s["edges"]:
        check(e["from"] in ids and e["to"] in ids,"Dangling connection")
        check(e["kind"] in ["solid","dashed","inhibit","association"] and valid(e["meaning"]),"Undefined relationship")
        check(valid(s["legend"].get(e["kind"])),"Missing legend entry")
    return ids

def audit(source,observed):
    """Compare transcribed manifests. Does not infer entities from pixels."""
    validate(source)
    validate(observed)
    issues=[]
    for key,fields in [
        ("nodes",("id","label","group","shape","dimension")),
        ("edges",("from","to","kind","meaning","parameter")),
        ("groups",("label","color"))]:
        def values(s):
            return Counter(tuple(row.get(n) for n in fields) for row in s.get(key,[]))
        a,b=values(source),values(observed)
        if a!=b:
            issues.append({"component":key,"missing":list((a-b).elements()),"extra":list((b-a).elements())})
    for key in ("legend","parameters","annotations"):
        if source.get(key)!=observed.get(key):
            issues.append({"component":key,"expected":source.get(key),"found":observed.get(key)})
    return issues

def mmtext(text):
    return "".join(f"#{ord(ch)};" if ch in '#"&<>|[]{}' else ch for ch in text)

def mermaid(s):
    ids=validate(s)
    shapes={"box":('[\"','\"]'),"diamond":('{\"','\"}'),"ellipse":('([\"','\"])')}
    arrows={"solid":"-->","dashed":"-.->","association":"---"}
    lines=["flowchart "+s["layout"]]
    for i,g in enumerate([*s.get("groups",[]),None]):
        if g:
            lines.extend([f'  classDef C{i} fill:{g["color"]},stroke:#24455A,color:#192F41',
                          f'  subgraph G{i}["{mmtext(g["label"])}"]'])
        for n in s["nodes"]:
            if n.get("group")!=(g["label"] if g else None):
                continue
            left,right=shapes[n.get("shape","box")]
            lines.append("    "+ids[n["id"]]+left+mmtext(n["label"])+right+(f":::C{i}" if g else ""))
        if g:
            lines.append("  end")
    for e in s["edges"]:
        check(e["kind"] in arrows,"Use DOT for true inhibitory T-bars")
        lines.append(f'  {ids[e["from"]]} {arrows[e["kind"]]}|"{mmtext(e["meaning"])}"| {ids[e["to"]]}')
    return "\n".join(lines)+"\n"

def dot(s):
    ids=validate(s)
    q=lambda a: json.dumps(a,ensure_ascii=False)
    lines=["digraph Study {","  rankdir="+s["layout"]+";",'  node [fontname="Microsoft YaHei", style=filled, color="#24455A", fillcolor="white"];',
           '  edge [fontname="Microsoft YaHei", color="#24455A"];']
    for i,g in enumerate([*s.get("groups",[]),None]):
        if g:
            lines.append(f'  subgraph cluster_{i} {{ label={q(g["label"])}; fontname="Microsoft YaHei";')
        for n in s["nodes"]:
            if n.get("group")!=(g["label"] if g else None):
                continue
            fill=g["color"] if g else "#FFFFFF"
            lines.append(f'    {ids[n["id"]]} [label={q(n["label"])}, shape={n.get("shape","box")}, fillcolor="{fill}"];')
        if g:
            lines.append("  }")
    for e in s["edges"]:
        arrow={"inhibit":"tee","association":"none"}.get(e["kind"],"normal")
        line="dashed" if e["kind"]=="dashed" else "solid"
        lines.append(f'  {ids[e["from"]]} -> {ids[e["to"]]} [arrowhead={arrow}, style={line}, label={q(e["meaning"])}];')
    return "\n".join(lines+["}"])+"\n"

def prompt(s):
    validate(s)
    fmt=lambda x:json.dumps(x,ensure_ascii=False)
    return "\n".join([
        f'Create a {s["figure_type"]} about "{s["topic"]}" in {s["domain"]}, layout {s["layout"]}.',
        f'Only these nodes and relationships are allowed. IDs are internal. Nodes {fmt(s["nodes"])}. Edges {fmt(s["edges"])}. Parameters {fmt(s.get("parameters",[]))}.',
        f'Layout {s["layout"]}. Grouping {fmt(s.get("groups",[]))}. Placement {s.get("placement","keep labels clear of connectors")}.',
        f'Use the specified group colors. Line and arrow legend {fmt(s["legend"])}. Use a terminal T-bar for inhibition only when specified.',
        f'Use exact labels in {s["language"]}. Prefer six Chinese characters or fewer when supplied. Keep longer terms intact. No added text.',
        f'Flat vector, white background, sans-serif, accessible contrast, {s["width"]} by {s["height"]} px, {s["dpi"]} dpi, {s["document"]}. Output {s["output"]}.',
        f'Exclude garbled text, extra nodes, unsupported arrows, decorative shadows and clutter. Additional exclusions {s["forbidden"]}.'
    ])+"\n"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("--check",type=Path)
    p.add_argument("--out",type=Path)
    p.add_argument("--format",choices=["mmd","dot","prompt"],default="mmd")
    a=p.parse_args()
    load=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
    s=load(a.source)
    if a.check:
        issues=audit(s,load(a.check))
        print(json.dumps({"discrepancies":issues,"visual_review_required":True},ensure_ascii=False,indent=2))
        raise SystemExit(bool(issues))
    result={"mmd":mermaid,"dot":dot,"prompt":prompt}[a.format](s)
    if a.out:
        a.out.parent.mkdir(parents=True,exist_ok=True)
        a.out.write_text(result,encoding="utf-8")
    else:
        print(result,end="")

if __name__=="__main__":
    main()
