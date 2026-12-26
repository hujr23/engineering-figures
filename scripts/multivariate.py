"""Association, multivariate and signal plots."""
from figure_style import BLUE,RED,GREEN,INK,PALETTE,plt
from chart_data import require,increasing
from fields import colorbar
from cartesian import categories
import numpy as np

def relation(a,c,x,ys,names,col):
    k=c["kind"]
    X,Y=c["xlabel"],c["ylabel"]
    fig=a.figure
    cm=c.get("cmap","viridis")
    if k in ("scatter_matrix","parallel","correlation","ternary"):
        n=len(ys)
        require(n>=2,"At least two columns")
        if k=="correlation":
            require(np.all(np.ptp(ys,axis=1)>0),"Correlation undefined for constant columns")
            p=a.imshow(np.corrcoef(ys),cmap="RdBu_r",vmin=-1,vmax=1)
            colorbar(a,p,"Pearson r")
            a.set_xticks(range(n),names)
            a.set_yticks(range(n),names)
        elif k=="scatter_matrix":
            a.remove()
            grid=fig.subplots(n,n,squeeze=False)
            for (i,j),b in np.ndenumerate(grid):
                if i==j:
                    b.hist(ys[i],bins="auto",color=BLUE)
                else:
                    b.scatter(ys[j],ys[i],s=6,c=GREEN)
                b.tick_params(labelsize=7,labelbottom=i==n-1,labelleft=j==0)
                if j==0:
                    b.set_ylabel(names[i])
                if i==n-1:
                    b.set_xlabel(names[j])
        elif k=="parallel":
            span=np.ptp(ys,axis=1)
            require(np.all(span>0),"Cannot min-max scale a constant variable")
            a.plot((ys-ys.min(axis=1)[:,None])/span[:,None],lw=.85,color=BLUE,alpha=.34)
            a.set_xticks(range(n),names)
            a.grid(axis="x")
            return "","Min–max scaled value"
        else:
            require(n==3 and (ys>=0).all() and (ys.sum(axis=0)>0).all(),"Need three nonnegative components")
            if c.get("closure")!="normalize":
                require(np.allclose(ys.sum(axis=0),c.get("total",1.)),"Composition does not close")
            vertices=np.array([[0,0],[1,0],[.5,np.sqrt(3)/2]])
            p=(ys/ys.sum(axis=0)).T@vertices
            a.plot(*vertices[[0,1,2,0]].T,c=INK)
            for j in range(3):
                for f in [.2,.4,.6,.8]:
                    ends=f*vertices[j]+(1-f)*np.delete(vertices,j,axis=0)
                    a.plot(*ends.T,c="#DAE3E9",lw=.65)
                v=vertices[j]
                a.text(v[0],v[1]+(.04 if j==2 else -.055),names[j],ha="center")
            a.scatter(*p.T,c=BLUE,s=16,alpha=.8)
            a.set_aspect("equal")
            a.set_ylim(-.1,1)
            a.axis("off")
        return "",""
    require(len(ys)==1,"Specify one Y column")
    y=ys[0]
    if k in ("regression","residual"):
        require(np.ptp(x)>0 and len(x)>2,"Need at least three points and variation in X")
        m,b=np.polyfit(x,y,1)
        if k=="regression":
            a.scatter(x,y,c=BLUE,s=12,alpha=.62)
            lim=np.array([x.min(),x.max()])
            a.plot(lim,m*lim+b,color=RED,label=f"y = {m:.3g}x {b:+.3g}")
        else:
            a.scatter(m*x+b,y-(m*x+b),c=BLUE,s=12,alpha=.62)
            a.axhline(0,c=RED,ls="--")
            return "Fitted · "+Y,"Residual · "+Y
    elif k=="agreement":
        require(len(x)>1,"Need pairs")
        diff=y-x
        a.scatter((y+x)/2,diff,c=BLUE,s=12,alpha=.56)
        for j in (-1,0,1):
            a.axhline(diff.mean()+j*1.96*diff.std(ddof=1),color=RED,ls="--" if j else "-")
        return f"Pair mean ({c['unit']})",f"{names[0]} − {c['x']} ({c['unit']})"
    elif k=="marginal":
        a.remove()
        gs=fig.add_gridspec(2,2,width_ratios=[4,1],height_ratios=[1,4])
        b=fig.add_subplot(gs[1,0])
        top=fig.add_subplot(gs[0,0],sharex=b)
        side=fig.add_subplot(gs[1,1],sharey=b)
        b.scatter(x,y,c=BLUE,s=9,alpha=.55)
        top.hist(x,bins="auto",color=GREEN)
        side.hist(y,bins="auto",orientation="horizontal",color=GREEN)
        top.tick_params(labelbottom=False)
        side.tick_params(labelleft=False)
        b.set(xlabel=X,ylabel=Y)
    elif k in ("hist2d","hexbin"):
        if k=="hist2d":
            p=a.hist2d(x,y,bins=c.get("bins",22),cmap=cm,cmin=1)[-1]
        else:
            p=a.hexbin(x,y,gridsize=c.get("bins",20),mincnt=1,cmap=cm)
        colorbar(a,p,"Count")
    elif k=="quiver":
        a.quiver(x,y,col("u"),col("v"),angles="xy",scale_units="xy",scale=c.get("scale",1),color=BLUE)
        a.set_aspect("equal")
        a.margins(.16)
    else:
        import matplotlib.tri as tri
        t=tri.Triangulation(x,y,triangles=c.get("triangles"))
        if k=="triangulation":
            a.triplot(t,color=BLUE,lw=.72,marker=".",ms=3)
        elif k=="tricontour":
            p=a.tricontour(t,col("z"),colors=BLUE,levels=c.get("levels",9))
            a.clabel(p)
            a.set_title(c["zlabel"])
        elif k=="tricontourf":
            p=a.tricontourf(t,col("z"),cmap=cm,levels=c.get("levels",12))
            colorbar(a,p,c["zlabel"])
        else:
            raise ValueError(k)
    return X,Y

def combo(a,c,x,ys,names,col):
    k=c["kind"]
    X,Y=c["xlabel"],c["ylabel"]
    fig=a.figure
    if k=="bar_line":
        return categories(a,c,x,ys,names,col)
    if k in ("dual_y","dual_x","nyquist","bode"):
        require(len(ys)==2,"Specify two series")
    elif k not in ("panel","facets"):
        require(len(ys)==1,"Specify one series")
    if k in ("dual_y","dual_x"):
        right=k=="dual_y"
        ax2=a.twinx() if right else a.twiny()
        a.plot(x,ys[0],color=BLUE)
        ax2.plot(x if right else col("x2"),ys[1],color=RED,ls="--")
        (ax2.set_ylabel if right else ax2.set_xlabel)(c["rightlabel" if right else "toplabel"],color=RED)
        which="y" if right else "x"
        ax2.tick_params(axis=which,colors=RED)
        a.tick_params(axis=which,colors=BLUE)
        (a.yaxis if right else a.xaxis).label.set_color(BLUE)
    elif k in ("panel","facets","bode"):
        a.remove()
        n=len(ys)
        row=k=="facets"
        grid=fig.subplots(1 if row else n,n if row else 1,sharex=True,sharey=row,squeeze=False)
        if k=="bode":
            h=ys[0]+1j*ys[1]
            increasing(x)
            require(x.min()>0 and np.min(abs(h))>0,"Bode needs positive frequency and nonzero magnitude")
            ys=[20*np.log10(abs(h)),np.rad2deg(np.unwrap(np.angle(h)))]
            names=["Gain (dB)","Phase (°)"]
        for j,(b,y) in enumerate(zip(grid.ravel(),ys)):
            if k=="bode":
                b.set_xscale("log")
            b.plot(x,y,color=PALETTE[j%len(PALETTE)])
            if k=="bode":
                b.set_ylabel(names[j])
            else:
                b.set_title(names[j],loc="left",size=c.get("font_pt",10))
        fig.supxlabel(X,fontsize=c.get("font_pt",10))
        if Y and k!="bode":
            fig.supylabel(Y,fontsize=c.get("font_pt",10))
    elif k=="nyquist":
        a.plot(*ys,c=BLUE)
        a.scatter([ys[0,0]],[ys[1,0]],color=RED,label="First sample")
        a.axhline(0,c=INK,lw=.65)
        a.axvline(0,c=INK,lw=.65)
        a.set_aspect("equal",adjustable="datalim")
        return "Re(H)","Im(H)"
    elif k=="zoom":
        lo,hi=c["window"]
        mask=(x>=lo)&(x<=hi)
        require(mask.sum()>=2,"Select at least two points")
        a.plot(x,ys[0],c=BLUE)
        b=a.inset_axes(c.get("inset",[.08,.59,.34,.34]))
        b.plot(x[mask],ys[0,mask],"o-",c=BLUE,ms=3)
        b.tick_params(labelsize=7)
        a.indicate_inset_zoom(b,edgecolor=INK)
    elif k in ("spectrogram","periodogram"):
        increasing(x,True)
        fs=1/(x[1]-x[0])
        unit=c["unit"]
        if k=="periodogram":
            signal=ys[0]-ys[0].mean()
            n=len(signal)
            v=abs(np.fft.rfft(signal))**2/(n*fs)
            v[1:(-1 if n%2==0 else None)]*=2
            a.plot(np.fft.rfftfreq(n,1/fs),v,c=BLUE,lw=.8)
            return "Frequency (Hz)",f"PSD [({unit})²/Hz]"
        n=c["nfft"]
        require(4<=n<=len(x),"Choose NFFT within signal")
        *_,p=a.specgram(ys[0],NFFT=n,Fs=fs,noverlap=n//2,xextent=(x[0],x[-1]),scale="linear",cmap="magma")
        colorbar(a,p,f"PSD [({unit})²/Hz]")
        return X,"Frequency (Hz)"
    elif k=="sticks":
        a.vlines(x,0,ys[0],color=BLUE,lw=1.6)
    elif k in ("spectrum","chromatogram"):
        a.plot(x,ys[0],color=BLUE)
        if k=="chromatogram":
            for peak in c.get("peaks",[]):
                j=np.argmin(abs(x-peak))
                require(abs(x[j]-peak)<=c["tolerance"],"Peak outside tolerance")
                a.annotate(f"{peak:g}",(x[j],ys[0,j]),xytext=(0,7),textcoords="offset points",ha="center")
            a.margins(y=.13)
    else:
        raise ValueError(k)
    return X,Y
