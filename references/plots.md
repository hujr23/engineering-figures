# 数据图与 Origin

本页针对 `plot.py` 的工程时序与专用图。统计、矩阵、三维、组合、专业图以及批量原生工程请用 [通用图库](gallery.md) 和 [图型清单](catalog.md)。两套入口的配置格式不同。

## 先定图形

| 数据关系 | 推荐画法与复核点 |
| --- | --- |
| 升降载、滞回、加载路径 | 原顺序 XY 折线。同一横坐标可以来回经过。不要套用时间序列去重。 |
| 实验与模型 | 测点用空心符号，模型用实线。若有重复实验，标明重复单位、样本数和区间含义。比较预测精度时可配残差图或等比例的 1∶1 图。 |
| 多方案费用和排放 | 横纵轴给出相同服务口径的强度或总量，形状区分方案，颜色区分供热和供冷。标明参考工况。价格敏感性范围、标准差和置信区间不可互换。 |
| 小时负荷和装机 | 时间图回答“何时”，延时图回答“持续多久”。逐时仿真后才可排序。多支路不能各排各的，峰值贡献按总负荷最高的那些原始时段取。 |
| 日历热图、构件等值图 | 超出内置脚本时用项目数据定制。缺测单独设色，规则网格可用 pcolormesh，非结构网格使用原连接关系。相同物理量共用色标和范围，正负偏差以零为色标中心。 |

原始文件只读。记录工作表、列、单位、时区、区间起点或终点、缺测码和变换。曲线横轴可以从非零开始，柱与堆叠面积保留有意义的基线。拟合与平滑需要说明方法及参数，保留原始点。时间对齐后再计算净负荷或碳排。功率积分要乘实时时长，区间电量只求和。

## 直接出图

在任务目录中准备配置和数据。以下路径相对技能根目录，实际运行时将任务路径改成绝对路径。选择新文件名前缀，同名前缀会重新导出。

```sh
python scripts/plot.py path/to/room.json --out path/to/figures/room
python scripts/demo_plots.py --out path/to/synthetic
```

第二条命令独立生成四套合成输入和图。首条命令读取 UTF-8 CSV 或 XLSX，表头一行、列名唯一。多表工作簿用 `sheet` 指定工作表。Excel 公式需要已有计算缓存，空缓存需先重算核对。不要把未计算的公式当实测缺失。

```json
{
  "data": "room.csv", "x": "hour", "step": 1,
  "xlabel": "时刻 (h)", "ylabel": "室温 (°C)",
  "mm": [132, 83], "font_pt": 10, "legend": "above", "ncol": 2,
  "series": [
    {"y": "model", "label": "模型", "color": "#2369A1"},
    {"y": "mean", "kind": "scatter", "yerr": "sd", "label": "均值 ± 1 SD",
     "meaning": "6 次独立重复的样本标准差", "color": "#BE492B"}
  ]
}
```

- `data` 相对于 JSON 所在目录。横坐标 `xkind` 默认为 `number`，保留原行序。ISO 时间选 `time`，先统一到同一时区再写不带时区的时间。等间距数据填 `step`，时间列以小时为单位，数值列用横轴自身单位。空白、NA、NaN 的纵坐标显示断点。缺少整行时按预期时标补空行并记录，禁止把未知量填成 0。对照预期首尾检查整段覆盖范围。
- `mode` 默认 `xy`。系列可设 `kind` 为 `line`、`scatter` 或 `step`，用 `marker`、`ms`、`ls`、`lw`、`fill` 控制点线。误差棒 `xerr/yerr` 取非负半宽列，阴影 `lo/hi` 取绝对上下界列，两者均需 `meaning` 写清含义。不要从平均值猜误差。图例或图注明示区间定义。
- `bar` 配 `xkind: "category"` 画分组柱。非负分项的时间堆叠用 `stack`，可填 `total` 总量列核对。对负功率、充放电或能量回馈，另画带零线的正负曲线。
- `duration` 必须给 `total` 和等步长的 `step_h`，如 15 分钟为 0.25。输入横轴为原始小时数或 ISO 时间，图上横轴改标累计小时。核对 `.sorted.csv` 的源行号与各层能量。对于非等步长，单独按时长加权，切勿把样本序号当小时。
- `xlim/ylim`、`xticks/yticks` 可指定范围与刻度。显式限轴时核对误差棒和点是否裁掉。参考线例 `"guides":[{"axis":"y","value":0,"ls":":"}]`。图例可设 `above`、`none` 或 Matplotlib 的位置字符串。默认输出有文本的 SVG、PDF、450 dpi PNG 及 `.audit.json`。审查记录只涵盖脚本执行的检查。

## 用户明确要在 Origin 里改图时

使用已授权的 Windows Origin 和外部 Python，另需 OriginLab 的 `originpro` 包。用新文件名运行，脚本使用独立后台实例。不得连接、清空或退出用户已有的 Origin 会话。

```sh
python scripts/origin_xy.py path/to/synthetic/02-room.json --out path/to/figures/room-edit.opju
```

支持共用数值 X 列的完整折线、线加点、散点和对称 X/Y 误差棒。写入原生工作表、列角色、图层和系列，重开核对数值列并导出同名 PNG。模板决定字体、图例和样式，辅助线、图内注记、精确符号、虚线和版心需在 Origin 复核。发现文字上划线、缺字或错误换行时，保留可编辑工程，用同源矢量图交付排版并说明差异。

时序缺口、带状区间、分类柱和堆叠需另写 Origin 模板流程，不能直接交给此脚本。若没有 Origin，提供准确的绘图列、X/Y/误差列指定方法和矢量图，明确 OPJU 状态。参见 [OriginLab 图层 API](https://docs.originlab.com/originpro/classoriginpro_1_1graph_1_1GLayer.html) 和 [图例更新](https://docs.originlab.com/quick-help/modify-legend/)。
