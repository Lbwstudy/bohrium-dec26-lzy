# 曲线数字化坐标标定与 SVG 可编辑性核查
- 严格使用 `digitize.py` 执行坐标轴标定与曲线采样；禁止凭肉眼估算输出序列。
- 确认输出 SVG 保留 `svg.fonttype="none"` 可编辑文本属性，且 `x_min/x_max/y_min/y_max` 与原图刻度一致。
