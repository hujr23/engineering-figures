"""Look up engineering symbols, inspect their ports and export a diagrams.net library."""
import argparse
import base64
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from device_icons import SVG, commands, norm

HOME = Path(__file__).resolve().parents[1] / "assets" / "symbols"
INK = "#142A39"
CLASSES = {"entry": "条目参照", "scheme": "专业简图", "legend": "约定图例"}
FIELDS = {"zh", "aliases", "group", "order", "class", "ref", "ports", "source"}
META = {"data-"+name for name in FIELDS}
FLAGS = {"viewBox": "0 0 100 100", "stroke-linecap": "butt", "stroke-linejoin": "round"}
STYLE = {"stroke", "stroke-width", "fill"}


def rotate_xy(x, y, degrees):
    """On a 100-unit square, y increases downwards."""
    if degrees not in (0, 90, 180, 270):
        raise ValueError("Choose 0, 90, 180 or 270 degrees clockwise")
    for _ in range(int(degrees // 90)):
        x, y = 100-y, x
    return x, y


def number(x, lo=0, hi=100):
    value = float(x)
    if not lo <= value <= hi:
        raise ValueError(f"Out of range: {x}")
    return value


def parse_ports(spec):
    result = {}
    for part in spec.split():
        name, xy = part.split(":")
        x, y = map(number, xy.split(","))
        if not re.fullmatch("[a-z][a-z0-9]*", name) or name in result or (x, y) in result.values():
            raise ValueError("Use unique lowercase port names and unique locations")
        result[name] = (x, y)
    return result


def parse_mark(mark):
    """Accept a small, passive subset so every supported renderer uses the same geometry."""
    tag = mark.tag.removeprefix(SVG)
    a = mark.attrib
    if mark.tag == SVG+"text":
        if (set(a) != {"x","y","text-anchor","font-size","font-family","fill"}
                or a["text-anchor"] != "middle" or a["font-family"] != "Arial, sans-serif"
                or a["fill"] != INK or not (mark.text or "").strip() or len(mark.text)>12):
            raise ValueError("Unsupported text mark")
        size = number(a["font-size"], 1, 66)
        return tag, (number(a["x"]), number(float(a["y"])-.35*size), size, mark.text), 0, False
    if (mark.tag not in (SVG+"circle", SVG+"path") or a.get("stroke") != INK
            or a.get("fill") not in ("none", INK) or (mark.text or "").strip()):
        raise ValueError("Expected a single-ink path or circle")
    if tag == "circle" and set(a) == STYLE | {"cx","cy","r"}:
        x, y, r = [number(a[k]) for k in ("cx","cy","r")]
        if not 0 < r <= min(x,y,100-x,100-y):
            raise ValueError("Circle outside symbol")
        data = (x,y,r)
    elif tag == "path" and set(a) == STYLE | {"d"}:
        data = tuple(commands(a["d"]))
        for _, coords in data:
            for value in coords:
                number(value)
    else:
        raise ValueError("Unexpected SVG attribute")
    return tag, data, number(a["stroke-width"], .1, 12), a["fill"] == INK


@dataclass
class Symbol:
    path: Path
    zh: str
    en: str
    aliases: tuple
    group: str
    order: int
    level: str
    reference: str
    note: str
    ports: dict
    passages: tuple
    marks: tuple

    @property
    def id(self):
        return self.path.stem

    @property
    def keys(self):
        return {norm(s) for s in (self.id, self.zh, self.en, *self.aliases) if norm(s)}

    def anchors(self, rotate=0):
        return {name: tuple(v/100 for v in rotate_xy(*pt, rotate)) for name, pt in self.ports.items()}

    def geometry(self, rotate=0):
        def turn(values):
            return tuple(v for x, y in zip(values[::2], values[1::2])
                         for v in rotate_xy(x, y, rotate))
        for tag, shape, lw, solid in self.marks:
            if tag == "path":
                result = tuple((op, turn(coords)) for op, coords in shape)
            else:
                result = (*turn(shape[:2]), *shape[2:])
            yield tag, result, lw, solid

    def svg(self, rotate=0, color=INK):
        """Render a passive SVG for a diagram. Lettering stays upright after rotation."""
        if not re.fullmatch("#[0-9A-Fa-f]{6}", color):
            raise ValueError("Use a six-digit hex color")
        root = ET.Element("svg", xmlns=SVG[1:-1], **FLAGS)
        ET.SubElement(root,"title").text = self.zh
        for tag, shape, lw, solid in self.geometry(rotate):
            if tag == "text":
                x,y,sz,caption = shape
                ET.SubElement(root,tag,{"x":f"{x:g}","y":f"{y+.35*sz:g}",
                    "font-size":f"{sz:g}","font-family":"Arial, sans-serif","text-anchor":"middle",
                    "fill":color}).text = caption
                continue
            a = {"stroke":color, "stroke-width":f"{lw:g}", "fill":color if solid else "none"}
            if tag == "circle":
                a.update(zip(("cx","cy","r"),(f"{v:g}" for v in shape)))
            else:
                a["d"] = " ".join(op+" ".join(f"{v:g}" for v in coords) for op,coords in shape)
            ET.SubElement(root,tag,a)
        return ET.tostring(root,encoding="utf-8")


def read_symbol(path):
    path = Path(path)
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\.svg",path.name):
        raise ValueError("Use an English lowercase identifier and .svg")
    raw = path.read_text(encoding="utf-8-sig")
    if "<!" in raw or "<?" in raw or len(raw)>65536:
        raise ValueError("Only small plain SVGs are accepted")
    root = ET.fromstring(raw)
    a = root.attrib
    if (root.tag!=SVG+"svg" or not FLAGS.items() <= a.items() or not META<=a.keys()
            or set(a)-META-set(FLAGS)-{"data-passages"} or a["data-source"]!="original"
            or a["data-class"] not in CLASSES or not a["data-ref"].strip()
            or not a["data-zh"].strip() or not a["data-group"].strip()):
        raise ValueError(f"Bad symbol metadata in {path.name}")
    if (len(root)<3 or any(len(n) for n in root) or
            any(n.tag!=SVG+tag or n.attrib or not (n.text or "").strip()
                for n,tag in zip(root,("title","desc")))):
        raise ValueError("Use a title and description followed by flat vector marks")
    ports = parse_ports(a["data-ports"])
    paths = tuple(tuple(g.split(",")) for g in a.get("data-passages","").split())
    used = [p for g in paths for p in g]
    if any(len(g)<2 for g in paths) or len(set(used))!=len(used) or set(used)-ports.keys():
        raise ValueError("Passages must use disjoint groups of declared ports")
    return Symbol(path,a["data-zh"],root[0].text,tuple(a["data-aliases"].split("|")),
                  a["data-group"],int(a["data-order"]),a["data-class"],a["data-ref"],
                  root[1].text,ports,paths,tuple(map(parse_mark,root[2:])))


def _unique(items):
    seen, artwork, order = {}, {}, set()
    for symbol in items:
        for name in symbol.keys:
            if name in seen:
                raise ValueError(f"Ambiguous name {name}: {symbol.id} / {seen[name]}")
            seen[name] = symbol.id
        if symbol.marks in artwork:
            raise ValueError(f"Repeated geometry: {symbol.id} / {artwork[symbol.marks]}")
        artwork[symbol.marks] = symbol.id
        if symbol.order<1 or symbol.order in order:
            raise ValueError(f"Invalid or duplicate order in {symbol.id}")
        order.add(symbol.order)
    return sorted(items,key=lambda s:s.order)


def catalog(folder=HOME):
    return _unique([read_symbol(p) for p in Path(folder).glob("*.svg")])


def search(query="",folder=HOME):
    q = norm(query)
    items = catalog(folder)
    if len(q)==1 and q.isascii():
        exact = [s for s in items if q in s.keys]
        if exact:
            return exact
    return [s for s in items if q == norm(s.group) or any(q in k for k in s.keys|{norm(s.reference)})]


def get(query,folder=HOME):
    matches = [s for s in catalog(folder) if norm(query) in s.keys]
    if len(matches)!=1:
        if norm(query)=="pt":
            raise ValueError("PT can mean voltage transformer or pressure transmitter. Specify the equipment.")
        raise ValueError(f"No unique symbol for {query!r}. Try list and select an exact name.")
    return matches[0]


def register(src,folder=HOME):
    folder = Path(folder)
    symbol = read_symbol(src)
    _unique([*catalog(folder),symbol])
    folder.mkdir(parents=True,exist_ok=True)
    dst = folder/symbol.path.name
    with dst.open("xb") as f:
        f.write(symbol.path.read_bytes())
    return dst


def vertex(parent, key, rect, item, rotate=0, color=INK):
    anchors = item.anchors(rotate)
    points = json.dumps([[x,y,0] for x,y in anchors.values()],separators=(",",":"))
    data = base64.b64encode(item.svg(rotate,color)).decode("ascii")
    style = ("shape=image;aspect=fixed;imageAspect=1;html=0;strokeColor=none;fillColor=none;"
             f"points={points};image=data:image/svg+xml,{data};")
    cell = ET.SubElement(parent,"mxCell",id=key,parent="1",vertex="1",style=style,value="",
                         connectable=str(int(bool(anchors))))
    x,y,w,h = rect
    ET.SubElement(cell,"mxGeometry",{"x":str(x),"y":str(y),"width":str(w),"height":str(h),"as":"geometry"})


def library_xml(items):
    entries = []
    for item in items:
        model = ET.Element("mxGraphModel")
        root = ET.SubElement(model,"root")
        ET.SubElement(root,"mxCell",id="0")
        ET.SubElement(root,"mxCell",id="1",parent="0")
        vertex(root,"2",(0,0,100,100),item)
        entries.append(dict(xml=ET.tostring(model,encoding="unicode"),w=100,h=100,aspect="fixed",
                            title=f"{item.zh} · {item.en}",tags=" ".join((item.group,*item.aliases))))
    lib = ET.Element("mxlibrary")
    lib.text = json.dumps(entries,ensure_ascii=False,separators=(",",":"))
    return ET.tostring(lib,encoding="utf-8")


def place(board,key,rect,query,rotate=0,color=INK):
    from matplotlib.patches import Circle, PathPatch
    from matplotlib.path import Path as MplPath
    from figure_style import fonts
    item = query if isinstance(query,Symbol) else get(query)
    x,y,w,h = rect
    side = min(w,h)
    if not all(map(math.isfinite,rect)) or side<=0 or not key:
        raise ValueError("Use a unique key and a finite positive symbol box")
    x,y = x+(w-side)/2,y+(h-side)/2
    board._check((x,y))
    board._check((x+side,y+side))
    key = board._id(key)
    fitted = x,y,side,side
    vertex(board.tree,key,fitted,item,rotate,color)
    board.shapes[key] = fitted
    board.symbol_ports[key] = item.anchors(rotate)
    k = side/100
    codes = {"M":MplPath.MOVETO,"L":MplPath.LINETO,"Q":MplPath.CURVE3,
             "C":MplPath.CURVE4,"Z":MplPath.CLOSEPOLY}
    for tag,shape,lw,solid in item.geometry(rotate):
        if tag=="text":
            cx,cy,size,caption = shape
            board.ax.text(x+k*cx,y+k*cy,caption,fontsize=k*size*board.scale,
                          family=fonts(),ha="center",va="center",color=color,
                          parse_math=False,zorder=board.seq+.1)
            continue
        style = dict(facecolor=color if solid else "none",edgecolor=color,lw=lw*k*board.scale,
                     capstyle="butt",joinstyle="round",zorder=board.seq)
        if tag=="circle":
            cx,cy,r = shape
            patch = Circle((x+k*cx,y+k*cy),k*r,**style)
        else:
            pts, ops = [], []
            for op,coords in shape:
                xy = [(x+k*a,y+k*b) for a,b in zip(coords[::2],coords[1::2])]
                if op=="Z":
                    xy = [pts[-1]]
                pts.extend(xy)
                ops.extend([codes[op]]*len(xy))
            patch = PathPatch(MplPath(pts,ops),**style)
        board.ax.add_patch(patch)
    return key


def markdown_index(items):
    rows = ["# 工程图形符号索引", "",
            "[选用、依据和入库方法](symbols.md) · [图形总览](../examples/symbol-atlas.png)", "",
            "点击中文名可打开独立 SVG。端口按图元未旋转时定义，旋转不改名。破折号表示只作标记。", ""]
    group = None
    for s in items:
        if s.group != group:
            group = s.group
            rows.extend(["", "## "+group, "", "| 符号 | 端口 | 依据 | 使用提示 |", "| --- | --- | --- | --- |"])
        ports = " · ".join(s.ports) or "—"
        rows.append(f"| [{s.zh}](../assets/symbols/{s.id}.svg) · {s.en} | {ports} | "
                    f"{CLASSES[s.level]} · {s.reference} | {s.note} |")
    return ("\n".join(rows)+"\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action",required=True)
    sub.add_parser("list").add_argument("query",nargs="?",default="")
    for cmd in ("get","info"):
        sub.add_parser(cmd).add_argument("query")
    sub.add_parser("add").add_argument("src",type=Path)
    sub.add_parser("drawio").add_argument("out",type=Path)
    sub.add_parser("index").add_argument("out",type=Path)
    sub.add_parser("check")
    a = parser.parse_args()
    try:
        if a.action=="list":
            for s in search(a.query):
                print(s.id,s.zh,s.en,CLASSES[s.level],",".join(s.ports) or "—",sep="\t")
        elif a.action=="get":
            print(get(a.query).path)
        elif a.action=="info":
            s = get(a.query)
            print(json.dumps(dict(id=s.id,zh=s.zh,en=s.en,group=s.group,level=CLASSES[s.level],
                  reference=s.reference,ports=s.ports,passages=s.passages,note=s.note,
                  file=str(s.path)),ensure_ascii=False,indent=2))
        elif a.action in ("drawio","index"):
            data = library_xml(catalog()) if a.action=="drawio" else markdown_index(catalog())
            a.out.parent.mkdir(parents=True,exist_ok=True)
            with a.out.open("xb") as f:
                f.write(data)
        elif a.action=="add":
            print(register(a.src))
        else:
            items = catalog()
            if not items:
                raise ValueError("Empty symbol library")
            print(len(items),"symbols,",sum(len(s.ports) for s in items),"ports")
    except (ValueError, OSError, ET.ParseError) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
