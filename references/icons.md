# 可复用工程图标

此处收录设备外形。画单线图、原理图、管道系统、仪表符号或受力简图时，改查 [工程图形符号](symbols.md)。例如管网水泵外形用 `Board.icon`，带进出口的水泵简图用 `Board.symbol`。

图标位于 [assets/icons](../assets/icons/)，每个透明 SVG 就是一条素材记录。名称、别名、来源随文件保存。运行时直接扫描该目录。没有用户指定的设备型号时按通用示意处理。需要核对外观、型号或端口时仍按 [实物查证](scientific-diagram.md) 操作。

## 选图与调用

```sh
python scripts/device_icons.py list
python scripts/device_icons.py list 储能
python scripts/device_icons.py get 充电桩
python scripts/device_icons.py get "Heat Pump"
python scripts/device_icons.py drawio results/devices.xml
```

`list` 可用部分名称。`get` 接受完整 ID、中文名、英文名或已登记的别名，返回 SVG 的绝对路径。英文忽略大小写、连字符和空格。相近概念先看图。`green-power` 画的是风机，`seasonal-storage` 是坑式储热，`v2g` 有车和充电桩。不能由此推定项目中绿电的来源、储热形式或潮流方向。

- PowerPoint、Inkscape 和矢量排版工具直接插入对应 SVG，保持纵横比。文字、边框、变量、流向和颜色语义由当前任务决定。
- draw.io 的“文件 → 打开库 → 设备”可以加载上面的 XML。该库内嵌矢量数据，可离线使用。新增图标后重新生成到新文件即可。
- 在本技能的 `scripts` 目录可直接运行下面的示例。替换为用户给定的节点名。是否连接及连接方向要从原图或原文取得。

```python
from diagram import Board
from device_icons import get

b = Board(width=600, height=240, mm=145)
b.icon("charger", (35, 24, 230, 137), "充电桩")
b.icon("building", (335, 24, 230, 137), "buildings")
b.label(35, 170, 230, 45, "V2G", size=23)
b.label(335, 170, 230, 45, "Buildings", size=23)
b.save("results/devices")
paths = list(get("v2g").drawing((0, 0, 230, 137)))
```

`Board.icon(key, rect, query)` 使用左上角、宽、高组成的目标框，等比居中。`key` 是当前图内的唯一标识，可多次使用同一素材。`Board.wire` 的 N/E/S/W 端点随实际图标矩形定位。若原图有外框，建议把连线绑定在外框。`drawing` 返回已变换的绝对路径、填色、描边和线宽，便于转成原生可编辑图形。

## 出图后补充

1. 在用户授权维护的个人技能库中，检查新增图形是否有独立复用价值、来源明确且允许再利用。先检索相近名称，形状相同只需复用。保留有工程意义的不同构型。
2. 将通过审查的原创设备单独导出为透明 SVG。剥离项目名、图纸原文、公式、数值、注释、外框和外部连接。用英文小写与连字符命名，例如 `cooling-tower.svg`。内部结构、比例与颜色应与已审查图形一致。
3. 以 [热泵 SVG](../assets/icons/heat-pump.svg) 为格式示例。根元素含 `viewBox`、圆端点与圆连接、`data-zh` 中文名、`data-aliases` 竖线分隔的检索词、`data-source` 来源。原创使用 `original`，外部素材核对许可和署名要求。英文名写在 `title` 内。仅使用扁平 `path`，每段显式使用绝对 M、L、Q、C 或 Z，含 `d`、`fill`、`stroke`、`stroke-width`。颜色为六位十六进制或 `none`。把变换展开到坐标，避免嵌入字体、脚本或网络引用。
4. 从任务目录里的候选文件入库。检查会拒绝重复别名、完全相同的路径和同名覆盖。比对实际渲染结果，确认缩小时可辨、没有裁切，记录本次新增或复用情况。遇到不匹配的别名或样式时先核实，不自动替换旧文件。

```sh
python scripts/device_icons.py add results/cooling-tower.svg
python scripts/device_icons.py check
python scripts/device_icons.py get cooling-tower
```

文件名即 ID，新增后无需改 Python 或手工维护索引。工具只操作本地文件。只有在用户授权发布的范围内才同步到公共仓库，项目私有数据始终与通用素材分开。
