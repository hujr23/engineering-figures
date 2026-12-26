"""Search, reuse and extend the local SVG device collection. No network access."""
import argparse
import base64
from dataclasses import dataclass
from functools import cached_property
import json
from math import isfinite
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree as ET

LIBRARY = Path(__file__).resolve().parents[1] / "assets" / "icons"
SVG = "{http://www.w3.org/2000/svg}"
ARGC = {"M":2, "L":2, "Q":4, "C":6, "Z":0}
TOKEN = re.compile(r"[MLQCZ]|[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")
PAINT = re.compile(r"none|#[a-fA-F0-9]{6}")
ROOT_ATTRS = {"viewBox","width","height","stroke-linecap","stroke-linejoin",
              "data-zh","data-aliases","data-source"}

def norm(s):
    return re.sub(r"[\s_-]+","",unicodedata.normalize("NFKC",s).casefold())

def commands(d):
    """Explicit absolute commands only. Avoid silently dropping SVG features."""
    if TOKEN.sub("",d).strip(" \t\n\r,"):
        raise ValueError("Use explicit absolute M/L/Q/C/Z commands")
    tokens=TOKEN.findall(d)
    if not tokens or tokens[0]!="M":
        raise ValueError("A path must start with M")
    i=0
    while i<len(tokens):
        op=tokens[i]
        if op not in ARGC:
            raise ValueError("Repeat the command letter for each segment")
        count=ARGC[op]
        nums=tuple(map(float,tokens[i+1:i+1+count]))
        if len(nums)!=count or not all(map(isfinite,nums)):
            raise ValueError("Invalid path data")
        yield op,nums
        i+=1+count

@dataclass
class Icon:
    path: Path
    svg: bytes
    view: tuple
    zh: str
    en: str
    aliases: tuple
    source: str
    paths: tuple

    @property
    def id(self):
        return self.path.stem

    @property
    def keys(self):
        return {norm(s) for s in (self.id,self.zh,self.en,*self.aliases) if norm(s)}

    @cached_property
    def encoded(self):
        return base64.b64encode(self.svg).decode("ascii")

    def fitted(self,rect):
        x,y,w,h=rect
        if not all(map(isfinite,rect)) or w<=0 or h<=0:
            raise ValueError("Use a finite positive icon box")
        _,_,vw,vh=self.view
        scale=min(w/vw,h/vh)
        return x+(w-vw*scale)/2,y+(h-vh*scale)/2,vw*scale,vh*scale

    def drawing(self,rect):
        """Yield positioned vector paths for custom SVG or PowerPoint renderers."""
        x,y,w,_=self.fitted(rect)
        ox,oy,vw,_=self.view
        scale=w/vw
        for path,fill,stroke,width in self.paths:
            pts=[[op,*[(x+(v-ox)*scale if j%2==0 else y+(v-oy)*scale)
                        for j,v in enumerate(coords)]] for op,coords in path]
            yield dict(path=pts,fill=None if fill=="none" else fill,
                       stroke=None if stroke=="none" else stroke,wd=width*scale)

def read_svg(path,raw=None):
    path=Path(path)
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*",path.stem):
        raise ValueError("Use an English lowercase identifier with optional hyphens")
    raw=path.read_bytes() if raw is None else raw
    data=raw.decode("utf-8-sig")
    if "<!" in data or "<?" in data.lstrip().removeprefix('<?xml version="1.0" encoding="UTF-8"?>'):
        raise ValueError("Use plain UTF-8 SVG without declarations, comments or external content")
    root=ET.fromstring(data)
    if root.tag!=SVG+"svg" or set(root.attrib)-ROOT_ATTRS:
        raise ValueError("Unexpected root or SVG attributes")
    if any(root.get("stroke-line"+key)!="round" for key in ("cap","join")):
        raise ValueError("Use round caps and joins")
    view=tuple(map(float,root.get("viewBox","").split()))
    if len(view)!=4 or not all(map(isfinite,view)) or min(view[2:])<=0:
        raise ValueError("Set a valid viewBox")
    for a in ("width","height"):
        if a in root.attrib and not re.fullmatch(r"\d+(?:\.\d+)?",root.get(a)):
            raise ValueError("Use numeric SVG dimensions")
    zh=root.get("data-zh","").strip()
    source=root.get("data-source","").strip()
    aliases=tuple(s.strip() for s in root.get("data-aliases","").split("|") if s.strip())
    title=root.findall(SVG+"title")
    if len(title)!=1 or not zh or not source or not (title[0].text or "").strip():
        raise ValueError("Provide one title, data-zh and data-source")
    paths=[]
    for item in root:
        if len(item) or (item is title[0] and item.attrib):
            raise ValueError("Only a title and flat vector paths are accepted")
        if item is title[0]:
            continue
        if item.tag!=SVG+"path" or set(item.attrib)!={"d","fill","stroke","stroke-width"}:
            raise ValueError("Each path needs d, fill, stroke and stroke-width only")
        fc,ec=item.get("fill"),item.get("stroke")
        width=float(item.get("stroke-width"))
        if not all(PAINT.fullmatch(v) for v in (fc,ec)) or not isfinite(width) or width<0:
            raise ValueError("Invalid path paint")
        if fc=="none" and (ec=="none" or width==0):
            raise ValueError("Invisible path")
        paths.append((tuple(commands(item.get("d"))),fc,ec,width))
    if not paths:
        raise ValueError("No paths")
    return Icon(path,raw,view,zh,title[0].text.strip(),aliases,source,tuple(paths))

def validate_unique(items):
    keys={}
    drawings={}
    for item in items:
        for key in item.keys:
            if key in keys:
                raise ValueError(f"Duplicate search key {key} in {keys[key]} and {item.id}")
            keys[key]=item.id
        if item.paths in drawings:
            raise ValueError(f"Duplicate artwork {item.id} and {drawings[item.paths]}")
        drawings[item.paths]=item.id
    return items

def catalog(folder=None):
    paths=sorted((LIBRARY if folder is None else Path(folder)).glob("*.svg"))
    return validate_unique([read_svg(p) for p in paths])

def search(query="",folder=None):
    q=norm(query)
    return [s for s in catalog(folder) if not q or any(q in k for k in s.keys)]

def get(query,folder=None):
    matches=[s for s in search(query,folder) if norm(query) in s.keys]
    if len(matches)!=1:
        raise ValueError(f"No exact icon for {query!r}. Search with list and choose a matching ID.")
    return matches[0]

def register(src,folder=None):
    """Check a reviewed SVG before adding it. Never overwrite any existing asset."""
    folder=LIBRARY if folder is None else Path(folder)
    src=Path(src)
    if src.suffix!=".svg":
        raise ValueError("Use a .svg file")
    candidate=read_svg(src)
    validate_unique([*catalog(folder),candidate])
    folder.mkdir(parents=True,exist_ok=True)
    dest=folder/src.name
    with dest.open("xb") as stream:
        stream.write(candidate.svg)
    return dest

def library_xml(items):
    """Return an offline diagrams.net library. Titles are search hints, not visible labels."""
    entries=[]
    for item in items:
        _,_,w,h=item.fitted((0,0,152,110))
        entries.append(dict(data="data:image/svg+xml;base64,"+item.encoded,
                            title=item.zh+" · "+item.en,w=round(w),h=round(h),aspect="fixed"))
    root=ET.Element("mxlibrary")
    root.text=json.dumps(entries,ensure_ascii=False,separators=(",",":"))
    return ET.tostring(root,encoding="utf-8")

def place(board,key,rect,query):
    """One connectable draw.io object and equivalent vector paths in PDF/SVG/PNG."""
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MplPath
    item=get(query)
    x,y,w,h=item.fitted(rect)
    board._check((x,y))
    board._check((x+w,y+h))
    key=board._id(key)
    board.shapes[key]=(x,y,w,h)
    codes={"M":MplPath.MOVETO,"L":MplPath.LINETO,"Q":MplPath.CURVE3,
           "C":MplPath.CURVE4,"Z":MplPath.CLOSEPOLY}
    for part in item.drawing(rect):
        pts,ops=[],[]
        for op,*coords in part["path"]:
            pairs=list(zip(coords[::2],coords[1::2])) if op!="Z" else [pts[-1]]
            pts.extend(pairs)
            ops.extend([codes[op]]*len(pairs))
        board.ax.add_patch(PathPatch(MplPath(pts,ops),facecolor=part["fill"] or "none",
            edgecolor=part["stroke"] or "none",lw=board.scale*part["wd"],
            joinstyle="round",capstyle="round",zorder=board.seq))
    style=("shape=image;aspect=fixed;imageAspect=1;html=0;strokeColor=none;"
           "fillColor=none;image=data:image/svg+xml,"+item.encoded+";")
    cell=ET.SubElement(board.tree,"mxCell",id=key,parent="1",vertex="1",value="",style=style)
    ET.SubElement(cell,"mxGeometry",{"as":"geometry","x":str(x),"y":str(y),
                                   "width":str(w),"height":str(h)})
    return key

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("list").add_argument("query",nargs="?",default="")
    sub.add_parser("get").add_argument("query")
    sub.add_parser("add").add_argument("file",type=Path)
    sub.add_parser("drawio").add_argument("out",type=Path)
    sub.add_parser("check")
    a=p.parse_args()
    try:
        if a.action=="list":
            for item in search(a.query):
                print(item.id,item.zh,item.en,sep="\t")
        elif a.action=="get":
            print(get(a.query).path)
        elif a.action=="add":
            print(register(a.file))
        elif a.action=="drawio":
            data=library_xml(catalog())
            a.out.parent.mkdir(parents=True,exist_ok=True)
            with a.out.open("xb") as f:
                f.write(data)
        else:
            items=catalog()
            if not items:
                raise ValueError("No icons found")
            print(len(items),"icons,",sum(len(i.paths) for i in items),"paths")
    except (ValueError,ET.ParseError,OSError) as exc:
        p.error(str(exc))

if __name__=="__main__":
    main()
