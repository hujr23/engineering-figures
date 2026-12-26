"""Statistical displays. No imputation, implicit pooling or significance tests."""
from statistics import NormalDist
from figure_style import BLUE, RED, INK, PALETTE
from chart_data import require
import numpy as np
from matplotlib.ticker import PercentFormatter

def density(a,grid):
    h=np.std(a,ddof=1)*len(a)**(-.2)
    require(h>0,"KDE requires variable data")
    # Bound temporary allocation even with long instrument records.
    out=np.zeros_like(grid)
    for start in range(0,len(a),4096):
        out+=np.exp(-.5*((grid[:,None]-a[start:start+4096])/h)**2).sum(axis=1)
    return out/(len(a)*h*np.sqrt(2*np.pi))

def normal_scores(n):
    p=(np.arange(n)+.5)/n
    return p,np.array([NormalDist().inv_cdf(t) for t in p])

def distributions(ax,c,ys,names):
    k=c["kind"]
    X,Y=c["xlabel"],c["ylabel"]
    m=len(ys)
    require(all(len(a)>1 for a in ys),"Provide at least two observations in each sample")
    i=np.arange(m)
    colors=[PALETTE[j%len(PALETTE)] for j in i]
    if k.startswith("box") or k in {"notched","violin","raincloud","strip","mean_sd","mean_se"}:
        horizontal=k=="box_horizontal"
        if k in {"violin","raincloud"}:
            require(all(np.ptp(a)>0 for a in ys),"Constant sample")
            parts=ax.violinplot(ys.T,positions=i,showextrema=False,widths=.82)
            for j,body in enumerate(parts["bodies"]):
                body.set_facecolor(colors[j])
                body.set_edgecolor(colors[j])
                body.set_alpha(.58)
                if k=="raincloud":
                    points=body.get_paths()[0].vertices
                    points[:,0]=np.minimum(points[:,0],j)
        if k not in ("strip","mean_sd","mean_se"):
            b=ax.boxplot(ys.T,positions=i,orientation="horizontal" if horizontal else "vertical",patch_artist=True,manage_ticks=False,
                         notch=k=="notched",showfliers=k not in ("raincloud","box_points"),
                         widths=.16 if k in ("raincloud","violin") else .45,
                         medianprops=dict(color=INK,lw=1.6),flierprops=dict(markersize=3))
            for rect,color in zip(b["boxes"],colors):
                rect.set_facecolor(color)
                rect.set_alpha(.36)
        if k in ("raincloud","strip","box_points"):
            rng=np.random.default_rng(0)
            for j,a in enumerate(ys):
                left,right=(.11,.41) if k=="raincloud" else (-.22,.22)
                ax.scatter(j+rng.uniform(left,right,len(a)),a,s=7,color=colors[j],alpha=.55,linewidths=0)
        if k.startswith("mean"):
            for j,a in enumerate(ys):
                s=np.std(a,ddof=1)/(np.sqrt(len(a)) if k=="mean_se" else 1.)
                ax.errorbar(j,a.mean(),yerr=s,fmt="o",capsize=5,c=colors[j])
            Y+=" (mean ± "+k[5:].upper()+")"
        if horizontal:
            ax.set_yticks(i,names)
            return Y,X
        ax.set_xticks(i,names)
        ax.set_xlim(-.6,m-.4)
        return X,Y
    if k.startswith("hist"):
        density_scale=k in ("hist_density","hist_fit")
        edges=np.histogram_bin_edges(ys.ravel(),bins=c.get("bins","auto"))
        require(edges[0]<=ys.min() and edges[-1]>=ys.max(),"Bins exclude data")
        if k=="hist_step":
            for j,v in enumerate(ys):
                ax.stairs(np.histogram(v,edges)[0],edges,color=colors[j],lw=1.5,label=names[j])
        else:
            ax.hist(ys.T,bins=edges,alpha=.83,density=density_scale,cumulative=k=="hist_cumulative",
                    histtype="bar",label=names,color=colors,edgecolor="white")
        if k=="hist_fit":
            require(m==1,"Fit one distribution at a time")
            a=ys[0]
            s=np.std(a,ddof=1)
            require(s>0,"Constant sample")
            g=np.linspace(a.min(),a.max(),200)
            ax.plot(g,np.exp(-.5*((g-a.mean())/s)**2)/(s*np.sqrt(2*np.pi)),color=RED,label="Normal")
        return Y,"Density" if density_scale else "Cumulative count" if k=="hist_cumulative" else "Count"
    if k in ("kde","ridgeline"):
        pad=ys.std()*.75
        g=np.linspace(ys.min()-pad,ys.max()+pad,300)
        for j,a in enumerate(ys):
            f=density(a,g)
            base=j if k=="ridgeline" else 0
            h=.87*f/max(f) if k=="ridgeline" else f
            ax.fill_between(g,base,h+base,alpha=.27,color=colors[j])
            ax.plot(g,h+base,color=colors[j],label=names[j] if k=="kde" else None)
        if k=="ridgeline":
            ax.set_yticks(i,names)
        return Y,"Density" if k=="kde" else X
    if k in ("ecdf","exceedance"):
        for j,a in enumerate(ys):
            v,n=np.unique(a,return_counts=True)
            f=n.cumsum()/len(a)
            x=np.r_[np.nextafter(v[0],-np.inf),v]
            f=np.r_[0,f]
            ax.step(x,f if k=="ecdf" else 1-f,where="post",color=colors[j],label=names[j])
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        return Y,"P(X ≤ x)" if k=="ecdf" else "P(X > x)"
    if k=="qq_two":
        p=normal_scores(min(map(len,ys)))[0]
        a,b=[np.quantile(s,p) for s in ys]
        ax.scatter(a,b,c=BLUE,s=14)
        bounds=[min(a.min(),b.min()),max(a.max(),b.max())]
        ax.plot(bounds,bounds,"--",c=RED)
        return names[0]+" · "+Y,names[1]+" · "+Y
    require(m==1,"Use one sample for this probability display")
    a=np.sort(ys[0])
    require(np.std(a)>0,"Probability plot needs variation")
    p,z=normal_scores(len(a))
    if k=="qq":
        ax.scatter(z,a,s=11,c=BLUE)
        ax.plot(z,a.mean()+a.std(ddof=1)*z,color=RED)
        return "Standard normal quantile",Y
    if k=="pp":
        model=NormalDist(float(a.mean()),float(a.std(ddof=1)))
        ax.scatter([model.cdf(t) for t in a],p,s=10,c=BLUE)
        ax.plot([0,1],[0,1],"--",c=RED)
        return "Fitted normal CDF","Empirical probability"
    ticks=[.01,.05,.2,.5,.8,.95,.99]
    if k=="weibull":
        require(np.min(a)>0,"Weibull paper needs positive observations")
        ax.set_xscale("log")
        z=np.log(-np.log1p(-p))
        pos=np.log(-np.log1p(-np.array(ticks)))
    else:
        pos=[NormalDist().inv_cdf(t) for t in ticks]
    ax.scatter(a,z,c=BLUE,s=11)
    ax.set_yticks(pos,[f"{t:.0%}" for t in ticks])
    ax.grid(axis="y",color="#DEEAEE")
    return Y,"Weibull probability" if k=="weibull" else "Normal probability"
