"""Create an editable Origin project from one or more charts.py recipes.
Run only as an external process on a licensed Windows installation.
"""
import argparse
from pathlib import Path
from chart_data import read, columns, grid, increasing, require, errors
from recipes import demo
import numpy as np
from figure_style import PALETTE

# template, plot ID, data organization. Keep only tested combinations.
NATIVE = {
    "line":("Line","l","xy"),"line_symbol":("LineSymb","y","xy"),
    "scatter":("Scatter","s","xy"),"x_error":("Scatter","s","error"),
    "y_error":("Scatter","s","error"),"xy_error":("Scatter","s","error"),
    "column":("column",203,"category"),"bar":("bar",215,"category"),
    "group_column":("StackColumn",230,"group"),"group_bar":("StackBar",230,"group"),
    "area":("area",204,"xy"),"histogram":("hist",219,"sample"),
    "box":("box",206,"sample"),"violin":("Violin",206,"sample"),
    "pie":("Pie2D",225,"category"),"polar":("PolarThetaRLine",192,"xy"),
    "heatmap":("Heat_Map",105,"matrix"),"contourf":("Contour",226,"matrix"),
    "contour":("ContLine",226,"matrix"),"image":("Image",220,"matrix"),
    "tricontourf":("TriContour",243,"xyz"),"scatter3d":("gl3d",240,"xyz"),
    "trajectory3d":("glTraject",240,"xyz"),"surface":("glCMAP",103,"matrix"),
    "wireframe":("glWireFrm",103,"matrix"),"bar3d":("gl3DBars",242,"bars"),
    "wall3d":("glWalls",210,"group"),"ribbon3d":("glRibbon",211,"group"),
    "waterfall3d":("glWater3D",210,"group")
}

def prepare(c):
    k=c["kind"]
    require(k in NATIVE,"Use charts.py for this recipe")
    tpl,pid,mode=NATIVE[k]
    if mode in ("matrix","bars"):
        x,y,z=grid(c)
        if mode=="matrix":
            increasing(x,True)
            increasing(y,True)
            return [(z,"Z","Z")],[float(x[0]),float(x[-1]),float(y[0]),float(y[-1])],{}
        u,v=np.meshgrid(x,y)
        return [(u.ravel(),"X","X"),(v.ravel(),"Y","Y"),(z.ravel(),c["zlabel"],"Z")],None,{}
    x,ys,names,col=columns(c)
    require(np.all(np.isfinite(ys)),"Use charts.py to preserve missing observations")
    if mode in ("sample","category","error","xyz") or k in ("area","polar"):
        require(len(ys)==1,"Choose exactly one Y series for this native template")
    if k=="pie":
        require(np.all(ys>=0) and np.sum(ys)>0,"Invalid pie fractions")
    if mode=="group":
        require(len(ys)>=2,"At least two Y columns required")
    rows=[] if mode=="sample" else [(np.array(x),c.get("xlabel") or c["x"],"X")]
    rows.extend((a,n,"Y") for a,n in zip(ys,names))
    opts={}
    if mode=="xyz":
        rows.append((col("z"),c.get("zlabel","Z"),"Z"))
    if mode=="error":
        for a,b in errors(k,col,ys[0]).items():
            opts["col"+a]=len(rows)
            rows.append((b,a+" "+c["meaning"],"M" if a=="xerr" else "E"))
    return rows,None,opts

def project(specs,path):
    import originpro as op
    require(op.oext,"Use external Python")
    path=Path(path).resolve()
    folder=path.with_suffix(".previews")
    require(not path.exists() and not folder.exists() and path.suffix.lower()==".opju","Choose a fresh .opju path")
    jobs=[(c,*prepare(c)) for c in specs]
    folder.mkdir(parents=True)
    checks=[]
    try:
        op.set_show(False)
        op.new()
        for i,(c,data,mapping,opts) in enumerate(jobs,1):
            k=c["kind"]
            template,pid,mode=NATIVE[k]
            prefix=f"{i:02d}-{k}"
            print("Creating",prefix,flush=True)
            st="m" if mapping else "w"
            sheet=op.new_sheet(st,lname=prefix+" data")
            if mapping:
                sheet.from_np(data[0][0])
                sheet.xymap=mapping
            else:
                sheet.cols=len(data)
                for j,(a,n,role) in enumerate(data):
                    sheet.from_list(j,a.tolist(),lname=n,axis=role)
            gp=op.new_graph(lname=prefix,template=template)
            g=gp[0]
            count=1
            if mapping:
                trace=g.add_mplot(sheet,0,type=pid)
            elif mode=="sample":
                trace=g.add_plot(sheet,coly=0,type=pid)
            elif mode in ("xyz","bars"):
                trace=g.add_plot(sheet,colx=0,coly=1,colz=2,type=pid)
            else:
                count=len(c["ys"])
                for j in range(1,count+1):
                    trace=g.add_plot(sheet,colx=0,coly=j,type=pid,**opts)
                    require(trace is not None,"Plot creation failed")
                    if k in {"line","line_symbol","scatter","x_error","y_error","xy_error"}:
                        trace.color=PALETTE[(j-1)%len(PALETTE)]
                        if k in {"line","line_symbol"}:
                            g.lt_exec("set %C -w 800;")
                        if k!="line":
                            trace.symbol_kind=[2,1,3,4][(j-1)%4]
                            trace.symbol_size=5
                if mode=="group":
                    g.group()
                if k in {"line","line_symbol","scatter","x_error","y_error","xy_error"}:
                    g.lt_exec("legend -r; legendupdate mode:=lname; legend.fsize=17; legend.background=0;")
            require(trace is not None,"Plot creation failed")
            g.rescale()
            if k in {"line","line_symbol","scatter","x_error","y_error","xy_error","area","column","group_column"}:
                for a in ("x","y"):
                    if c.get(a+"label"):
                        g.axis(a).title=c[a+"label"]
            checks.append((prefix,gp.name,sheet.get_book().name,st,data,mapping,count))
        require(op.save(str(path)) and path.stat().st_size and op.open(str(path),readonly=True),"Cannot save/reopen")
        for prefix,name,book,st,data,mapping,count in checks:
            gp=op.find_graph(name)
            sheet=op.find_sheet(st,book)
            require(sheet and gp and len(gp[0].plot_list())>=count,"Missing plot or data: "+prefix)
            if mapping:
                require(np.allclose(sheet.to_np2d(),data[0][0]) and np.allclose(sheet.xymap,mapping),"Matrix mismatch: "+prefix)
            else:
                for j,(a,n,role) in enumerate(data):
                    values=sheet.to_list(j)
                    match=np.array_equal(a,values) if a.dtype.kind in "US" else np.allclose(a,values,rtol=1e-9,atol=1e-10)
                    require(match,"Column mismatch: "+prefix+" "+n)
            pic=folder/(prefix+".png")
            gp.save_fig(str(pic),width=1200)
            require(pic.is_file() and pic.stat().st_size,"Missing preview")
            print("Reopened and checked",prefix,flush=True)
    finally:
        op.exit()

def samples():
    for k in NATIVE:
        c=demo(k)
        if NATIVE[k][2]=="sample":
            c["ys"]=c["ys"][:1]
        yield c

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec",type=Path,nargs="*")
    p.add_argument("--out",type=Path)
    p.add_argument("--list",action="store_true")
    p.add_argument("--demo-all",action="store_true")
    a=p.parse_args()
    if a.list:
        print(" ".join(NATIVE))
    elif not a.out or bool(a.spec)==a.demo_all:
        p.error("Specify --out and either recipe files or --demo-all")
    else:
        project(samples() if a.demo_all else [read(s) for s in a.spec],a.out)
