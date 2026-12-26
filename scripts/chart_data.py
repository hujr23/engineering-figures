"""Column mapping and preflight checks shared by both renderers."""
from pathlib import Path
import json
from plot import read_table,numbers
from recipes import CATALOG, GRID
import numpy as np

def require(test, msg):
    if not test:
        raise ValueError(msg)

def read(path):
    path=Path(path)
    c=json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(c["data"],str):
        c["data"]=read_table(path.parent/c["data"],c.get("sheet"))
    return c

def increasing(x, regular=False):
    require(len(x)>1 and np.isfinite(x).all() and np.all(np.diff(x)>0),"Use increasing coordinates")
    if regular:
        require(np.allclose(np.diff(x),x[1]-x[0],rtol=1e-6,atol=1e-12),"Use a regular grid or sampling interval")

def grid(c):
    d=c["data"]
    mode=c.get("grid","arrays")
    fields=["u","v"] if c["kind"]=="stream" else ["z","z2"] if c["kind"]=="stack3d" else ["z"]
    if mode=="wide":
        require(len(fields)==1,"Use arrays or XYZ for multiple grids")
        n=c.get("y",next(iter(d)))
        names=[a for a in d if a!=n]
        x=numbers(names,"X headers")
        y=numbers(d[n],n)
        layers=[np.column_stack([numbers(d[a],a) for a in names])]
    elif mode=="xyz":
        xx,yy=[numbers(d[c.get(a,a)],a) for a in ["x","y"]]
        x,ix=np.unique(xx,return_inverse=True)
        y,iy=np.unique(yy,return_inverse=True)
        require(len(xx)==len(yy)==len(x)*len(y) and len(set(zip(ix,iy)))==len(xx),
                "Grid requires one row per (x,y). Check missing/duplicate pairs or use tricontour/trisurf.")
        layers=[]
        for a in fields:
            z=np.empty((len(y),len(x)))
            vals=numbers(d[c.get(a,a)],a)
            require(len(vals)==len(xx),"Wrong XYZ length")
            z[iy,ix]=vals
            layers.append(z)
    else:
        require(mode=="arrays","grid: arrays, wide or xyz")
        x,y=[numbers(d[c.get(a,a)],a) for a in ["x","y"]]
        layers=[np.asarray(d[c.get(a,a)],dtype=float) for a in fields]
    for coord in [x,y]:
        increasing(coord,c["kind"] in {"image","stream"})
    for z in layers:
        require(z.shape==(len(y),len(x)) and np.isfinite(z).all(),"Expected finite rows Y by columns X")
    return x,y,*layers

def columns(c):
    d=c["data"]
    k=c["kind"]
    names=c.get("ys",[])
    require(isinstance(names,list) and len(set(names))==len(names),"ys must be a list of distinct column names")
    require(names or k=="rose","Missing ys")
    def col(key):
        name=c.get(key,key)
        a=numbers(d[name],name)
        if names and len(a)!=len(d[names[0]]):
            raise ValueError("Different column lengths: "+name)
        return a
    cats=CATALOG[k][0]=="类别与构成" or k in ("radar","bar_line")
    if cats:
        x=[str(a) if a is not None else "" for a in d[c["x"]]]
        require(all(s.strip() for s in x) and len(set(x))==len(x),"Use distinct, nonempty categories")
    else:
        x=col("x") if "x" in c else None
    ys=[numbers(d[n],n,k in {"line","line_symbol","step","scatter"}) for n in names]
    if k=="qq_two":
        require(len(ys)==2,"Two samples required")
        return x,ys,names,col
    if ys:
        require(all(len(y)>0 and np.isfinite(y).any() and len(y)==len(ys[0]) for y in ys),"Empty or unequal series")
        require(x is None or len(x)==len(ys[0]),"X and Y must have equal length")
    if k.endswith("_error") or k in {"band","error3d"}:
        require(str(c.get("meaning","")).strip(),"Document the definition of uncertainty in meaning")
    return x,np.asarray(ys),names,col

def share(y):
    s=y.sum(axis=0)
    require((y>=0).all() and (s>0).all(),"Percentages require nonnegative components with positive totals")
    return y*100/s

def errors(k,col,y):
    err={}
    for a in ("x","y","z"):
        if k in (a+"_error","xy_error" if a!="z" else "error3d"):
            e=col(a+"err")
            require((e>=0).all(),"Error magnitudes must be nonnegative")
            err[a+"err"]=e
    if k in ("band","asym_error"):
        lo,hi=col("low"),col("high")
        require(np.all(lo<=y) and np.all(y<=hi),"Bounds must bracket the center")
        err["yerr"]=np.stack([y-lo,hi-y])
    return err

def wind_bins(theta,n,speed=None,bins=None):
    require(isinstance(n,int) and 4<=n<=72,"Set 4 to 72 sectors")
    require(len(theta)>0 and np.all((theta>=0)&(theta<=360)),"Directions must lie in [0,360] degrees")
    index=np.floor((theta+180/n)%360/(360/n)).astype(int)%n
    if speed is None:
        return np.bincount(index,minlength=n)[None,:]*100/len(theta),0.
    bins=np.asarray(bins,dtype=float)
    increasing(bins)
    require(bins[0]>=0 and np.all(speed>=0) and len(theta)==len(speed),"Invalid speed data")
    j=np.searchsorted(bins,speed,side="right")-1
    table=np.zeros((len(bins),n))
    np.add.at(table,(j[j>=0],index[j>=0]),1)
    return table*100/len(theta),100*np.mean(j<0)
