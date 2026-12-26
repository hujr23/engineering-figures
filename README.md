# 工程科研绘图 · engineering-figures

从工程数据或系统描述出发，绘制可修改、可复算的论文图和答辩插图。支持中文标注。数据图保留列映射和作图参数，流程图与概念图保留图形、文本和连接关系。

![四张数据图及三张工程示意图，数值由脚本合成](examples/gallery.png)

## 在 Codex 中使用

将仓库放在个人技能目录下的 `engineering-figures` 文件夹中，确保 [SKILL.md](SKILL.md) 位于该文件夹第一层。开新对话后可以直接引用 `$engineering-figures`，也可以从下面选一句改写。

> 用 $engineering-figures 把加载试验的位移和水平力画成滞回曲线。按采集顺序连线，保留正负方向。给我 PDF、SVG 和重画脚本。

> 用 $engineering-figures 根据我提供的通风控制说明画带反馈的流程图，并给一份能在 draw.io 中继续改的源文件。

> 用 $engineering-figures 画热源出力的全年延时曲线。按总负荷统一排序，检查各热源排序前后的年供热量。

> 用 $engineering-figures 画含光伏、储能、并网点和建筑负荷的单线示意图。标清交直流边界和允许的功率方向。

## 用 Python 复现

建议使用 Python 3.11 或 3.12 和支持中文的字体，如微软雅黑或 Noto Sans CJK SC。在仓库根目录的独立环境运行。脚本只读指定数据，常规绘图无需 Origin。

```sh
python -m pip install -r requirements.txt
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
```

原生脚本用于完整的数值 XY、线加点、散点及对称误差棒。字体和布局取决于 Origin 模板。部分 Origin 2024 环境的导出图在文字上方出现额外横线，交稿前请检查轴标题、图例和负号。可使用同一配置生成的矢量图排版。[OriginLab 支持讨论](https://my.originlab.com/forum/topic.asp?TOPIC_ID=48376)

| 用途 | 入口 |
| --- | --- |
| 配置列名、误差和时间间隔 | [数据图与 Origin](references/plots.md) |
| 选择图形、布置端口和连接关系 | [流程与机理图](references/diagrams.md) |
| 修改绘图逻辑与示例 | [数据图示例](scripts/demo_plots.py) · [工程示意图示例](scripts/demo_diagrams.py) |
| 直接编辑示意图 | [新风控制](examples/05-ventilation.drawio) · [外墙传热](examples/06-envelope.drawio) · [光储并网](examples/07-microgrid.drawio) |

## 设计参考

本仓库自行编写绘图脚本、示例和工作流程。以下开源技能提供了方法参考，没有打包第三方技能源码或图库。

- [K-Dense · scientific-visualization](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-visualization/SKILL.md) 提醒区分缺测、统计区间和实际输出尺寸。
- [TJCSGAO · origin-publication-figures](https://github.com/TJCSGAO/origin-publication-figures/blob/main/SKILL.md) 强调原生图层、可追溯的工作表和导出复核。
- [qhy991 · Scientific-Figure-Design](https://github.com/qhy991/Scientific-Figure-Design/blob/main/SKILL.md) 提供了将可编辑结构与排版用矢量版本配套交付的思路。
- [LGW Lab · schematic-figure](https://github.com/lgwrightlab/schematic-figure/blob/main/.claude/skills/schematic-figure/SKILL.md) 对机理图中的空间关系、器件与标注做了区分。
- [Zane456 · pe-plots-paper](https://github.com/Zane456/pe-plots-paper/blob/main/SKILL.md) 和 [EnergyPlus-Skills](https://github.com/bcllcc/EnergyPlus-Skills/blob/main/SKILL.md) 分别提供电气曲线与建筑仿真结果表达的参考。
