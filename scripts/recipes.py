"""Executable catalog. Every fixture is synthetic and editable."""
import figure_style  # activate optional private libraries before importing NumPy
import numpy as np

CATALOG = {}
def family(section, items):
    for item in items.split():
        key, title = item.split("=")
        if key in CATALOG:
            raise ValueError(key)
        CATALOG[key] = (section, title)

family("曲线与误差", """
line=折线 line_symbol=点线 scatter=散点 step=阶梯 stem=针状 bubble=气泡
color_scatter=色标散点 x_error=X误差棒 y_error=Y误差棒 xy_error=XY误差棒
asym_error=非对称误差棒 band=区间带 between=曲线间填充 area=面积
stack_area=堆叠面积 percent_area=百分比堆叠面积 waterfall2d=二维偏移瀑布
semilogx=单对数X semilogy=单对数Y loglog=双对数
""")
family("类别与构成", """
column=柱状 bar=水平条形 group_column=分组柱状 group_bar=分组条形
stack_column=堆叠柱状 stack_bar=堆叠条形 percent_column=百分比堆叠柱
percent_bar=百分比堆叠条 diverging=正负堆叠 float_column=浮动柱
float_bar=浮动条 gantt=甘特图 lollipop=棒棒糖 dumbbell=哑铃
slope=斜率对比 bridge=增减瀑布 pareto=帕累托 pie=饼图 donut=环形
nested_donut=分层环图
""")
family("统计分布", """
box=箱线 box_horizontal=水平箱线 notched=缺口箱线 box_points=箱线叠原始点
violin=小提琴 raincloud=雨云 strip=抖动散点 mean_sd=均值与样本标准差
mean_se=均值与标准误 histogram=频数直方 hist_density=密度直方
hist_step=轮廓直方 hist_cumulative=累积直方 hist_fit=直方与正态拟合
kde=核密度 ridgeline=山峦密度 ecdf=经验分布 exceedance=超越概率
qq=正态Q–Q qq_two=双样本Q–Q pp=正态P–P probability=正态概率纸
weibull=威布尔概率纸
""")
family("关联与多变量", """
regression=线性拟合 residual=拟合残差 agreement=一致性分析
hist2d=二维频数 hexbin=六边形分箱 marginal=散点与边际分布
correlation=相关系数矩阵 scatter_matrix=散点矩阵 parallel=平行坐标
ternary=三元图 triangulation=三角网 tricontour=散点等高线
tricontourf=散点填色等高线 quiver=二维矢量场
""")
family("矩阵与场", """
heatmap=热图 matrix=带数值矩阵 image=图像图 contour=等高线
contourf=填色等高线 profile=场与正交剖面 stream=流线图
day_hour=逐日逐时热图
""")
family("方向与极坐标", """
polar=极坐标线 polar_scatter=极坐标散点 polar_bar=极坐标柱
radar=雷达图 rose=方位频率玫瑰 windrose=分风速风玫瑰
""")
family("三维", """
scatter3d=三维散点 trajectory3d=三维轨迹 error3d=三维误差棒
stem3d=三维针状 trisurf=不规则三角曲面 quiver3d=三维矢量场
surface=三维曲面 wireframe=三维网格 mesh_surface=带网格曲面
surface_floor=曲面与底面等高线 wall_section=曲面与墙面剖线
island=阈值岛屿曲面 volcano=火山形地形曲面 contour3d=三维等高线
bar3d=三维柱 stack3d=三维堆叠柱 ribbon3d=三维带状
wall3d=三维墙形 waterfall3d=三维瀑布
""")
family("组合与专业", """
dual_y=双Y轴 dual_x=双X轴 bar_line=柱线组合 panel=纵向多面板
facets=分面比较 zoom=局部放大 spectrum=连续光谱 sticks=离散光谱
chromatogram=色谱 nyquist=奈奎斯特 bode=波特图
periodogram=功率谱密度 spectrogram=时频谱
""")
GRID = {k for k,(g,_) in CATALOG.items() if g=="矩阵与场"} | {
    "surface","wireframe","mesh_surface","surface_floor","wall_section",
    "island","volcano","contour3d","bar3d","stack3d"}
SPACE = {k for k,(g,_) in CATALOG.items() if g=="三维"}
POLAR = {k for k,(g,_) in CATALOG.items() if g=="方向与极坐标"}

def lists(d):
    return {k:np.asarray(a).tolist() for k,a in d.items()}

def demo(k):
    group = CATALOG[k][0]
    rng = np.random.default_rng(432)
    c = dict(kind=k, synthetic=True, width_mm=154, height_mm=100, font_pt=10, dpi=300)
    def put(data, x=None, ys=(), xlabel="", ylabel="", **kw):
        c.update(data=lists(data),ys=list(ys),xlabel=xlabel,ylabel=ylabel,**kw)
        if x is not None:
            c["x"]=x
        return c
    if k in GRID:
        n = 6 if k in {"matrix","bar3d","stack3d"} else 35
        x = np.linspace(-3,3,n)
        y = np.linspace(-2,2,n)
        if k=="day_hour":
            x,y = np.arange(24),np.arange(1,15)
        u,v = np.meshgrid(x,y)
        z = 1.3*np.exp(-.5*(u-1)**2-(v-.4)**2)+.85*np.exp(-(u+1.35)**2-.7*(v+.5)**2)
        d = dict(x=x,y=y,z=z)
        if k=="stream":
            d.update(u=-v+.3,v=u+.4)
            d.pop("z")
        if k=="stack3d":
            d.update(z2=.4*np.exp(-.2*(u**2+v**2)))
            c.update(labels=["Base","Reserve"])
        if k=="day_hour":
            d.update(z=27+4*np.sin((u-9)*np.pi/12)+rng.normal(0,.6,u.shape))
            return put(d,xlabel="Hour of day",ylabel="Day",zlabel="Temperature (°C)")
        if k=="volcano":
            r = np.sqrt((u/1.3)**2+v**2)
            d.update(z=np.exp(-2*(r-.83)**2)*(1+.04*np.cos(5*u)))
        if k=="island":
            c["threshold"]=.46
        if k in ("profile","wall_section"):
            c.update(cut_x=float(x[22]), cut_y=float(y[21]))
        return put(d,xlabel="x (m)",ylabel="y (m)",zlabel="Velocity (m/s)" if k=="stream" else "Height (m)")
    if group=="类别与构成" or k=="bar_line":
        d = {"Zone":list("ABCDEF"),"Base":[11,7,15,9,13,8],"Peak":[16,12,23,21,18,16],
             "Other":[6,3,5,7,8,4]}
        ys=["Base"]
        if k.startswith(("group","stack","percent")) or k in ("nested_donut","diverging"):
            ys=["Base","Peak","Other"]
        if k in ("float_column","float_bar","gantt","dumbbell","slope","bar_line"):
            ys=["Base","Peak"]
        if k=="diverging":
            d["Other"]=[-5,-2,-3,-7,-4,-6]
        if k=="bridge":
            d["Base"]=[13,-3,7,4,-6,3]
        if k=="gantt":
            d["Base"]=[0,2,5,8,10,12]
            d["Peak"]=[3,6,9,10,12,16]
        if k=="bar_line":
            c["rightlabel"]="Peak power (MW)"
        return put({i:d[i] for i in ["Zone",*ys]},"Zone",ys,"Task" if k=="gantt" else "Zone",
                   "Time (h)" if k=="gantt" else "Power (MW)")
    if group=="统计分布":
        ys=["A","B","C"]
        if k in {"hist_fit","qq","pp","probability","weibull"}:
            ys=ys[:1]
        if k=="qq_two" or k.startswith("hist"):
            ys=ys[:2]
        d={name:rng.normal(22+i,.65+i*.14,135) for i,name in enumerate(ys)}
        if k=="weibull":
            d["A"]=rng.weibull(2.1,120)*8
        return put(d,ys=ys,xlabel="Zone",ylabel="Speed (m/s)" if k=="weibull" else "Temperature (°C)")
    if k in POLAR:
        if k in ("windrose","rose"):
            angle=np.rad2deg(rng.vonmises(.68,1.5,500))%360
            d={"direction":angle}
            if k=="windrose":
                d["speed"]=rng.weibull(2.2,500)*4
                c.update(bins=[.5,2,4,6],unit="m/s")
            return put(d,"direction",["speed"] if k=="windrose" else [],sectors=16)
        if k=="radar":
            return put({"Metric":["S1","S2","S3","S4","S5"],"A":[.85,.95,.61,.47,.77],
                        "B":[.51,.71,.85,.87,.57]},"Metric",["A","B"],rmax=1)
        t = np.linspace(0,360,16 if k=="polar_bar" else 75,endpoint=k!="polar_bar")
        return put({"angle":t,"R":2+.7*np.cos(np.deg2rad(3*t))},"angle",["R"],ylabel="Radius (m)")
    if k in {"correlation","scatter_matrix","parallel","ternary"}:
        a=rng.normal(6,1,45)
        d={"G1":a,"G2":.6*a+rng.normal(2,.6,45),"G3":10-.8*a+rng.random(45)}
        if k=="ternary":
            c["closure"]="normalize"
        return put(d,ys=d)
    if k in {"regression","residual","agreement","hist2d","hexbin","marginal"}:
        x=rng.normal(15,2,420)
        return put({"A":x,"B":.93*x+rng.normal(1,.9,x.size)},"A",["B"],"A (kW)","B (kW)",unit="kW")
    if k in ("quiver","quiver3d"):
        a=np.linspace(-2,2,7)
        x,y,z=[i.ravel() for i in np.meshgrid(a,a,[-1,0,1] if k=="quiver3d" else [0])]
        d=dict(x=x,y=y,u=-.22*y,v=.22*x)
        if k=="quiver3d":
            d.update(z=z,w=.11*np.ones_like(z))
        return put(d,"x",["y"],"x (m)","y (m)",zlabel="z (m)")
    if k in ("trisurf","triangulation","tricontour","tricontourf","scatter3d","stem3d","trajectory3d","error3d"):
        n=16 if k in {"stem3d","error3d"} else 115
        x,y = rng.uniform(-2,2,(2,n))
        z=np.exp(-.5*(x*x+y*y))
        if k=="trajectory3d":
            z=np.linspace(0,10,n)
            x,y=np.sin(z),np.cos(z)
        d=dict(x=x,y=y,z=z)
        if k=="error3d":
            d.update(zerr=.065*np.ones(n))
            c.update(meaning="SD")
        return put(d,"x",["y"],"x (m)","y (m)",zlabel="z (m)")
    if k in ("spectrum","sticks","chromatogram"):
        x=np.linspace(0,12,23 if k=="sticks" else 360)
        y=sum(a*np.exp(-((x-b)/w)**2) for a,b,w in [(3,3,.41),(2,6,.67),(4,10,.26)])
        if k=="chromatogram":
            c.update(peaks=[3,6,10],tolerance=.04)
        return put(dict(x=x,signal=y),"x",["signal"],"Time (min)" if k=="chromatogram" else "Frequency (Hz)","Response (a.u.)")
    if k in ("bode","nyquist"):
        x=np.geomspace(.01,40,160)
        h=1/(1+1j*x)**2
        return put(dict(f=x,real=h.real,imag=h.imag),"f",["real","imag"],"Frequency (Hz)")
    if k in ("periodogram","spectrogram"):
        x=np.arange(2048)/128
        y=np.sin(2*np.pi*(5+.65*x)*x)+.5*rng.normal(size=x.size)
        return put(dict(t=x,a=y),"t",["a"],"Time (s)","Acceleration",unit="m/s²",nfft=128)
    x=np.linspace(0,24,25)
    if k in ("loglog","semilogx","semilogy"):
        x=np.geomspace(.1,24,35)
    y=7+2.5*np.cos((x-15)*np.pi/12)+.65*np.sin(x*1.2)
    d=dict(hour=x,A=y)
    ys=["A"]
    if k in ("stack_area","percent_area","between","line_symbol","line","waterfall2d",
             "ribbon3d","wall3d","waterfall3d","panel","facets","dual_y","dual_x"):
        d.update(B=y*.6+.65*np.cos(x/2))
        ys.append("B")
    if k in ("stack_area","percent_area","waterfall2d","ribbon3d","wall3d","waterfall3d","facets","panel"):
        d.update(C=1.8+.9*np.sin(x*.7))
        ys.append("C")
    if k in ("bubble","color_scatter"):
        d.update(z=5+4*np.cos(x*.61))
        c["zlabel"]="Flow (L/s)"
    if k=="dual_x":
        d.update(distance=x*4)
        c.update(x2="distance",toplabel="Distance (km)")
    if k=="dual_y":
        c.update(rightlabel="Flow (L/s)")
    if k=="zoom":
        c.update(window=[12,18])
    if k=="waterfall2d":
        c.update(offset=3)
    if k.endswith("_error") or k=="band":
        c.update(meaning="Measurement bounds")
        if k in ("x_error","xy_error"):
            d.update(xerr=np.full(len(y),.37))
        if k in ("y_error","xy_error"):
            d.update(yerr=.15+.3*rng.random(len(y)))
        if k in ("asym_error","band"):
            d.update(low=y-.6,high=y+1.1)
    return put(d,"hour",ys,"Time (h)","Power (MW)")
