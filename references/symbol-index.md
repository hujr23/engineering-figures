# 工程图形符号索引

[选用、依据和入库方法](symbols.md) · [图形总览](../examples/symbol-atlas.png)

点击中文名可打开独立 SVG。端口按图元未旋转时定义，旋转不改名。破折号表示只作标记。


## 变压器与电机

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [双绕组变压器](../assets/symbols/transformer-2w.svg) · Two-winding transformer | w1 · w2 | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00841 | 单线形式。w1、w2 表示两个绕组，端口序号不指定电压或潮流方向。 |
| [三绕组变压器](../assets/symbols/transformer-3w.svg) · Three-winding transformer | w1 · w2 · w3 | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00844 | 单线形式。w1 在上，w2 在左下，w3 在右下，三者电压、接线组别和相序由原图指定。 |
| [发电机](../assets/symbols/generator.svg) · Generator | p | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00819 / A00125 | 圈内 G 表示发电机。p 为单线电气连接，未给出相数、中性点或励磁接线。 |
| [电动机](../assets/symbols/motor.svg) · Motor | p | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00819 / A00125 | 圈内 M 表示电动机。p 为单线电气连接，未给出相数、中性点或励磁接线。 |
| [同步发电机](../assets/symbols/synchronous-generator.svg) · Synchronous generator | p | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00819 / A00125 | 圈内 GS 表示同步发电机。p 为单线电气连接，未给出相数、中性点或励磁接线。 |
| [同步电动机](../assets/symbols/synchronous-motor.svg) · Synchronous motor | p | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00819 / A00125 | 圈内 MS 表示同步电动机。p 为单线电气连接，未给出相数、中性点或励磁接线。 |

## 电网与连接

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [电流互感器](../assets/symbols/current-transformer.svg) · Current transformer | p1 · p2 · s | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00850 | p1 至 p2 是一次导体，s 是二次回路的单线引出。不要把二次回路接到一次导体。 |
| [母线](../assets/symbols/busbar.svg) · Busbar | a · b · c · d · e | 专业简图 · GB/T 4728.3-2018 | 同一根连续母线上各接点等电位。分段时另设母线和联络设备。 |
| [相连节点](../assets/symbols/junction.svg) · Electrical junction | n · e · s · w | 条目参照 · GB/T 4728.3-2018 · IEC 60617 S00022 | 实点表示四向导体互相连通。 |
| [交叉不连接](../assets/symbols/crossover.svg) · Unconnected crossing | n · e · s · w | 约定图例 · 本库跨线图例 | 跨线弧表示东西向与南北向两条独立线路。图上没有连接点。 |
| [接地](../assets/symbols/earth.svg) · Earth | p | 条目参照 · GB/T 4728.2-2018 · IEC 60617 S00200 | 一般接地。保护接地、机壳和信号参考点需要分别核实。 |
| [负荷](../assets/symbols/load.svg) · Load | p | 约定图例 · 本库负荷图例 | 空心三角表示负荷端。仅标拓扑时不据此判断当前有功、无功或反送方向。 |

## 开关与控制

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [断路器](../assets/symbols/circuit-breaker.svg) · Circuit breaker | a · b | 条目参照 · GB/T 4728.7-2022 · IEC 60617 S00287 | 单线示例为断开状态，叉号是断路器功能标记。不要默认为实际运行状态。 |
| [隔离开关](../assets/symbols/disconnector.svg) · Disconnector | a · b | 条目参照 · GB/T 4728.7-2022 · IEC 60617 S00288 | 本图为断开状态，固定触端带短横线。不推断开关的分断能力或运行状态。 |
| [熔断器](../assets/symbols/fuse.svg) · Fuse | a · b | 条目参照 · GB/T 4728.7-2022 · IEC 60617 S00362 | 熔断器本体用贯穿矩形的直线表示。 |
| [继电器线圈](../assets/symbols/relay-coil.svg) · Relay coil | a1 · a2 | 条目参照 · GB/T 4728.7-2022 · IEC 60617 S00305 | 操作线圈与其触点分列，设备代号、额定电压和联锁来自原图。 |
| [常开触点](../assets/symbols/contact-no.svg) · Normally open contact | a · b | 条目参照 · GB/T 4728.7-2022 · IEC 60617 S00227 | 画未动作时的状态。不能将常开与实测开位混为一谈。 |
| [常闭触点](../assets/symbols/contact-nc.svg) · Normally closed contact | a · b | 条目参照 · GB/T 4728.7-2022 · IEC 60617 S00229 | 画未动作时的状态。闭合的动触片接到静触端。 |

## 元件与电源

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [电阻](../assets/symbols/resistor.svg) · Resistor | a · b | 条目参照 · GB/T 4728.4-2018 · IEC 60617 S00555 | 一般电阻符号，具体阻值另标。 |
| [电容](../assets/symbols/capacitor.svg) · Capacitor | a · b | 条目参照 · GB/T 4728.4-2018 · IEC 60617 S00567 | 一般电容，未标极性。 |
| [电感](../assets/symbols/inductor.svg) · Inductor | a · b | 条目参照 · GB/T 4728.4-2018 · IEC 60617 S00583 | 单个绕组，不表示铁芯、耦合或抽头。 |
| [二极管](../assets/symbols/diode.svg) · Semiconductor diode | a · k | 条目参照 · GB/T 4728.5-2018 · IEC 60617 S00641 | k 为阴极横线侧，a 为阳极。 |
| [原电池](../assets/symbols/cell.svg) · Primary cell | pos · neg | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00898 | 长线为正极，短线为负极。此处不表示储能变流器或整套电池系统。 |
| [灯](../assets/symbols/lamp.svg) · Lamp | a · b | 条目参照 · GB/T 4728.8-2022 · IEC 60617 S00965 | 通用灯符号。颜色和闪烁含义由项目图例规定。 |

## 变流与绕组

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [整流器](../assets/symbols/rectifier.svg) · Rectifier | ac · dc | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00894 | 交流侧在左，直流侧在右。符号不指定桥型和开关器件。 |
| [逆变器](../assets/symbols/inverter.svg) · Inverter | dc · ac | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00896 | 直流侧在左，交流侧在右。双向储能变流器须单独说明双向功能。 |
| [直流变换器](../assets/symbols/dc-converter.svg) · DC/DC converter | dc1 · dc2 | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00893 | 两侧都是直流，不指定隔离、升降压或反向运行能力。 |
| [光伏电源](../assets/symbols/pv-source.svg) · Photovoltaic source | dc | 专业简图 · GB/T 4728.6-2022 · 参见 IEC 60617 S00908 | 带入射光线的光伏直流端简图。并网逆变器应作为独立节点表示。 |
| [星形接法](../assets/symbols/winding-star.svg) · Star winding | — | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00808 | 绕组接法标记，嵌入绕组图形内使用。没有中性点引出标记。 |
| [三角形接法](../assets/symbols/winding-delta.svg) · Delta winding | — | 条目参照 · GB/T 4728.6-2022 · IEC 60617 S00806 | 绕组接法标记，嵌入绕组图形内使用。不要由接法推断时钟号。 |

## 电气仪表

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [电流表](../assets/symbols/ammeter.svg) · Ammeter | — | 条目参照 · GB/T 4728.8-2022 · IEC 60617 S00910 / A00144 | 指示仪表标记，不代表端子接线。回路接法、互感器及倍率按原资料。 |
| [电压表](../assets/symbols/voltmeter.svg) · Voltmeter | — | 条目参照 · GB/T 4728.8-2022 · IEC 60617 S00913 | 指示仪表标记，不代表端子接线。回路接法、互感器及倍率按原资料。 |
| [有功功率表](../assets/symbols/wattmeter.svg) · Wattmeter | — | 条目参照 · GB/T 4728.8-2022 · IEC 60617 S00910 / A00144 | 指示仪表标记，不代表端子接线。回路接法、互感器及倍率按原资料。 |
| [无功功率表](../assets/symbols/varmeter.svg) · Varmeter | — | 条目参照 · GB/T 4728.8-2022 · IEC 60617 S00916 | 指示仪表标记，不代表端子接线。回路接法、互感器及倍率按原资料。 |
| [频率表](../assets/symbols/frequency-meter.svg) · Frequency meter | — | 条目参照 · GB/T 4728.8-2022 · IEC 60617 S00919 | 指示仪表标记，不代表端子接线。回路接法、互感器及倍率按原资料。 |
| [功率因数表](../assets/symbols/power-factor-meter.svg) · Power factor meter | — | 条目参照 · GB/T 4728.8-2022 · IEC 60617 S00917 | 指示仪表标记，不代表端子接线。回路接法、互感器及倍率按原资料。 |

## 热网与水系统

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [循环水泵](../assets/symbols/water-pump.svg) · Circulating pump | in · out | 专业简图 · GB/T 20063.9-2006 · GB/T 50114-2010 §3.3 | 单线原理示意，实心三角尖端指向出口。介质和流向按工况核实。 |
| [二通阀](../assets/symbols/valve.svg) · Two-way valve | a · b | 专业简图 · GB/T 20063.8-2006 · GB/T 6567.4-2008 | 二接口阀体示意，不指定形式、开度或执行机构。 |
| [三通阀](../assets/symbols/valve-3way.svg) · Three-way valve | a · b · c | 专业简图 · GB/T 20063.8-2006 · GB/T 6567.4-2008 | 三接口未预设混流或分流。公共端和开度应查阀表。 |
| [电动调节阀](../assets/symbols/motor-valve.svg) · Motor-operated valve | a · b · ctrl | 专业简图 · GB/T 20063.8-2006 · GB/T 6567.4-2008 | M 是执行机构示意。a、b 为水路，ctrl 表示控制关系，省略电源。 |
| [换热器](../assets/symbols/heat-exchanger.svg) · Heat exchanger | a1 · a2 · b1 · b2 | 专业简图 · GB/T 20063.11-2006 · GB/T 50114-2010 §3.3 | a1 与 a2 属于同一回路，b1 与 b2 属于另一回路。两侧换热且介质隔离。 |
| [蓄热水罐](../assets/symbols/thermal-tank.svg) · Thermal storage tank | top · bottom | 约定图例 · 本库分层蓄热图例 | 上下接口分别标作 top、bottom。水平短线表示分层概念，不代表温度测量或液位。 |

## 通风与空调

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [风机](../assets/symbols/fan.svg) · Fan | a · b | 约定图例 · 本库通风图例 | 扇叶表示通风设备。风向由风道箭头另行说明。 |
| [空气过滤器](../assets/symbols/air-filter.svg) · Air filter | a · b | 专业简图 · GB/T 50114-2010 §3.2、§3.3 | 空气处理段示意，过滤级别和阻力另标。 |
| [风阀](../assets/symbols/damper.svg) · Air damper | a · b | 专业简图 · GB/T 50114-2010 §3.2、§3.3 | 风道内单叶示意，斜线不代表实测开度。 |
| [加热盘管](../assets/symbols/heating-coil.svg) · Heating coil | a · b | 专业简图 · GB/T 50114-2010 §3.2、§3.3 | 空气处理段功能示意，只画空气侧。水路和制冷剂管路应另设端口。 |
| [冷却盘管](../assets/symbols/cooling-coil.svg) · Cooling coil | a · b | 专业简图 · GB/T 50114-2010 §3.2、§3.3 | 空气处理段功能示意，只画空气侧。水路和制冷剂管路应另设端口。 |
| [空气热回收](../assets/symbols/heat-recovery.svg) · Air heat recovery | a1 · a2 · b1 · b2 | 约定图例 · 本库双风路图例 | 两条风路隔离，a1 至 a2 与 b1 至 b2 不连通。未指定显热或全热。 |

## 测控与人居

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [温度变送器](../assets/symbols/temperature-transmitter.svg) · Temperature transmitter | tap · sig | 专业简图 · ANSI/ISA-5.1-2024 · GB/T 20063.6-2006 | tap 为被测端，sig 表示测量信号。图中省略位号和供电，按项目仪表表核对。 |
| [压力变送器](../assets/symbols/pressure-transmitter.svg) · Pressure transmitter | tap · sig | 专业简图 · ANSI/ISA-5.1-2024 · GB/T 20063.6-2006 | tap 为被测端，sig 表示测量信号。图中省略位号和供电，按项目仪表表核对。 |
| [压差变送器](../assets/symbols/dp-transmitter.svg) · Differential pressure transmitter | hi · lo · sig | 专业简图 · ANSI/ISA-5.1-2024 · GB/T 20063.6-2006 | hi、lo 为高低压取压侧，sig 表示测量信号。图中省略位号和供电，按项目仪表表核对。 |
| [流量变送器](../assets/symbols/flow-transmitter.svg) · Flow transmitter | tap · sig | 专业简图 · ANSI/ISA-5.1-2024 · GB/T 20063.6-2006 | tap 为被测端，sig 表示测量信号。图中省略位号和供电，按项目仪表表核对。 |
| [相对湿度测点](../assets/symbols/humidity-point.svg) · Relative humidity point | — | 约定图例 · 本库人居环境测点图例 | 菱形中心为测点位置。采样高度、时间、统计口径和单位随观测资料另标。 |
| [二氧化碳测点](../assets/symbols/co2-point.svg) · CO2 sampling point | — | 约定图例 · 本库人居环境测点图例 | 菱形中心为测点位置。采样高度、时间、统计口径和单位随观测资料另标。 |

## 结构与荷载

| 符号 | 端口 | 依据 | 使用提示 |
| --- | --- | --- | --- |
| [固定端](../assets/symbols/support-fixed.svg) · Fixed support | joint | 约定图例 · 平面结构力学计算简图 | 平面固定端约束两向平移和转角。joint 为构件端点。 |
| [固定铰支座](../assets/symbols/support-pin.svg) · Pinned support | joint | 约定图例 · 平面结构力学计算简图 | 平面固定铰允许转动。joint 在铰心。 |
| [滚动支座](../assets/symbols/support-roller.svg) · Roller support | joint | 约定图例 · 平面结构力学计算简图 | 仅约束支承面法向位移。joint 在铰心。 |
| [集中力](../assets/symbols/point-force.svg) · Point load | tip | 约定图例 · 平面结构力学计算简图 | 箭头尖端为受力点。力值、单位和方向须从原题读取。 |
| [均布荷载](../assets/symbols/uniform-load.svg) · Uniformly distributed load | left · right | 约定图例 · 平面结构力学计算简图 | 两端限定作用区间。示意向下等强度线荷载，不代替面荷载。 |
| [逆时针力矩](../assets/symbols/moment-ccw.svg) · Counterclockwise moment | center | 约定图例 · 平面结构力学计算简图 | 箭头为逆时针。旋转图形不会改变转向，顺时针力矩应另画。 |
