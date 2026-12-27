# 工程科研绘图 · engineering-figures

从工程数据或系统描述出发，绘制可修改、可复算的论文图和答辩插图。支持中文标注。数据图保留列映射和作图参数，流程图与概念图保留图形、文本和连接关系。

适用方向包括土木工程、建筑环境与能源应用工程、区域能源系统、城乡能源系统、人居环境工程、电力系统分析，以及电机系、电气工程及其自动化。

## 工程图形符号库

用设备外形解释模型组成，用简图符号解释端口、连接和约束。两套 SVG 分开存放。例如，模型架构中的管网水泵有泵体和电机。水系统简图中的循环泵则直接标明进出口。

[60 个符号总览](examples/symbol-atlas.png) · [按专业查名称和端口](references/symbol-index.md) · [独立 SVG](assets/symbols/) · [draw.io 图形库](examples/engineering-symbols.xml) · [单线图源文件](examples/single-line.drawio)

![含发电机、双绕组变压器、母线和三绕组变压器的单线图](examples/single-line.png)

电气符号包含双绕组、三绕组变压器及 G、M、GS、MS 电机，另有开关、电源、变流、仪表等。暖通和能源系统可查泵阀、换热器、储热和风路。人居环境与土木可查测点、支座及荷载。图形支持四个方向，连接线绑定具名端口。标记类符号不虚构接线。

```sh
python scripts/schematic_symbols.py list 变压器
python scripts/schematic_symbols.py info 3WT
python scripts/schematic_symbols.py get 发电机
python scripts/schematic_symbols.py drawio results/symbols.xml
python scripts/demo_symbols.py --out results/diagrams
```

在 draw.io 中通过“文件 → 打开库 → 设备”载入 XML。参阅 [标准依据和校核方法](references/symbols.md)。首批包含 32 个可追溯 IEC 条目的图形、15 个专业简图和 13 个约定图例。符号由本项目独立绘制，适用于科研和教学。设计交付需按项目采用的标准版本、图例和原始接线复核。

## 工程设备素材库

[浏览独立 SVG](assets/icons/) · [draw.io 设备与人物库](examples/engineering-icons.xml) · [按名称检索、在图中调用与新增图标](references/icons.md)

24 个原创图标覆盖电源与电网、储能与氢能、供热与制冷、建筑与人居。氢基建筑可以分别选用制氢电解槽和氢燃料电池。水电站、集中式光伏电站、核电站各有独立图标。表示建筑使用者时可选单人或人群。图标背景透明，标签、公式和连线独立添加。可直接在 PowerPoint 中插入 SVG，或在 draw.io 中载入上面的 XML。

![工程设备图标预览](examples/device-icons.png)

```sh
python scripts/device_icons.py list
python scripts/device_icons.py list 氢基建筑
python scripts/device_icons.py get 集中光伏站
python scripts/device_icons.py get "充电桩"
python scripts/device_icons.py drawio results/devices.xml
python scripts/demo_icons.py --out results/device-gallery
```

## 第二版 · 选图与核验

[123 个可运行配置](references/catalog.md) 横跨八类，计入箱线图方向、坐标变换、叠加和布局等变体。所有配置均用合成数据实际导出过 PNG、PDF、SVG。29 个标注 OPJU 的模板在 Windows Origin 2024 中保存、重开并回读了数据。覆盖范围限于已列图型，不能据此推断覆盖整个 Origin 或 OriginPro 的分析、交互与插件功能。

![风玫瑰、雨云、剖面、误差棒和其他配置](examples/charts.png)

| 任务 | 用法 |
| --- | --- |
| 用自己的 CSV、Excel 或 XYZ 网格作图 | [列映射、统计定义与虚拟矩阵](references/gallery.md) |
| 查看单个图型是否能保存为 OPJU | [按中文名称和代码查表](references/catalog.md) |
| 画机理图、流程图、定义图或架构图 | [七段槽位、真实模型图片查证与出图后七项审查](references/scientific-diagram.md) |
| 复用供热预测模型示意 | [术语与边清单](examples/model.json) · [draw.io](examples/model.drawio) · [Mermaid](examples/model.mmd) · [Graphviz](examples/model.dot) |

![次日热负荷预测的合成架构示意](examples/model.png)

### 工程实例

![四张数据图及三张工程示意图，数值由脚本合成](examples/gallery.png)

## 在 Codex 中使用

```sh
git clone https://github.com/hujr23/engineering-figures.git $HOME/.agents/skills/engineering-figures
```

将仓库放在个人技能目录下的 `engineering-figures` 文件夹中，确保 [SKILL.md](SKILL.md) 位于该文件夹第一层。开新对话后可以直接引用 `$engineering-figures`，也可以从下面选一句改写。

> 用 $engineering-figures 把加载试验的位移和水平力画成滞回曲线。按采集顺序连线，保留正负方向。给我 PDF、SVG 和重画脚本。

> 用 $engineering-figures 根据我提供的通风控制说明画带反馈的流程图，并给一份能在 draw.io 中继续改的源文件。

> 用 $engineering-figures 画热源出力的全年延时曲线。按总负荷统一排序，检查各热源排序前后的年供热量。

> 用 $engineering-figures 画含光伏、储能、并网点和建筑负荷的单线示意图。标清交直流边界和允许的功率方向。

> 用 $engineering-figures 把这张电力系统单线图重绘成 draw.io。保留母线编号、三绕组变压器的每个端口、开关状态和方向，不添加原图没有的潮流箭头。

> 用 $engineering-figures 画两张配套图。架构图用水泵和蓄热罐的设备外形，热网简图用可接管的符号，换热器一次侧和二次侧不能连通。

## 用 Python 复现

建议使用 Python 3.11 或 3.12 和支持中文的字体，如微软雅黑或 Noto Sans CJK SC。在仓库根目录的独立环境运行。脚本只读指定数据，常规绘图无需 Origin。

```sh
python -m pip install -r requirements.txt
python scripts/charts.py --list
python scripts/charts.py --demo windrose --out results/wind
python scripts/charts.py --demo surface --out results/surface
python scripts/structure.py examples/model.json --format prompt --out results/prompt.txt
python scripts/structure.py examples/model.json --out results/model.mmd
python scripts/demo_model.py --out results/model
python scripts/structure.py examples/model.json --check results/model.observed.json
python scripts/plot.py examples/02-room.json --out results/room
python scripts/demo_plots.py --out results/synthetic
python scripts/demo_diagrams.py --out results/synthetic
python -m unittest discover -s tests -v
```

[室温配置](examples/02-room.json) 和 [CSV](examples/02-room.csv) 可以直接替换。图 02 使用 6 组合成重复计算均值与样本标准差。图 03 的 8760 小时出力只用于演示排序，图 04 中净负荷等于用电负荷减去光伏出力，负值表示有富余功率。示例未使用实测或私有项目数据。

在安装了可用 Origin 的 Windows 电脑上，可另装 OriginLab 的 `originpro` 包，运行以下命令生成原生可编辑的 XY 工程。使用新文件名，脚本会重开工程并核对数据。

```sh
python -m pip install originpro
python scripts/origin_xy.py examples/02-room.json --out results/room-edit.opju
python scripts/origin_gallery.py results/surface.json --out results/field.opju
python scripts/origin_gallery.py --demo-all --out results/29-examples.opju
```

`origin_xy.py` 读取 `plot.py` 的数值 XY 配置。`origin_gallery.py` 读取 `charts.py` 的图库配置。原生字体、统计默认值和布局取决于 Origin 模板。部分 Origin 2024 环境的导出图在文字上方出现额外横线，交稿前请检查轴标题、图例和负号。可使用同一配置生成的矢量图排版。[OriginLab 支持讨论](https://my.originlab.com/forum/topic.asp?TOPIC_ID=48376)

测试默认创建每一个图型。将环境变量 `FULL_RENDER` 设为 `1` 后再运行测试，可对每个模板执行完整导出。原生 Origin 需另外运行上面的 `--demo-all` 命令。`structure.py --check` 比较两份独立的结构清单，文献、实际图面和语义仍需人工或由 Agent 核查。

| 用途 | 入口 |
| --- | --- |
| 配置列名、误差和时间间隔 | [数据图与 Origin](references/plots.md) |
| 选择图形、布置端口和连接关系 | [流程与机理图](references/diagrams.md) |
| 修改绘图逻辑与示例 | [数据图示例](scripts/demo_plots.py) · [工程示意图示例](scripts/demo_diagrams.py) |
| 直接编辑示意图 | [新风控制](examples/05-ventilation.drawio) · [外墙传热](examples/06-envelope.drawio) · [光储并网](examples/07-microgrid.drawio) |

## 许可证与维护

本仓库的原创代码、文档、示例、独立绘制的图形符号和设备图标采用 [MIT 许可证](LICENSE)。你可以在自己的副本上修改和再发布，须保留版权与许可声明。官方仓库由 [@hujr23](https://github.com/hujr23) 维护。欢迎通过 Issue 或 Pull Request 提出建议，由维护者决定是否合并。标准原文、标准数据库、外部软件及引用资料沿用各自的许可。

## 设计参考

本仓库自行编写绘图脚本、示例和工作流程。以下开源技能提供了方法参考，没有打包第三方技能源码或图库。

- [K-Dense · scientific-visualization](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-visualization/SKILL.md) 提醒区分缺测、统计区间和实际输出尺寸。
- [TJCSGAO · origin-publication-figures](https://github.com/TJCSGAO/origin-publication-figures/blob/main/SKILL.md) 强调原生图层、可追溯的工作表和导出复核。
- [qhy991 · Scientific-Figure-Design](https://github.com/qhy991/Scientific-Figure-Design/blob/main/SKILL.md) 提供了将可编辑结构与排版用矢量版本配套交付的思路。
- [LGW Lab · schematic-figure](https://github.com/lgwrightlab/schematic-figure/blob/main/.claude/skills/schematic-figure/SKILL.md) 对机理图中的空间关系、器件与标注做了区分。
- [Zane456 · pe-plots-paper](https://github.com/Zane456/pe-plots-paper/blob/main/SKILL.md) 和 [EnergyPlus-Skills](https://github.com/bcllcc/EnergyPlus-Skills/blob/main/SKILL.md) 分别提供电气曲线与建筑仿真结果表达的参考。
