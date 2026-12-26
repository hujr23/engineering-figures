"""Data-driven chart layouts for measured curves and category comparisons."""
from figure_style import BLUE,RED,GREEN,INK,PALETTE
from chart_data import require,errors,share,increasing
from fields import colorbar
import numpy as np
from matplotlib.ticker import PercentFormatter

def curves(a,c,x,ys,names,col):
    k=c["kind"]
    y=ys[0]
    if k not in ("line","line_symbol","scatter","step","between","stack_area","percent_area","waterfall2d"):
        require(len(ys)==1,"Use one Y column with this recipe")
    if k in ("loglog","semilogx"):
        require(x.min()>0,"Log X requires positive data")
        a.set_xscale("log")
    if k in ("loglog","semilogy"):
        require(y.min()>0,"Log Y requires positive data")
        a.set_yscale("log")
    if k in ("area","stack_area","percent_area","between","band"):
        increasing(x)
    if k in ("bubble","color_scatter"):
        z=col("z")
        if k=="bubble":
            require(z.min()>=0 and z.max()>0,"Bubble areas require nonnegative magnitudes")
        p=a.scatter(x,y,s=240*z/z.max() if k=="bubble" else 34,c=z,cmap=c.get("cmap","viridis"))
        colorbar(a,p,c["zlabel"])
    elif k=="stem":
        a.stem(x,y,basefmt="k-")
    elif k.endswith("_error") or k=="band":
        err=errors(k,col,y)
        if k=="band":
            a.fill_between(x,col("low"),col("high"),color=BLUE,alpha=.2,label=c["meaning"])
            a.plot(x,y,color=BLUE)
        else:
            a.errorbar(x,y,**err,fmt="o",ms=4,c=BLUE,capsize=2.8,elinewidth=.96,label=c["meaning"])
    elif k=="between":
        require(len(ys)==2,"Use two Y columns")
        a.fill_between(x,*ys,color=GREEN,alpha=.18)
        for j,b in enumerate(ys):
            a.plot(x,b,c=PALETTE[j],label=names[j])
    elif k=="area":
        a.fill_between(x,0,y,alpha=.36,color=BLUE)
        a.plot(x,y,c=BLUE)
    elif k in ("stack_area","percent_area"):
        require((ys>=0).all(),"Stack nonnegative values only")
        a.stackplot(x,share(ys) if k=="percent_area" else ys,colors=PALETTE,labels=names,alpha=.88)
        a.margins(x=0,y=0)
        if k=="percent_area":
            a.yaxis.set_major_formatter(PercentFormatter())
            return c["xlabel"],"Share"
    else:
        for j,b in enumerate(ys):
            label=names[j] if len(ys)>1 else None
            color=PALETTE[j%len(PALETTE)]
            if k=="scatter":
                a.scatter(x,b,s=21,label=label,color=color)
            elif k=="step":
                a.step(x,b,where=c.get("where","post"),color=color,label=label)
            else:
                if k=="waterfall2d":
                    b=b+j*c["offset"]
                a.plot(x,b,lw=1.6,marker="os^D"[j%4] if k=="line_symbol" else None,
                       ms=4,mfc="white",ls=["-","--","-.",":"][j%4],c=color,label=label)
        if k=="waterfall2d":
            return c["xlabel"],c["ylabel"]+f" + offset ({c['offset']:g}/trace)"
    return c["xlabel"],c["ylabel"]

def categories(a,c,x,ys,names,col):
    k=c["kind"]
    X,Y=c["xlabel"],c["ylabel"]
    y=ys[0]
    m=len(ys)
    t=np.arange(len(x))
    if k in ("column","bar","pareto","bridge","lollipop","pie","donut"):
        require(m==1,"One value per category")
    if k in ("gantt","float_column","float_bar","dumbbell","slope","bar_line"):
        require(m==2,"Two Y columns required")
    if k in ("pie","donut","nested_donut"):
        require(np.min(ys)>=0 and np.sum(ys)>0,"Positive total and nonnegative parts required")
        colors=[PALETTE[j%len(PALETTE)] for j in t]
        width=1 if k=="pie" else .43
        _,_,percent_texts=a.pie(ys.sum(axis=0),labels=x,startangle=90,colors=colors,autopct="%.1f%%",pctdistance=.79 if width<1 else .66,
              textprops={"fontsize":9},wedgeprops=dict(width=width,ec="white"))
        for label in percent_texts:
            label.set_color("white")
        if k=="nested_donut":
            require(m>1,"Nested ring requires at least two components")
            from matplotlib.colors import to_rgb
            colors2=[1-(1-np.array(to_rgb(v)))*s for v in colors for s in np.linspace(1,.28,m)]
            rings,_=a.pie(ys.T.ravel(),radius=.57,startangle=90,colors=colors2,
                          wedgeprops=dict(width=.32,ec="white"))
            a.legend(rings[:m],names,loc="center left",bbox_to_anchor=(1.1,.5))
        return "",""
    if k=="slope":
        for j,b in enumerate(ys.T):
            a.plot([0,1],b,"o-",color=PALETTE[j%len(PALETTE)],label=x[j],ms=4)
        a.set_xticks([0,1],names)
        a.set_xlim(-.08,1.5)
        a.legend(loc="center right")
        return "",Y
    horizontal=k in {"bar","group_bar","stack_bar","percent_bar","float_bar","dumbbell","gantt","diverging"}
    def bars(pos,values,base=0,width=.68,**kw):
        if horizontal:
            return a.barh(pos,values,height=width,left=base,**kw)
        return a.bar(pos,values,width=width,bottom=base,**kw)
    if k in ("bar","column","bar_line"):
        bars(t,y,color=BLUE,label=names[0] if k=="bar_line" else None)
        if k=="bar_line":
            r=a.twinx()
            r.plot(t,ys[1],"o-",color=RED,ms=5)
            r.set_ylabel(c["rightlabel"],color=RED)
            r.tick_params(axis="y",colors=RED,left=False)
            a.tick_params(axis="y",colors=BLUE,right=False)
            Y=names[0]+" · "+Y
            a.legend(loc="upper left",bbox_to_anchor=(0,1.13))
    elif k.startswith("group"):
        for j,b in enumerate(ys):
            bars(t+(j-(m-1)/2)*.8/m,b,width=.79/m,label=names[j],color=PALETTE[j%len(PALETTE)])
    elif k in ("diverging","stack_column","stack_bar","percent_column","percent_bar"):
        require(m>=2,"Stack requires contributions")
        if k!="diverging":
            require(np.min(ys)>=0,"Use diverging for signed contributions")
        if k.startswith("percent"):
            ys=share(ys)
            Y="Share"
            (a.xaxis if horizontal else a.yaxis).set_major_formatter(PercentFormatter())
        pos,neg=np.zeros(len(t)),np.zeros(len(t))
        for j,b in enumerate(ys):
            bars(t,b,base=np.where(b>=0,pos,neg),color=PALETTE[j%len(PALETTE)],label=names[j])
            pos+=np.maximum(b,0)
            neg+=np.minimum(b,0)
        if k=="diverging":
            a.axvline(0,color=INK,lw=.8)
    elif k in ("float_bar","float_column","gantt"):
        require((ys[1]>=y).all(),"End must be at least start")
        bars(t,ys[1]-y,base=y,color=BLUE)
        if k=="gantt":
            a.invert_yaxis()
            a.grid(axis="x",color="#D6DFE4")
    elif k=="lollipop":
        a.vlines(t,0,y,colors=BLUE)
        a.scatter(t,y,c=BLUE,s=46)
    elif k=="dumbbell":
        a.hlines(t,y,ys[1],colors="#A5B9C4",lw=2.5)
        for j,b in enumerate(ys):
            a.scatter(b,t,c=PALETTE[j],label=names[j],zorder=3)
    elif k=="bridge":
        bottom=np.r_[0,y.cumsum()[:-1]]
        bars(t,y,base=bottom,color=np.where(y>=0,BLUE,RED))
        for j,h in enumerate(bottom[1:]):
            a.plot([j+.34,j+.66],[h,h],ls=":",color=INK)
        a.axhline(0,color=INK,lw=.8)
    elif k=="pareto":
        require(y.min()>=0 and y.sum()>0,"Use nonnegative amounts with positive total")
        idx=np.argsort(-y,kind="stable")
        x=np.array(x)[idx]
        bars(t,y[idx],color=BLUE)
        r=a.twinx()
        r.plot(t,y[idx].cumsum()*100/y.sum(),"o-",color=RED,ms=4)
        r.set_ylabel("Cumulative share",color=RED)
        r.set_ylim(0,106)
        r.yaxis.set_major_formatter(PercentFormatter(100))
        r.tick_params(axis="y",colors=RED,left=False)
    else:
        raise ValueError(k)
    if horizontal:
        a.set_yticks(t,x)
        return Y,X
    a.set_xticks(t,x)
    return X,Y
