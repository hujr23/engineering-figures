# 123 个可复算图型与变体

每行对应一个可运行的配置，均可用同名代码生成合成示例。变体单独列出。OPJU 列的“可用”表示已在 Origin 2024 测试过同类原生图的保存、重开与数据回读。原生限制见 [使用方法](gallery.md)。

![十二个配置的合成预览](../examples/charts.png)

```sh
python scripts/charts.py --demo windrose --out results/wind
python scripts/charts.py results/wind.json --out results/replot
```

## 曲线与误差 · 20

| 图型 | 代码 | OPJU |
| --- | --- | --- |
| 折线 | `line` | 可用 |
| 点线 | `line_symbol` | 可用 |
| 散点 | `scatter` | 可用 |
| 阶梯 | `step` | — |
| 针状 | `stem` | — |
| 气泡 | `bubble` | — |
| 色标散点 | `color_scatter` | — |
| X误差棒 | `x_error` | 可用 |
| Y误差棒 | `y_error` | 可用 |
| XY误差棒 | `xy_error` | 可用 |
| 非对称误差棒 | `asym_error` | — |
| 区间带 | `band` | — |
| 曲线间填充 | `between` | — |
| 面积 | `area` | 可用 |
| 堆叠面积 | `stack_area` | — |
| 百分比堆叠面积 | `percent_area` | — |
| 二维偏移瀑布 | `waterfall2d` | — |
| 单对数X | `semilogx` | — |
| 单对数Y | `semilogy` | — |
| 双对数 | `loglog` | — |

## 类别与构成 · 20

| 图型 | 代码 | OPJU |
| --- | --- | --- |
| 柱状 | `column` | 可用 |
| 水平条形 | `bar` | 可用 |
| 分组柱状 | `group_column` | 可用 |
| 分组条形 | `group_bar` | 可用 |
| 堆叠柱状 | `stack_column` | — |
| 堆叠条形 | `stack_bar` | — |
| 百分比堆叠柱 | `percent_column` | — |
| 百分比堆叠条 | `percent_bar` | — |
| 正负堆叠 | `diverging` | — |
| 浮动柱 | `float_column` | — |
| 浮动条 | `float_bar` | — |
| 甘特图 | `gantt` | — |
| 棒棒糖 | `lollipop` | — |
| 哑铃 | `dumbbell` | — |
| 斜率对比 | `slope` | — |
| 增减瀑布 | `bridge` | — |
| 帕累托 | `pareto` | — |
| 饼图 | `pie` | 可用 |
| 环形 | `donut` | — |
| 分层环图 | `nested_donut` | — |

## 统计分布 · 23

| 图型 | 代码 | OPJU |
| --- | --- | --- |
| 箱线 | `box` | 可用 |
| 水平箱线 | `box_horizontal` | — |
| 缺口箱线 | `notched` | — |
| 箱线叠原始点 | `box_points` | — |
| 小提琴 | `violin` | 可用 |
| 雨云 | `raincloud` | — |
| 抖动散点 | `strip` | — |
| 均值与样本标准差 | `mean_sd` | — |
| 均值与标准误 | `mean_se` | — |
| 频数直方 | `histogram` | 可用 |
| 密度直方 | `hist_density` | — |
| 轮廓直方 | `hist_step` | — |
| 累积直方 | `hist_cumulative` | — |
| 直方与正态拟合 | `hist_fit` | — |
| 核密度 | `kde` | — |
| 山峦密度 | `ridgeline` | — |
| 经验分布 | `ecdf` | — |
| 超越概率 | `exceedance` | — |
| 正态Q–Q | `qq` | — |
| 双样本Q–Q | `qq_two` | — |
| 正态P–P | `pp` | — |
| 正态概率纸 | `probability` | — |
| 威布尔概率纸 | `weibull` | — |

## 关联与多变量 · 14

| 图型 | 代码 | OPJU |
| --- | --- | --- |
| 线性拟合 | `regression` | — |
| 拟合残差 | `residual` | — |
| 一致性分析 | `agreement` | — |
| 二维频数 | `hist2d` | — |
| 六边形分箱 | `hexbin` | — |
| 散点与边际分布 | `marginal` | — |
| 相关系数矩阵 | `correlation` | — |
| 散点矩阵 | `scatter_matrix` | — |
| 平行坐标 | `parallel` | — |
| 三元图 | `ternary` | — |
| 三角网 | `triangulation` | — |
| 散点等高线 | `tricontour` | — |
| 散点填色等高线 | `tricontourf` | 可用 |
| 二维矢量场 | `quiver` | — |

## 矩阵与场 · 8

| 图型 | 代码 | OPJU |
| --- | --- | --- |
| 热图 | `heatmap` | 可用 |
| 带数值矩阵 | `matrix` | — |
| 图像图 | `image` | 可用 |
| 等高线 | `contour` | 可用 |
| 填色等高线 | `contourf` | 可用 |
| 场与正交剖面 | `profile` | — |
| 流线图 | `stream` | — |
| 逐日逐时热图 | `day_hour` | — |

## 方向与极坐标 · 6

| 图型 | 代码 | OPJU |
| --- | --- | --- |
| 极坐标线 | `polar` | 可用 |
| 极坐标散点 | `polar_scatter` | — |
| 极坐标柱 | `polar_bar` | — |
| 雷达图 | `radar` | — |
| 方位频率玫瑰 | `rose` | — |
| 分风速风玫瑰 | `windrose` | — |

## 三维 · 19

| 图型 | 代码 | OPJU |
| --- | --- | --- |
| 三维散点 | `scatter3d` | 可用 |
| 三维轨迹 | `trajectory3d` | 可用 |
| 三维误差棒 | `error3d` | — |
| 三维针状 | `stem3d` | — |
| 不规则三角曲面 | `trisurf` | — |
| 三维矢量场 | `quiver3d` | — |
| 三维曲面 | `surface` | 可用 |
| 三维网格 | `wireframe` | 可用 |
| 带网格曲面 | `mesh_surface` | — |
| 曲面与底面等高线 | `surface_floor` | — |
| 曲面与墙面剖线 | `wall_section` | — |
| 阈值岛屿曲面 | `island` | — |
| 火山形地形曲面 | `volcano` | — |
| 三维等高线 | `contour3d` | — |
| 三维柱 | `bar3d` | 可用 |
| 三维堆叠柱 | `stack3d` | — |
| 三维带状 | `ribbon3d` | 可用 |
| 三维墙形 | `wall3d` | 可用 |
| 三维瀑布 | `waterfall3d` | 可用 |

## 组合与专业 · 13

| 图型 | 代码 | OPJU |
| --- | --- | --- |
| 双Y轴 | `dual_y` | — |
| 双X轴 | `dual_x` | — |
| 柱线组合 | `bar_line` | — |
| 纵向多面板 | `panel` | — |
| 分面比较 | `facets` | — |
| 局部放大 | `zoom` | — |
| 连续光谱 | `spectrum` | — |
| 离散光谱 | `sticks` | — |
| 色谱 | `chromatogram` | — |
| 奈奎斯特 | `nyquist` | — |
| 波特图 | `bode` | — |
| 功率谱密度 | `periodogram` | — |
| 时频谱 | `spectrogram` | — |
