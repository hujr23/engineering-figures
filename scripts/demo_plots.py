"""Generate original synthetic inputs, editable specs and print exports."""
from argparse import ArgumentParser
import json
from pathlib import Path
from figure_style import BLUE, RED, GREEN, GOLD, INK
import numpy as np
from plot import write_csv, render

def example(folder, name, header, rows, **spec):
    folder.mkdir(parents=True, exist_ok=True)
    data = folder / (name+".csv")
    write_csv(data, header, rows)
    recipe = folder / (name+".json")
    config = dict(data=data.name, synthetic=True, mm=[132,83], font_pt=10, **spec)
    recipe.write_text(json.dumps(config, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    render(recipe, folder / name)
    print(name, flush=True)

def civil(folder):
    # Ideal elastoplastic spring in parallel with an elastic spring.
    vertices = [0, 6,-6, 12,-12, 18,-18, 24,-24,0]
    d = np.concatenate([np.linspace(a,b,97)[:-1] for a,b in zip(vertices,vertices[1:])] + [[0.]])
    prev, q, f = 0., 0., []
    for x in d:
        q = np.clip(q + 6*(x-prev), -45, 45)
        f.append(q+.75*x)
        prev = x
    example(folder,"01-cyclic",["displacement_mm","force_kN"],zip(d,f),x="displacement_mm",
            xlabel="水平位移 (mm)",ylabel="水平力 (kN)", xlim=[-27,27], ylim=[-74,74],
            xticks=list(range(-24,25,6)),yticks=list(range(-60,61,20)),
            guides=[dict(axis=axis,value=0,color="#8A9AA1",ls=":") for axis in ("x","y")],
            series=[dict(y="force_kN",label="循环加载",color=BLUE,lw=1.45)],
            legend="none")

def room(folder):
    t = np.arange(25)
    sim = 24.2+1.6*np.cos((t-15)*np.pi/12)+.54*np.exp(-((t-12)/2.3)**2)
    rng = np.random.default_rng(29)
    replicas = sim[:,None] + rng.normal(0,.24,(len(t),6)) + .21*np.sin(t[:,None]*.83)
    mean = replicas.mean(axis=1)
    sd = replicas.std(axis=1,ddof=1)
    example(folder,"02-room",["hour","model","mean","sd"]+[f"rep_{i+1}" for i in range(6)],
            zip(t,sim,mean,sd,*replicas.T),x="hour",step=1,xlabel="时刻 (h)",ylabel="室内空气温度 (°C)",
            xlim=[-.6,24.6],ylim=[21.6,27.1],xticks=list(range(0,25,4)),legend="above",ncol=2,
            series=[dict(y="model",color=BLUE,label="模型曲线",lw=1.55),
                    dict(y="mean",kind="scatter",label="均值 ± 1 SD",yerr="sd",ms=4.4,color=RED,
                         meaning="每个时刻 6 次合成重复的样本标准差，分母为 5")])

def district(folder):
    h = np.arange(8760)
    weather = 9 + 13.2*np.cos(2*np.pi*(h/24-198)/365) + 2.9*np.sin(2*np.pi*(h-9)/24)
    weather += 2.8*np.cos(2*np.pi*h/185) + 1.6*np.sin(2*np.pi*h/395)
    total = 2.4 + .62*np.maximum(0,16-weather)
    recovery = np.minimum(total,4.6)
    pump = np.minimum(total-recovery,7.7)
    peak = total-recovery-pump
    example(folder,"03-duration",["hour","load","waste","pump","peak"],
            zip(h,total,recovery,pump,peak),mode="duration",x="hour",step_h=1,total="load",
            total_label="总热负荷",xlabel="累计持续时间 (h)",ylabel="供热功率 (MW)",
            xticks=[0,2190,4380,6570,8760],ylim=[0,21],legend="above",ncol=4,
            series=[dict(y="waste",label="余热直供",color="#257E79"),
                    dict(y="pump",label="热泵",color="#83B9D9"),
                    dict(y="peak",label="调峰热源",color="#E99A59")])

def grid(folder):
    t = np.arange(96)/4
    load = 6 + 2*np.exp(-((t-10)/2.5)**2)+5*np.exp(-((t-19.5)/2.6)**2)
    pv = np.maximum(0, np.cos((t-12)*np.pi/13))**1.6 * 8.4
    net = load-pv
    example(folder,"04-grid",["hour","load","pv","net"], zip(t,load,pv,net),
            x="hour",step=.25,xlabel="时刻 (h)",ylabel="有功功率 (MW)",xlim=[0,24],
            xticks=list(range(0,25,4)), ylim=[-3,12], yticks=[-2,0,2,4,6,8,10,12],
            legend="above", ncol=3, guides=[dict(axis="y",value=0,ls=":",color=INK)],
            series=[dict(y="load",label="用电负荷",color=INK,ls="--"),
                    dict(y="pv",label="光伏出力",color=GOLD,ls="-."),
                    dict(y="net",label="净负荷",color=BLUE,lw=1.7)])

if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    args=parser.parse_args()
    for make in (civil,room,district,grid):
        make(args.out)
