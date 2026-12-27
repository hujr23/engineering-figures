# 工程图形符号

[符号总览](../examples/symbol-atlas.png) · [逐项索引和适用限制](symbol-index.md) · [可编辑单线图](../examples/single-line.drawio) · [draw.io 图形库](../examples/engineering-symbols.xml)

用符号解释连接、约束与测量。模型架构要展示设备外形时，选 [设备图标](icons.md)。两者保留不同的名称空间。例如“管网水泵”在设备图库中是带电机的泵，在本库中是带进出口标记的水泵简图。用户要求原样重绘时保留原图图例，标准画法与原图冲突时另列差异，不直接改线。

## 如何选用

1. 先识别单线、多线、控制回路、流体原理图或力学简图。记录原文位号、图例、端口和方向。检查项目指定的标准版本和单位约定。
2. 用 `list` 搜索，`info` 查看适用限制和端口，`get` 取得独立透明 SVG 的路径。直接插入 PowerPoint 或矢量编辑器时保持纵横比。角标、额定值和项目颜色单独表示。
3. 按图中已有的接法，用命名端口接线。可在 draw.io 的“文件 → 打开库 → 设备”加载下载好的 XML，或运行下述脚本重建。每个符号是嵌入的 SVG 对象，外部连线可独立编辑。要改内部路径可用矢量编辑器修改源 SVG。
4. 完成 [七项审查](scientific-diagram.md) 后再逐端核对开闭、交叉、变换方向、测点和图例。无端口的符号只作标记。不要从符号位置推断接线、运行方式、电压等级或测量回路。

```sh
python scripts/schematic_symbols.py list 变压器
python scripts/schematic_symbols.py info 三绕组变压器
python scripts/schematic_symbols.py get G
python scripts/schematic_symbols.py drawio results/symbols.xml
python scripts/schematic_symbols.py index results/symbol-index.md
python scripts/demo_symbols.py --out results/check
```

`drawio` 和 `index` 使用新文件名。生成的索引采用 references 目录的相对链接，复核后放入该目录。`demo_symbols.py` 重新生成示例和总览，已有同名示例会被替换。图标和符号检索只需 Python 标准库。使用 Board 需安装技能根目录的 requirements.txt。

## 依据分级

| 索引标记 | 用途 | 复核方法 |
| --- | --- | --- |
| ● 条目参照 | 记录了对应的 IEC 60617 符号编号或应用说明。图形按含义独立绘制，为排版统一了尺寸、线宽和引线。 | 查表中的编号、形式、限定符号和适用图类。 |
| ■ 专业简图 | 参照专业标准的分类或命名，按科研图需要简化。 | 核对设备类型、介质、信号和原图图例。没有逐条确认几何一致性。 |
| ◆ 约定图例 | 科研图自定义标记或力学教学简图。 | 随图明确含义，禁止标成标准原符号。 |

本库用于论文、教材和答辩示意。正式施工、保护、操作及端子接线图应逐项按项目采用的正式文本和审图要求复核。索引中的版本用于追溯，项目指定新版时重新查证。未打包标准原文、数据库矢量文件或标准图版。

## 关键判读

- **绕组与相数**　单线形式以一个圆对应一个绕组。双绕组为 S00841，三绕组为 S00844。三相设备可能只有两个绕组。w1、w2、w3 是本库给几何引出端起的名字。未旋转时依次位于上、左下、右下。电压高低、Y 或 Δ、接线组别和中性点不能根据位置推断。设备位号 T2 不表示两个绕组。
- **旋转电机**　依 S00819 及应用说明 A00125，G 是发电机，M 是电动机，GS 和 MS 分别用于同步发电机、同步电动机。单线端 p 只描述与电网的连接。电机绕组展开图和励磁回路需另画。
- **电网**　有实点的四向节点连通。跨线弧代表两条独立通路。母线用 a 至 e 绑定不同位置。分段或母联另设节点。断路器与隔离开关的本库示例均为断开状态。若原图为合闸状态，应先变更触片几何并复核，不能用分闸图代表合闸。
- **自动化与测量**　区分触点的未动作状态、运行状态和故障状态。圈内 A、V、W 等为仪表功能标记，省略接线。PT 在一次系统和过程仪表中可能分别指电压互感器、压力变送器，必须使用全名。当前库提供压力变送器和电流互感器，不能用双绕组主变直接顶替电压互感器。
- **供热、城乡能源**　水泵实心三角尖端朝出口。换热器的 a1、a2 属于同一侧，b1、b2 属于另一侧。两侧只交换热量，不在图中形成同一条水路。供回水、设备工况和储罐充放热方向按原资料给出。储罐分层线仅表示概念。
- **人居环境与暖通**　风路中的加热或冷却盘管只显示空气侧，水系统要另画水侧端口。TT、PT、PDT、FT 是功能简写，省略位号。菱形 RH、CO₂ 是本库测点约定，使用时标明采样位置和单位。
- **力学简图**　固定端、固定铰和滚动支座的约束不同。集中力定位到箭头尖端，均布荷载按作用区间布置，力偶正向随原题。旋转不改变力偶的顺逆时针方向。

## 接线与旋转

以下片段在技能的 scripts 目录运行。完整的 [合成单线图脚本](../scripts/demo_symbols.py) 包含双绕组和三绕组两种形式。

```python
from diagram import Board

b = Board(440, 360, 132)
b.symbol("gen", (170, 8, 100, 100), "G", rotate=180)
b.symbol("tr", (150, 126, 140, 140), "三绕组变压器")
b.symbol("a", (44, 278, 80, 80), "电动机")
b.symbol("b", (316, 278, 80, 80), "负荷")
b.wire(("gen","p"), ("tr","w1"))
b.wire(("tr","w2"), ("a","p"), via=[(194.8,272),(84,272)])
b.wire(("tr","w3"), ("b","p"), via=[(245.2,272),(356,272)])
b.save("results/branch")
```

矩形为左上角、宽和高。按短边居中等比放置。顺时针旋转支持 0、90、180、270 度，端口跟着图形转，字母保持直立。可用 `color="#154973"` 按原图改色。调用 `b.port(("tr","w2"))[0]` 取得画布坐标。符号连线默认无箭头，标明方向后才显式传 `arrow="end"` 等。其他节点沿用原有默认值。

`info` 的 `ports` 是 100 × 100 原始坐标。可选的 `passages` 仅记录需要区分的内部连通组，如两条风路、两个换热回路或一根连续母线。空列表表示未定义内部连通组。结构校核检查端口名称和图形，物理接法仍需按资料逐项检查。导入 draw.io 时使用固定连接点，避免连接线停在图标外框。

## 维护与新增

先按中英文名、设备代号和条目号检索，选择相近的原创文件作格式范本，如 [三绕组变压器](../assets/symbols/transformer-3w.svg)。新增图元独立审查，不把课程设计图、项目参数、扫描件或受限图版写入库。

- 文件名用小写英文和连字符，SVG 保持 UTF-8、100 × 100 视框。开头是 title 英文名与 desc 适用条件。根元素中 data-zh 为中文名，data-aliases 用竖线分隔，data-order 为唯一正整数，data-group 为组名。
- data-source 使用 original。data-class 为 entry、scheme 或 legend。data-ref 记录条目或约定。只知道专业分类时选 scheme，无法对应标准的科研图例选 legend。
- data-ports 以空格分隔端口，例如 `w1:50,0 w2:32,100 w3:68,100`。无端口用空字符串。data-passages 可省略，有多组时例如 `a1,a2 b1,b2`。
- 只用 path、circle、text。采用单色 #142A39、无背景，路径逐段显式写绝对 M、L、Q、C、Z。文字为 Arial, sans-serif，水平居中，基线放在中心下方 0.35 倍字号。其余属性照库中样例。禁止脚本、外链、嵌入位图和任意 SVG 变换。

```sh
python scripts/schematic_symbols.py add results/new-symbol.svg
python scripts/schematic_symbols.py check
python scripts/schematic_symbols.py info new-symbol
```

源 SVG 会自动进入检索。重新生成总览和 draw.io 库，再更新逐项索引，检查四种方向和导出的实际字形。新增条目的公开同步遵从用户授权。

## 核对来源

- 电气简图按 GB/T 4728 的分册检索。[第 2 部分](https://std.samr.gov.cn/gb/search/gbDetailed?id=71F772D82E30D3A7E05397BE0A0AB82A)、[第 3 部分](https://std.samr.gov.cn/gb/search/gbDetailed?id=71F772D82DD5D3A7E05397BE0A0AB82A)、[第 4 部分](https://std.samr.gov.cn/gb/search/gbDetailedCNF?id=71F772D82E22D3A7E05397BE0A0AB82A)和[第 5 部分](https://std.samr.gov.cn/gb/search/gbDetailed?id=71F772D82E32D3A7E05397BE0A0AB82A)涉及通用符号、连接件、无源元件和半导体。[第 6 部分](https://std.samr.gov.cn/gb/search/gbDetailed?id=EB58F4DA90AAB2A2E05397BE0A0A7D33)、[第 7 部分](https://std.samr.gov.cn/gb/search/gbDetailed?id=EB58F4DA9044B2A2E05397BE0A0A7D33)和[第 8 部分](https://std.samr.gov.cn/gb/search/gbDetailed?id=EB58F4DA90A9B2A2E05397BE0A0A7D33)分别对应电能发生与转换、开关控制保护、仪表灯及信号器件。
- [IEC 60617 数据库](https://webstore.iec.ch/en/publication/2723)及 [2019 年条目快照](https://library.iec.ch/grasymb/grasymb.nsf/5FDC3327D03AD13DC125846A00501C93/%24FILE/IEC60617_Snapshot_2019-03-05.pdf#page=695)供编号追溯。在快照中查 S00841、S00844、S00819、A00125 和 A00144，正式交付时按项目适用版本核对。
- 管路与能源设备查 [GB/T 6567.4](https://std.samr.gov.cn/gb/search/gbDetailed?id=i%2BBsqQwRoAI%3D&mode=p) 以及 GB/T 20063 的 [阀与阻尼器](https://std.samr.gov.cn/gb/search/gbDetailed?id=71F772D77A54D3A7E05397BE0A0AB82A)、[泵与鼓风机](https://std.samr.gov.cn/gb/search/gbDetailed?id=71F772D769DFD3A7E05397BE0A0AB82A)、[换热器](https://std.samr.gov.cn/gb/search/gbDetailedCNF?id=71F772D77A47D3A7E05397BE0A0AB82A)。
- 暖通空调可查 GB/T 50114-2010 的 [设备](https://gf.cabr-fire.com/article-11582.htm)及[调控装置与仪表](https://gf.cabr-fire.com/article-11585.htm)。过程测控参照 [GB/T 20063.6](https://std.samr.gov.cn/gb/search/gbDetailed?id=71F772D769FBD3A7E05397BE0A0AB82A) 与 [ANSI/ISA-5.1](https://www.isa.org/standard/isa-5-1)。
- 房建图面组织可查 [GB/T 50001-2017 发布公告](https://www.mohurd.gov.cn/gongkai/zc/wjk/art/2018/art_17339_234638.html)。平面约束的概念参见 [清华大学出版社《结构力学》教学材料](https://www.tup.tsinghua.edu.cn/upload/books/yz/057340-01.pdf#page=6)，本库力学简图为科研约定。
- 导出格式见 draw.io 的 [自定义图形库](https://www.drawio.com/docs/reference/format-custom-shape-library/)与[固定连接点](https://www.drawio.com/docs/manual/shapes/shape-connection-points-customise/)。
