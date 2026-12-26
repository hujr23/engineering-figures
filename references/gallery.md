# 图库的用法与数据约定

图型名称与代码见 [完整目录](catalog.md)。每行有独立的可执行配置，包括横竖、叠加和坐标变体。共享渲染器的模板不等于互不相同的算法。需要误差列角色、日期、逐时校验、滞回、负荷延时曲线和严格能量校验时先读 [工程数据](plots.md)。

## 最短路径

```sh
python scripts/charts.py --list
python scripts/charts.py --demo xy_error --out results/demo
python scripts/charts.py results/demo.json --out results/redraw
python scripts/charts.py --demo wall_section --out results/sections
python scripts/origin_gallery.py --list
python scripts/origin_gallery.py results/demo.json --out results/study.opju
```

最后一行可传多个在原生清单内的 JSON。`wall_section` 用通用渲染器。所有 `--out` 使用任务工作区的新路径，通用脚本会覆盖同名前缀。

`--demo` 写一个可编辑 JSON 和 SVG、PDF、PNG、`.audit.json`。演示全部使用合成数据。换真实数据时把 `data` 换成同目录 CSV 或 XLSX 相对路径，或直接填列字典。多工作表需写 `sheet`。把 `synthetic` 改成真实状态，更换全部演示单位、标签和参数。字段按列标题精确匹配，多余的数据列不会自动作图。不要把只改了标题的演示交作结果。

```json
{
  "kind":"xy_error", "data":"points.csv", "synthetic":false,
  "x":"displacement", "ys":["force"], "xerr":"dx", "yerr":"df",
  "meaning":"±1 SD, n = 5", "xlabel":"位移 (mm)", "ylabel":"力 (kN)",
  "width_mm":155, "height_mm":100, "font_pt":10, "dpi":450
}
```

`x` 为坐标列名，`ys` 为按显示顺序排列的列名数组。各示例的 `z`、`zerr`、`u`、`v`、`w`、`low`、`high` 等默认使用同名列，也可以用同名字段指定实际列名。`xlabel/ylabel/zlabel` 是带单位的轴标题。`xlim/ylim/zlim` 仅作用于主轴，设定后检查被隐藏的数据、置信带和离群点。`rotation` 调横轴文字，`elevation/azimuth` 调三维视角。色图可设 `cmap`。需要特定期刊线宽、显著性字母、断轴或独立图层时复制相应模块到任务目录定制。

## 容易混淆的定义

- 数值 XY 保留采集顺序。line、line_symbol、step、scatter 可保留 Y 缺口。其他命令对非有限数值报错。不得让曲线跨越缺测。柱状图默认以类别为等距位置，分类值须唯一。浮动柱和甘特图的两列依次为起止坐标。正负贡献用 diverging。百分比按每个位置的非负总和归一。嵌套环外圈为类别合计，内圈依 `ys` 顺序分层。bridge 是增减累计，waterfall2d 是多曲线按 `offset` 等距错开。
- 对称误差填非负幅度。asym_error 与 band 填绝对界限并包围中心。`meaning` 必须注明 SD、SE、CI 或其他定义与来源。分布图默认列为样本组，原始观测量及单位填 `ylabel`。mean_sd 用样本标准差，mean_se 再除以样本数平方根。箱须为 1.5 倍四分位距内最远样本。notched 采用绘图库默认渐近中位数区间。提琴图和雨云图用高斯核，抖动位置由固定种子生成。ridgeline 逐组按峰值标准化，高度不表示样本数量。
- 正态 Q–Q 使用 (i−0.5)/n 的理论分位数，参考线用样本均值和样本标准差。P–P 比较拟合正态 CDF 与经验概率。概率纸保留测量值，纵轴为概率变换。威布尔概率纸只收正值。两样本 Q–Q 在共同概率点比较分位数。不从图形直接断言统计显著或分布成立。
- regression 和 residual 用带截距的最小二乘。agreement 显示配对差的均值与均值 ±1.96 倍样本标准差，使用前核对单位、独立性和差值分布。correlation 用 Pearson r。平行坐标按列做极差标准化，三元组只在明确 `closure=normalize` 时自动闭合。三元图三顶点依次为左下、右下、上方。
- polar 取角度制，默认数学正向。rose 与 windrose 用来向，北为 0°，顺时针，扇区以正北为中心起算。`bins` 是递增的速度下界数组，最后一档无上界。低于首界的静风单列，分母是全部有效记录。各扇区百分数与静风之和为 100%。需要等时长观测，其他情况应先按时长加权。radar 仅接受同方向、同尺度、非负指标并声明 `rmax`。
- dual_x 用独立的 `x2` 和 `toplabel` 共用 Y，dual_y 与 bar_line 需 `rightlabel`。勿为制造相关性调整双轴。光谱不自动校正基线，色谱标注只使用给定的 `peaks` 和 `tolerance`，不自动识别化合物。Bode 与 Nyquist 的两列是复响应实部、虚部，按测得频率顺序显示。频谱与时频谱使用等间隔秒，periodogram 为去均值的单边矩形窗功率谱密度，spectrogram 为 Hann 窗、50% 重叠，横轴为采样记录时间范围。

## 矩阵、虚拟矩阵与三维图

三种输入都按 `Z[行Y, 列X]` 解释。示例用 `python scripts/charts.py --demo surface --out results/surface`。网格数值必须完整。不能将测点缺口补为零。先查角点、极值、轴方向、物理单位与色标。

| `grid` | `data` | 含义 |
| --- | --- | --- |
| `arrays`，默认 | 内联字典 | `x` 和 `y` 为一维数组，`z` 为矩阵。stream 用同形 `u,v`，stack3d 另加 `z2`。 |
| `wide` | CSV、XLSX 或字典 | 从工作表按虚拟矩阵方式取数，首列为 Y，余列标题为数值 X。两轴严格升序。原生导出会建实际矩阵，不保留工作表动态链接。 |
| `xyz` | 长表 | 三列坐标和数值，顺序任意。每个坐标组合恰好一行，重复或缺点时报错。 |

```json
{"kind":"surface","grid":"wide","data":"field.csv","xlabel":"x (m)","ylabel":"y (m)","zlabel":"T (°C)"}
```

```csv
y,0,1,2
0,20,21,22
1,21,23,22
2,20,22,21
```

- image、stream 与原生矩阵需等间隔。不规则点选 tri 系列，`x`、`ys` 中唯一一列与 `z` 表示三个分量，`triangles` 可传从 0 开始的单元连接表。默认三角剖分会填满凸包，存在孔洞、墙体、断层时要提供真实单元并检查掩膜。
- profile 与 wall_section 的 `cut_x,cut_y` 必须命中实际网格。island 用 `threshold` 屏蔽低于阈值的区域，不能把截断误称零值。volcano 指环形山演示地形，真实输入直接按 Z 绘表面，不会把数据造型为火山，也不做差异显著性检验。瀑布、墙形和带状图按 `ys` 顺序布置。
- 三维面可能遮挡信息，定量比较加等高线、剖面或平面投影。表面、图像和时频图的 PDF/SVG 可包含栅格色块，保留原始矩阵与配置。

## 原生 Origin

需已安装和授权的 Windows Origin 与外部 Python 的 `originpro` 包。只使用独立后台实例和新文件，禁止附着或改变已有会话。

```sh
python scripts/charts.py --demo surface --out results/surface
python scripts/origin_gallery.py results/surface.json --out results/surface.opju
python scripts/origin_gallery.py --demo-all --out results/native-examples.opju
```

已验证的 29 个原生映射见 [清单](catalog.md)。每次保存后只读重开，检查图层中的曲线数、工作表数值或矩阵及坐标范围，并在同级 `.previews` 目录输出 PNG。box、violin、histogram 每张原生图选单列样本。原生统计默认分箱、核密度、字号和线型由 Origin 模板决定。不同版本需复核模板、列角色、数据指向、分组、坐标标题与图例。一些 Origin 2024 导出图有文字上方细线，排版优先检查同源矢量导出。脚本不复刻 Origin 的完整分析菜单、交互式编辑、App 或工程对象。

参考 [OriginLab 图库](https://www.originlab.com/index.aspx?go=products%2Forigin%2Fgraphing)、[三维数据要求](https://docs.originlab.com/origin-help/create-3d-graph/)、[绘图类型编号](https://docs.originlab.com/labtalk/ref/plot-type-ids/) 与 [Python 绘图示例](https://docs.originlab.com/python/examples/graphing/)。
