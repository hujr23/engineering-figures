"""Small vector drawing API with common geometry for draw.io, PDF, SVG and PNG."""
import math
from pathlib import Path
from xml.etree import ElementTree as ET

from figure_style import INK, MM, export, fonts, plt, style
from matplotlib.patches import Ellipse, Rectangle, Polygon

PORTS = {"N":(.5,0), "S":(.5,1), "E":(1,.5), "W":(0,.5)}

def element(container, tag, **attrs):
    return ET.SubElement(container, tag, {k: str(v) for k,v in attrs.items()})

class Board:
    """Top-left origin. Width, height, strokes and font size use the same units."""
    def __init__(self, width=1000, height=440, mm=178):
        self.w, self.h, self.mm = width, height, mm
        self.scale = mm*MM*72/width
        self.shapes, self.texts = {}, []
        self.symbol_ports = {}
        self.seq = 0
        self.xml = ET.Element("mxfile",host="app.diagrams.net")
        graph = element(element(self.xml,"diagram",name="Figure",id="figure"),
                        "mxGraphModel",grid=0,page=1,pageWidth=width,pageHeight=height,
                        pageScale=1, background="#FFFFFF", math=0)
        self.tree = element(graph,"root")
        element(self.tree,"mxCell",id="0")
        element(self.tree,"mxCell",id="1",parent="0")
        with style():
            self.fig = plt.figure(figsize=(mm*MM, mm*MM*height/width),dpi=175)
            self.ax = self.fig.add_axes([0,0,1,1])
            self.ax.set_xlim(0,width)
            self.ax.set_ylim(height,0)
            self.ax.set_axis_off()
        self.font = next((f for f in fonts() if f not in ("Arial","DejaVu Sans")), "Arial")

    def _id(self, key=None):
        self.seq += 1
        if key is None:
            return "_"+str(self.seq)
        if not key or not isinstance(key,str) or key.startswith("_") or key in ("0","1") or key in self.shapes:
            raise ValueError(f"Invalid or duplicate node id: {key}")
        return key

    def _check(self, xy):
        x,y = xy
        if not (0 <= x <= self.w and 0 <= y <= self.h):
            raise ValueError(f"Off page: {xy}")
        return xy

    def node(self,key,rect,text="",*,shape="box",fill="white",stroke=INK,lw=1.7,
             color=INK,size=18,bold=False,dash=False,align="center"):
        key = self._id(key)
        x,y,w,h = rect
        if w<=0 or h<=0 or shape not in {"box","diamond","ellipse","text"}:
            raise ValueError("Check shape and dimensions")
        self._check((x,y))
        self._check((x+w,y+h))
        self.shapes[key] = rect
        cx,cy = x+w/2,y+h/2
        fc = "#FFFFFF" if fill=="white" else fill
        if shape=="text":
            stroke=fc="none"
        params = dict(facecolor=fc,edgecolor=stroke,linewidth=lw*self.scale,
                      linestyle=(0,(4,3)) if dash else "-",zorder=self.seq)
        if shape=="box":
            self.ax.add_patch(Rectangle((x,y),w,h,**params))
        elif shape=="ellipse":
            self.ax.add_patch(Ellipse((cx,cy),w,h,**params))
        elif shape=="diamond":
            self.ax.add_patch(Polygon([(cx,y),(x+w,cy),(cx,y+h),(x,cy)],**params))
        if text:
            anchor = {"center":cx,"left":x,"right":x+w}[align]
            txt=self.ax.text(anchor,cy,text,ha=align,va="center",color=color,
                             fontsize=self.scale*size,fontweight="bold" if bold else "normal",
                             family=fonts(),linespacing=1.20,zorder=self.seq+.1,parse_math=False)
            self.texts.append((txt,w,h))
        fmt = {"box":"rectangle","diamond":"rhombus","ellipse":"ellipse","text":"text"}[shape]
        opts = (f"shape={fmt};rounded=0;whiteSpace=wrap;html=0;spacing=0;align={align};"
                f"verticalAlign=middle;fillColor={fc};strokeColor={stroke};strokeWidth={lw};"
                f"fontColor={color};fontSize={size};fontFamily={self.font};fontStyle={int(bold)};"
                f"dashed={int(dash)};dashPattern=4 3;")
        node = element(self.tree,"mxCell",id=key,value=text,style=opts,parent=1,vertex=1)
        element(node,"mxGeometry",x=x,y=y,width=w,height=h,**{"as":"geometry"})
        return key

    def label(self,x,y,w,h,text,**kw):
        return self.node(None,(x,y,w,h),text,shape="text",**kw)

    def icon(self,key,rect,query):
        """Insert a device at its natural aspect ratio, with connectable ports."""
        from device_icons import place
        return place(self,key,rect,query)

    def symbol(self,key,rect,query,*,rotate=0,color="#142A39"):
        """Fit a schematic symbol. Its named ports rotate clockwise with the geometry."""
        from schematic_symbols import place
        return place(self,key,rect,query,rotate,color)

    def port(self, point):
        if not isinstance(point[0],str):
            return self._check(point),None,None
        name,side = point
        if name not in self.shapes:
            raise ValueError(f"Unknown endpoint {name}")
        if name in self.symbol_ports:
            pins=self.symbol_ports[name]
            if not isinstance(side,str) or side not in pins:
                expected=', '.join(pins) or 'no wiring ports'
                raise ValueError(f"Invalid port {name}.{side} ({expected})")
            u,v=pins[side]
        else:
            u,v = PORTS[side] if isinstance(side,str) else side
        if not (0<=u<=1 and 0<=v<=1):
            raise ValueError("Ports must be fractional coordinates in [0,1]")
        x,y,w,h=self.shapes[name]
        return (x+w*u,y+h*v),name,(u,v)

    def wire(self,start,stop,*,via=(),color=INK,lw=2,dash=False,arrow=None,head=10):
        """Use ('id','E') or ('id',(1,.3)) ports for connectors that follow moved nodes."""
        if arrow is None:
            arrow="none" if any(p[0] in self.symbol_ports for p in (start,stop)) else "end"
        if arrow not in ("none","both","end","start"):
            raise ValueError(arrow)
        key=self._id()
        a,source,uv=self.port(start)
        b,target,ij=self.port(stop)
        pts=[a,*[self._check(q) for q in via],b]
        if any(math.dist(u,v)<.01 for u,v in zip(pts,pts[1:])):
            raise ValueError(f"Repeated point on {pts}")
        first,last=arrow in ("both","start"),arrow in ("both","end")
        line=list(pts)
        for tip,prev,enabled in ((0,1,first),(-1,-2,last)):
            if not enabled:
                continue
            x,y=pts[tip]
            dx,dy=pts[prev][0]-x,pts[prev][1]-y
            length=math.hypot(dx,dy)
            if length < 1.1*head:
                raise ValueError(f"Short arrow segment at {pts[tip]}")
            dx,dy=dx*head/length,dy*head/length
            triangle=[(x,y),(x+dx-.43*dy,y+dy+.43*dx),(x+dx+.43*dy,y+dy-.43*dx)]
            self.ax.add_patch(Polygon(triangle,color=color,lw=0,zorder=self.seq))
            line[tip]=(x+.85*dx,y+.85*dy)
        self.ax.plot(*zip(*line),color=color,lw=lw*self.scale,solid_capstyle="butt",
                     solid_joinstyle="miter",ls=(0,(3.8,2.8)) if dash else "-",zorder=self.seq)
        opts=(f"edgeStyle=none;rounded=0;html=0;strokeWidth={lw};strokeColor={color};"
              f"dashed={int(dash)};dashPattern=4 3;endArrow={'block' if last else 'none'};"
              f"startArrow={'block' if first else 'none'};endSize={head};startSize={head};")
        attr={}
        if source:
            attr["source"]=source
            opts+=f"exitX={uv[0]};exitY={uv[1]};exitPerimeter=0;"
        if target:
            attr["target"]=target
            opts+=f"entryX={ij[0]};entryY={ij[1]};entryPerimeter=0;"
        line_cell=element(self.tree,"mxCell",id=key,edge=1,style=opts,parent=1,**attr)
        geo=element(line_cell,"mxGeometry",relative=1,**{"as":"geometry"})
        if not source:
            element(geo,"mxPoint",x=a[0],y=a[1],**{"as":"sourcePoint"})
        if not target:
            element(geo,"mxPoint",x=b[0],y=b[1],**{"as":"targetPoint"})
        if via:
            arr=element(geo,"Array",**{"as":"points"})
            for x,y in via:
                element(arr,"mxPoint",x=x,y=y)

    def line(self,*points,**kw):
        self.wire(points[0],points[-1],via=points[1:-1],arrow="none",**kw)

    def save(self,out,dpi=400):
        path=Path(out)
        with style():
            self.fig.canvas.draw()
            renderer=self.fig.canvas.get_renderer()
            for t,w,h in self.texts:
                box=t.get_window_extent(renderer).transformed(self.ax.transData.inverted())
                if abs(box.width)>w+1 or abs(box.height)>h+1:
                    raise ValueError(f"Enlarge text box for {t.get_text()!r}: "
                                     f"{abs(box.width):.1f} × {abs(box.height):.1f}, allocated {w} × {h}")
            export(self.fig,path,dpi)
        ET.indent(self.xml)
        ET.ElementTree(self.xml).write(path.parent/(path.name+".drawio"),
                                       encoding="utf-8",xml_declaration=True)
