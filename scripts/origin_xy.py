"""Build a new editable Origin XY project from the same numeric plot recipe.

Invoke in a fresh external Windows Python process. This never connects to a
running user session. Origin controls typography and layout through its template.
"""
import argparse
from pathlib import Path
import sys
from plot import load_spec, series_data, x_values, PALETTE
import numpy as np

def prepare(src):
    spec, cols = load_spec(src)
    if spec.get("mode","xy") != "xy" or spec.get("xkind","number") != "number":
        raise ValueError("Native route supports numeric XY line and scatter only")
    data = [(x_values(spec,cols),spec["xlabel"],"X","")]
    items = []
    for i,s in enumerate(spec["series"]):
        y, errors = series_data(s,cols)
        kind = s.get("kind","line")
        if kind not in ("line","scatter") or "lo" in errors or not np.isfinite(y).all():
            raise ValueError("Use the vector renderer for gaps, bands or steps. Do not bridge missing data.")
        label = s.get("label",s["y"])
        ycol = len(data)
        data.append((y,label,"Y",""))
        errcols = {}
        for key,axis in (("yerr","E"),("xerr","M")):
            if key in errors:
                errcols["col"+key] = len(data)
                data.append((errors[key],label+" "+key,axis,s["meaning"]))
        typ = "s" if kind=="scatter" else ("y" if s.get("marker") else "l")
        items.append((typ,ycol,errcols,s.get("color",PALETTE[i%len(PALETTE)])))
    return spec, data, items

def native(src, path):
    spec, data, items = prepare(src)
    path = Path(path).resolve()
    preview = path.with_suffix(".png")
    if path.suffix.lower() != ".opju" or path.exists() or preview.exists():
        raise ValueError("Choose a fresh .opju file and ensure its sibling PNG is unused")
    if sys.platform != "win32":
        raise RuntimeError("External Origin requires Windows and licensed Origin")
    import originpro as op
    if not op.oext:
        raise RuntimeError("Run as external Python, outside Origin")
    path.parent.mkdir(parents=True,exist_ok=True)
    try:
        op.set_show(False)
        op.new()
        w = op.new_sheet("w",lname="Source data")
        w.cols = len(data)
        for j,(vals,label,role,meaning) in enumerate(data):
            w.from_list(j,vals.tolist(),lname=label,axis=role,comments=meaning)
        graph = op.new_graph(lname="XY")
        layer = graph[0]
        for i,(typ,ycol,errcols,color) in enumerate(items):
            trace = layer.add_plot(w,colx=0,coly=ycol,type=typ,**errcols)
            trace.color = color
            if typ in ("l","y"):
                width = float(spec["series"][i].get("lw",1.35))
                if not 0 < width < 50:
                    raise ValueError("Line width must be in (0,50) pt")
                layer.lt_exec(f"set %C -w {round(width*500)};")
            if typ in ("s","y"):
                trace.symbol_kind = [2,1,3,4][i%4]
                trace.symbol_size = 6
        layer.rescale()
        for key in ("x","y"):
            layer.axis(key).title = spec[key+"label"]
            if key+"lim" in spec:
                ticks = spec.get(key+"ticks",[])
                step = None
                if len(ticks)>1 and np.allclose(np.diff(ticks),ticks[1]-ticks[0]):
                    step = float(ticks[1]-ticks[0])
                getattr(layer,"set_"+key+"lim")(*spec[key+"lim"],step=step)
        layer.lt_exec("legend -r; legendupdate mode:=lname; legend.fsize=17; legend.background=0;")
        layer.lt_exec("xb.fsize=19; yl.fsize=19;")
        if spec.get("legend")=="none":
            layer.lt_exec("label -r legend;")
        if not op.save(str(path)) or not path.is_file() or not path.stat().st_size:
            raise RuntimeError("Origin did not save the project")
        sheet_name, graph_name = w.get_book().name, graph.name
        if not op.open(str(path),readonly=True):
            raise RuntimeError("Cannot reopen exported project")
        source = op.find_sheet("w",sheet_name)
        graph = op.find_graph(graph_name)
        if not source or not graph or len(graph[0].plot_list()) < len(items):
            raise RuntimeError("Missing sheet or editable graph after reopen")
        for j,(vals,*_) in enumerate(data):
            if not np.allclose(source.to_list(j),vals,rtol=1e-9,atol=1e-10):
                raise RuntimeError(f"Numeric mismatch in column {j}")
        graph.save_fig(str(preview),width=1800)
        if not preview.is_file() or not preview.stat().st_size:
            raise RuntimeError("No native preview. Inspect the project.")
        print(f"Reopened {path.name}, checked {len(data)} columns, {len(items)} series.")
    finally:
        op.exit()

if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec",type=Path)
    p.add_argument("--out",required=True,type=Path)
    args=p.parse_args()
    native(args.spec,args.out)
