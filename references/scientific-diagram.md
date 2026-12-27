# 科研示意图与审查

用于流程图、技术路线、定义图、概念图、机理图、模型架构图、实验装置、图形摘要和绘图提示词。精确读数、拟合线、色标和误差范围交给数据绘图脚本。混合图把两部分按同一组测点号、符号和图例拼版。

## 1　确定唯一主张

先用一句话写出图的目的，多个独立主张拆面板。逐条回到用户给出的原文、图、代码或术语表，先做可编辑结构。在结构正确之前不以美观为由增加设备、层、箭头、参数、尺寸、实验步骤、因果或结论。

| 图类 | 首选构图 | 结构检查 |
| --- | --- | --- |
| 机理、传热、受力 | 物理分区、剖面或分层，按有依据的顺序编号 | 因果与相关、作用位置、传递方向、边界及符号 |
| 实验流程、算法、技术路线 | 左右或上下顺序，多个责任主体用泳道 | 条件、出口、返回点、终止条件 |
| 模型架构、系统模块 | 左向右，明确输入、输出和层间接口 | 只有来源给出时才标维度、时域、跳连与损失路径 |
| 定义与概念 | 层级或中心辐射 | 上下位、组成、并列、关联的关系不同，避免无依据的方向 |
| 装置与器件 | 外形、部件、端口和局部放大 | 真实型号、比例、流向和另有依据的内部结构 |
| 图形摘要 | 一个主图，条件比较可左右分栏 | 结果与正文或数据相符，避免把拟议机制画成实证 |

## 2　从给定材料提取槽位

填写图类、主题、学科、唯一主张、节点原词、逐条关系及出处、方向、分区、维度与参数、文档用途、语言、禁用元素、尺寸和格式。节点、边标签、分组标题、图例和注释均来自授权术语。术语表优先，不能自行翻译、缩写或补词。只在缺失信息会影响科学正确性时问一至两个关键问题。一般风格细节按目标文档选用。缺依据的关系保留在待核实清单，不放进图中。

结构表每行记录 `起点端口 → 终点端口 / 方向或无向 / 关系原词 / 线型和颜色 / 证据位置`。箭头只按定义使用。图例声明了间接关系时才用对应虚线，明确抑制才用 T 形端点。信息流、功率流、热流、连接、反馈不可互换。多张图共用编码。

## 3　选构图，查实物

当任务要求电气、暖通、仪控或力学图例时，先查 [工程图形符号库](symbols.md) 和用户给的图纸标准。设备固有的 G、M 或绕组符号与用户给定的设备位号分开核对。原理图只查所需的符号和接法，画设备外形再用下述实物查证流程。

顺序明确时用线性路径，单核心多关系用辐射，材料与围护结构用分层，对照用共尺度双栏，宏观与局部并存时用主图加虚线放大框。建筑通风、区域供能、电力和土木的具体检查见 [工程系统](diagrams.md)。

遇到需要真实设备、构件、实验台或实体模型外观的任务，先检查用户资料。需要查图时使用网页与图片检索并打开原始页面，优先查制造商型号页、说明书、实验室项目页面、开放许可图库与论文原图。用型号全称加 `datasheet`、`installation`、`cross section` 或部件名查证。对照铭牌、变体、接口方位、视角和图号。算法模型核对论文与代码版本，不凭相似的网络架构配图推断层次。不能把照片背面的端口、内部路径或推测的尺寸当成事实。

区分查看参考、依据可证实特征另绘的示意、获授权的嵌图。需要直接嵌入时核对使用许可、署名、改编和发表条件，优先采用用户提供且可用的图片。许可不明则附来源链接，依据已核实结构独立绘制简图。设备照片只作外观层，箭头、标尺和文字用独立矢量层。未经确认不能用生成的设备图冒充实拍。型号不清且影响连接时先明确型号。

随图记录 `部件与型号 | 原始页 URL 与页码 | 机构 | 实际查阅日期 | 核实的可见特征 | 许可与署名 | 参考/重绘/嵌入 | 对应图层`。例如核对泵的系列可从 [Grundfos MAGNA3 产品资料](https://www.grundfos.com/content/dam/global/page-assets/products-and-services/products/documents/4015016_CBS_MAGNA3_brochure_A4.pdf#page=2) 开始。不能据此认定所有型号端口相同或已获配图授权。未经允许不向搜索引擎或外部绘图工具发送未公开项目附件。

## 4　组装可填空的英文提示词

按下列七段顺序填充。未使用的颜色或关系删除对应子句，保留禁止新增的约束。中文节点在已有短标签中优先选六字以内的名称，原词较长时原样保留并扩框或换行。编号、内部 ID 和证据位置不印到图上。真实设备参考仅限已核实的视觉特征。

```text
Create a {figure_type} about "{topic}" in {domain}, using {overall_layout} to show {single_claim}.
Use only these exact nodes: {node_list_with_exact_labels}. Allowed relationships, directions and meanings: {edge_list_with_semantics}. Exact dimensions and annotations: {approved_parameters}.
Lay out the figure {layout_direction}. Groups: {grouping}. Place {components_and_ports} at {positions}. Detail view: {callout_or_none}. Reference constraints: {verified_visual_features}.
Visual encoding: {color_1} = {meaning_1}, {color_2} = {meaning_2}. Solid arrow = {meaning_solid}. Dashed arrow = {meaning_dashed}. T-bar = {meaning_inhibition}. Use only listed marks. Legend: {approved_legend}.
Text: {label_language}. Reproduce the supplied terms verbatim. Prefer supplied short labels of up to six Chinese characters. Preserve longer technical terms and units. No other text.
Style: {flat_vector_or_authorized_photo_layer}, white background, sans-serif, colorblind-friendly, {width} by {height} px, {dpi} dpi for raster elements, {document_style}. Output {output_format}.
Exclude misspellings, garbled text, extra entities or links, invented causation or values, decorative clutter, 3D shadows and {forbidden_elements}. Exclude photorealism unless an authorized reference layer is specified.
```

Mermaid 追加以下约束。没有分组时不造分区，T 形端点必须准确时改用 Graphviz 的 `arrowhead=tee` 或矢量源文件。

```text
Output pure Mermaid flowchart code only. Do not wrap in markdown fences. Use subgraph for {grouping}. Use classDef for {color_classes}. Keep exact labels quoted. Do not invent edges or classes not specified above.
```

## 5　生成可编辑源与图面

仅要提示词就交付填好槽位的文本。默认先构建 Mermaid、Graphviz、draw.io、TikZ 或 SVG 结构，再导出图。需要调用图像模型时先展示完整英文提示词，再调用现有图像工具。复杂设备外形可单独生成或采用允许的素材。精确节点、连接线、标签和数据叠加使用可编辑层。用户只要纯 Mermaid 时直接返回代码，不加围栏、题注或审查说明，仍要内部审查。

```sh
python scripts/structure.py examples/model.json --out results/model.mmd
python scripts/structure.py examples/model.json --format dot --out results/model.dot
python scripts/structure.py examples/model.json --format prompt --out results/model.prompt.txt
python scripts/structure.py approved.json --check observed.json
```

[结构示例](../examples/model.json) 为合成的次日热负荷预测流程。`group` 对应分组原名。`shape` 选 box、diamond、ellipse。`kind` 对应 solid、dashed、association 或 inhibit。`meaning` 是逐边原词。颜色和线型含义用分区标题、边标签及随图图例说明。可选 `dimension`、`parameter`、`parameters`、`annotations` 供比对，必要时另用矢量文本层排入最终图。不要假定结构编码器已经排出这些字段。

## 6　强制审查提示词

生成后对照批准清单与最终图逐项回答“通过 / 不通过 / 待核实”，附证据和必要的修正。直接从实际文件或渲染结果独立整理 `observed.json`。禁止复制批准清单当作观察结果。脚本比对节点、重复边、关系、方向、标签、分组和图例等记录，并在有差异时返回非零。它无法识别像素、验证论文或判断审美。

1. 图中全部节点是否恰好等于用户给定列表，分组与边界也正确吗？
2. 是否出现任何未经提供的箭头、因果关系、实体、参数或数值？
3. 每条边的起点、终点、方向、端口及语义是否与定义一致？
4. 颜色、线型、端点的含义是否有图例或等价的直接说明，并全图一致？
5. 关键标签、上下标、量纲、语言有无改写、误译、错别字或乱码？
6. 信息密度是否适合目标文档？按期刊规定的最终栏宽和最小字号检查。答辩和海报按实际投影或阅读距离检查。没有明确标准时记录采用的尺寸，不自称符合某刊。
7. 是否有科学上可疑的结构，例如反馈断裂、区室错放、两介质混接、能量方向矛盾或无依据的跳连？

任一结构项失败先回到源清单纠正结构，返回第 4 步重新组装，再渲染并复审。仅视觉问题时冻结节点和边，调整尺寸、留白、字体、线条与颜色，再次逐项检查。存在关键待核实项只交付标明缺口的草案。不得把未打开的文件或未完成的科学核验写成通过。
