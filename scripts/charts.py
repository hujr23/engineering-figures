"""Render a gallery recipe from JSON, inline values, CSV or XLSX."""
import argparse
import json
from pathlib import Path
from figure_style import MM,plt,style,export
from recipes import demo,CATALOG,GRID,SPACE,POLAR
from chart_data import read,require,columns
from cartesian import curves,categories
from distributions import distributions
from fields import space,field,polar
from multivariate import relation,combo
import numpy as np

def draw(c):
    k=c["kind"]
    group=CATALOG[k][0]
    w,h=c.get("width_mm",154),c.get("height_mm",100)
    fig=plt.figure(figsize=(w*MM,h*MM),layout="constrained" if k not in SPACE else "none",dpi=120)
    if k in SPACE:
        ax=fig.add_axes([.075,.14,.83,.80],projection="3d")
        ax.view_init(elev=c.get("elevation",28),azim=c.get("azimuth",-55))
        ax.tick_params(labelsize=max(6,c.get("font_pt",10)-1),pad=1)
        ax.set_box_aspect((1.18,1,.8))
    else:
        ax=fig.add_subplot(projection="polar" if k in POLAR else None)
    if k in GRID:
        field(ax,c)
    else:
        x,ys,names,col=columns(c)
        if group=="统计分布":
            labels=distributions(ax,c,ys,names)
        else:
            if k not in ("correlation","parallel","ternary","scatter_matrix"):
                require(x is not None,"Missing X column")
            plot={"曲线与误差":curves,"类别与构成":categories,"关联与多变量":relation,
                  "方向与极坐标":polar,"三维":space,"组合与专业":combo}[group]
            labels=plot(ax,c,x,ys,names,col)
        if labels and ax in fig.axes:
            ax.set(xlabel=labels[0],ylabel=labels[1])
    if ax in fig.axes:
        if k not in ("pie","donut") and ax.get_legend() is None and ax.get_legend_handles_labels()[0]:
            if k in SPACE:
                ax.legend(loc="upper left",bbox_to_anchor=(-.26,1.04))
            elif k in ("group_column","group_bar","stack_column","stack_bar","percent_column","percent_bar","diverging","dumbbell","stack_area","percent_area"):
                ax.legend(loc="lower center",bbox_to_anchor=(.5,1.01),ncols=min(4,len(c["ys"])))
            else:
                ax.legend(loc=c.get("legend","best"))
        if "rotation" in c:
            ax.tick_params(axis="x",labelrotation=c["rotation"])
        for s in "xyz":
            if s+"lim" in c:
                getattr(ax,"set_"+s+"lim")(c[s+"lim"])
    # User labels are literal. Avoid passing mathtext fragments to literal log ticks.
    from matplotlib.ticker import FuncFormatter, NullFormatter, MaxNLocator
    for b in fig.axes:
        for axis in [b.xaxis,b.yaxis]:
            if axis.get_scale()=="log":
                axis.set_major_formatter(FuncFormatter(lambda v,_:f"{v:g}"))
                axis.set_minor_formatter(NullFormatter())
                lo,hi=sorted(axis.get_view_interval())
                if hi/lo<15:
                    from matplotlib.ticker import FixedLocator
                    ticks=MaxNLocator(nbins=5).tick_values(lo,hi)
                    axis.set_major_locator(FixedLocator(ticks[(ticks>=lo)&(ticks<=hi)]))
        if hasattr(b,"zaxis"):
            for axis in [b.xaxis,b.yaxis,b.zaxis]:
                if axis is b.yaxis and k in ("wall3d","waterfall3d","ribbon3d"):
                    continue
                axis.set_major_locator(MaxNLocator(nbins=5))
    if "title" in c:
        fig.suptitle(c["title"])
    return fig

def render(c,out):
    out=Path(out)
    with style(c.get("font_pt",10)):
        try:
            fig=draw(c)
            export(fig,out,c.get("dpi",450))
        finally:
            if "fig" in locals():
                plt.close(fig)
    report={a:v for a,v in c.items() if a!="data"}
    report.update(columns={})
    for name,values in c["data"].items():
        entry={"length":len(values)}
        try:
            a=np.asarray(values,dtype=float)
            valid=a[np.isfinite(a)]
            if len(valid):
                entry.update(minimum=float(valid.min()),maximum=float(valid.max()),missing=int(a.size-valid.size))
        except (TypeError,ValueError):
            pass
        report["columns"][name]=entry
    report.update(exported=["svg","pdf","png"],review="Check units, meaning, overlap and scientific claims against the source.")
    Path(str(out)+".audit.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec",nargs="?",type=Path)
    p.add_argument("--list",action="store_true")
    p.add_argument("--demo",choices=CATALOG)
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.list:
        for key,(section,title) in CATALOG.items():
            print(f"{key:20} {section} / {title}")
    elif not a.out or bool(a.spec)==bool(a.demo):
        p.error("Choose either a JSON file or --demo KIND and set --out PREFIX")
    else:
        c=demo(a.demo) if a.demo else read(a.spec)
        render(c,a.out)
        if a.demo:
            Path(str(a.out)+".json").write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding="utf-8")
        print("Rendered",c["kind"],a.out)

if __name__=="__main__":
    main()
