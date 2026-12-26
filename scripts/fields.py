"""Matrix, unstructured, 3-D and polar displays."""
from figure_style import INK,BLUE,RED,GREEN,PALETTE,plt
from chart_data import require,grid,errors,increasing,wind_bins
import numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.ticker import PercentFormatter

def colorbar(a,p,label):
    a.figure.colorbar(p,ax=a,label=label,pad=.04,shrink=.82)

def field(a,c):
    k=c["kind"]
    x,y,z,*more=grid(c)
    X,Y=np.meshgrid(x,y)
    cmap=c.get("cmap","viridis")
    xl,yl,zl=[c[j+"label"] for j in "xyz"]
    norm={s:c[s] for s in ("vmin","vmax") if s in c}
    if k in ("profile","wall_section"):
        ix,iy=np.argmin(abs(x-c["cut_x"])),np.argmin(abs(y-c["cut_y"]))
        require(np.isclose(x[ix],c["cut_x"]) and np.isclose(y[iy],c["cut_y"]),"Use actual section coordinates")
    if k=="profile":
        fig=a.figure
        a.remove()
        gs=fig.add_gridspec(2,2,width_ratios=[3,1.2],height_ratios=[1.1,3])
        a=fig.add_subplot(gs[1,0])
        top=fig.add_subplot(gs[0,0],sharex=a)
        right=fig.add_subplot(gs[1,1],sharey=a)
        top.plot(x,z[iy,:],color=BLUE)
        right.plot(z[:,ix],y,color=RED)
        top.set_ylabel(zl)
        right.set_xlabel(zl)
        top.tick_params(labelbottom=False)
        right.tick_params(labelleft=False)
        a.pcolormesh(x,y,z,shading="nearest",cmap=cmap,**norm)
        for f,at,col in [(a.axvline,x[ix],RED),(a.axhline,y[iy],BLUE)]:
            f(at,c="white",lw=2.8)
            f(at,c=col,lw=1.4)
        a.set(xlabel=xl,ylabel=yl)
        return
    if k in ("matrix","heatmap","day_hour","image","contour","contourf","stream"):
        if k=="image":
            dx,dy=(x[1]-x[0])/2,(y[1]-y[0])/2
            p=a.imshow(z,extent=[x[0]-dx,x[-1]+dx,y[0]-dy,y[-1]+dy],
                       interpolation="nearest",origin="lower",cmap=c.get("cmap","gray"),**norm)
        elif k=="contour":
            p=a.contour(x,y,z,levels=c.get("levels",8),colors=BLUE,linewidths=.95)
            a.clabel(p,inline=True,fmt="%.2g")
            a.set_title(zl)
        elif k=="contourf":
            p=a.contourf(x,y,z,levels=c.get("levels",12),cmap=cmap,**norm)
        elif k=="stream":
            p=a.streamplot(x,y,z,more[0],color=np.hypot(z,more[0]),cmap=cmap,density=1).lines
        else:
            p=a.pcolormesh(x,y,z,shading="nearest",cmap=cmap,**norm)
            if k=="matrix":
                for (j,i),v in np.ndenumerate(z):
                    r,g,b,_=p.cmap(p.norm(v))
                    a.text(x[i],y[j],format(v,c.get("format",".2f")),ha="center",va="center",
                           color=INK if .21*r+.72*g+.07*b>.58 else "white")
        if k!="contour":
            colorbar(a,p,zl)
    elif k=="wireframe":
        a.plot_wireframe(X,Y,z,rcount=21,ccount=21,color=BLUE,lw=.66)
    elif k=="contour3d":
        a.contour3D(X,Y,z,levels=c.get("levels",18),cmap=cmap)
    elif k in ("bar3d","stack3d"):
        dx,dy=np.diff(x).min()*.73,np.diff(y).min()*.73
        base=np.zeros_like(z)
        if k=="stack3d":
            require((z>=0).all() and (more[0]>=0).all(),"Use nonnegative stacks")
        for j,layer in enumerate([z,*more]):
            a.bar3d((X-dx/2).ravel(),(Y-dy/2).ravel(),base.ravel(),dx,dy,layer.ravel(),
                    color=PALETTE[j],alpha=.88,label=c["labels"][j] if k=="stack3d" else None)
            base+=layer
    else:
        if k=="island":
            require(z.min()<c["threshold"]<z.max(),"Island threshold outside field")
            z=np.where(z>=c["threshold"],z,np.nan)
            a.set_zlim(c["threshold"],np.nanmax(z))
        edge=INK if k=="mesh_surface" else "none"
        a.plot_surface(X,Y,z,cmap=cmap,linewidth=.36,edgecolor=edge,
                       rcount=len(y),ccount=len(x),**norm)
        if k=="surface_floor":
            floor=z.min()-.38*np.ptp(z)
            a.contourf(X,Y,z,zdir="z",offset=floor,cmap=cmap,alpha=.78,**norm)
            a.set_zlim(floor,z.max())
        if k=="wall_section":
            a.plot(x,z[iy,:],zs=y[-1],zdir="y",c=BLUE,lw=2)
            a.plot(y,z[:,ix],zs=x[0],zdir="x",c=RED,lw=2)
            a.plot(x,y[iy]*np.ones_like(x),z[iy,:],c=BLUE,ls="--")
            a.plot(x[ix]*np.ones_like(y),y,z[:,ix],c=RED,ls="--")
            a.set_title(f"x = {x[ix]:.3g}     ·     y = {y[iy]:.3g}",size=10)
    a.set(xlabel=xl,ylabel=yl)
    if hasattr(a,"set_zlabel"):
        a.set_zlabel(zl)

def space(a,c,x,ys,names,col):
    k=c["kind"]
    y=ys[0]
    if k in ("ribbon3d","wall3d","waterfall3d"):
        increasing(x)
        m=len(ys)
        for j,v in enumerate(ys):
            color=PALETTE[j%len(PALETTE)]
            if k=="wall3d":
                verts=[(x[0],0),*zip(x,v),(x[-1],0)]
                p=PolyCollection([verts],facecolors=color,alpha=.57)
                a.add_collection3d(p,zs=j,zdir="y")
            elif k=="ribbon3d":
                X,Y=np.meshgrid(x,[j-.22,j+.22])
                a.plot_surface(X,Y,np.tile(v,(2,1)),color=color,ccount=len(x),alpha=.86)
            a.plot(x,np.repeat(j,len(x)),v,color=color,lw=1.6)
        a.set(xlabel=c["xlabel"],yticks=range(m),yticklabels=names,zlabel=c["ylabel"],ylim=(-.4,m-.6))
        if k=="wall3d":
            a.set_zlim(min(0,ys.min()),max(0,ys.max()))
        return
    require(len(ys)==1,"Specify one y and one z column")
    z=col("z")
    if k=="scatter3d":
        a.scatter(x,y,z,c=z,cmap=c.get("cmap","viridis"),s=20)
    elif k=="trajectory3d":
        a.plot(x,y,z,c=BLUE,lw=1.8)
    elif k=="error3d":
        a.errorbar(x,y,z,**errors(k,col,z),fmt="o",ms=4,c=BLUE,capsize=2)
    elif k=="stem3d":
        a.stem(x,y,z,basefmt=" ")
    elif k=="quiver3d":
        a.quiver(x,y,z,col("u"),col("v"),col("w"),color=BLUE)
    elif k=="trisurf":
        a.plot_trisurf(x,y,z,triangles=c.get("triangles"),cmap=c.get("cmap","viridis"),lw=.24,edgecolor=INK)
    else:
        raise ValueError(k)
    a.set(xlabel=c["xlabel"],ylabel=c["ylabel"],zlabel=c["zlabel"])

def polar(a,c,x,ys,names,col):
    k=c["kind"]
    if k in ("rose","windrose","radar"):
        a.set_theta_zero_location("N")
        a.set_theta_direction(-1)
    a.tick_params(axis="x",pad=7)
    a.grid(color="#D7E0E7")
    if k in ("rose","windrose"):
        n=c["sectors"]
        bins=c.get("bins")
        require(len(ys)==int(k=="windrose"),"Use direction only for rose, direction plus speed for windrose")
        table,calm=wind_bins(x,n,ys[0] if len(ys) else None,bins)
        bottom=np.zeros(n)
        for j,row in enumerate(table):
            label=None
            if k=="windrose":
                label=(f"{bins[j]:g}–<{bins[j+1]:g}" if j+1<len(bins) else f"≥ {bins[j]:g}")+" "+c["unit"]
            a.bar(np.arange(n)*2*np.pi/n,row,bottom=bottom,width=1.8*np.pi/n,
                  color=PALETTE[j%len(PALETTE)],label=label,ec="white",lw=.45)
            bottom+=row
        a.set_xticks(np.arange(8)*np.pi/4,["N","NE","E","SE","S","SW","W","NW"])
        step=next((x for x in [.1,.2,.5,1,2,5,10,20,25,50] if x*4>=bottom.max()),25)
        count=max(1,int(np.ceil(bottom.max()/step)))
        a.set_ylim(0,step*count*1.06)
        a.set_yticks(np.arange(1,count+1)*step)
        a.yaxis.set_major_formatter(PercentFormatter(100,decimals=int(step<1)))
        a.set_rlabel_position(164)
        a.tick_params(axis="y",labelsize=8)
        for txt in a.get_yticklabels():
            txt.set_bbox(dict(facecolor="white",pad=.4,edgecolor="none",alpha=.86))
        if k=="windrose":
            a.legend(loc="center left",bbox_to_anchor=(1.13,.5),title=f"Calm < {bins[0]:g} {c['unit']}\n{calm:.1f}%")
        return
    require((ys>=0).all(),"Radii must be nonnegative")
    if k=="radar":
        require(len(x)>=3 and np.max(ys)<=c["rmax"],"Radar axes require comparable scores in [0,rmax]")
        t=np.arange(len(x))*2*np.pi/len(x)
        a.set_xticks(t,x)
        a.set_ylim(0,c["rmax"])
        for j,v in enumerate(ys):
            color=PALETTE[j%len(PALETTE)]
            a.plot(np.r_[t,2*np.pi],np.r_[v,v[0]],c=color,marker="o",ms=3,label=names[j])
            a.fill(t,v,color=color,alpha=.09)
        a.legend(loc="center left",bbox_to_anchor=(1.13,.5))
    else:
        require(len(ys)==1,"Use one radius column")
        t=np.deg2rad(x)
        if k=="polar":
            a.plot(t,ys[0],c=BLUE)
        elif k=="polar_scatter":
            a.scatter(t,ys[0],s=13,c=BLUE)
        else:
            a.bar(t,ys[0],width=np.deg2rad(c.get("width_deg",300/len(x))),color=BLUE)
        a.set_title(c["ylabel"],size=10,pad=12)
