---
name: lzy-curve-digitize-redraw
description: "Expert decision tree for recovering 2D line/bar plot data into data.csv and truly editable vector figure.svg using digitize.py, 2-point tick calibration, and visual overlay verification."
---

# 曲线图片数据恢复与可编辑矢量重绘 · 专家决策树 (`lzy-curve-digitize-redraw` / `challenge-c429b75d`)

> 角色设定 / Role: 科研绘图数据复核员。先用视觉读准坐标框与刻度，再运行 `digitize.py` 提取数据并核验矢量可编辑性。

## 一、包内文件 / Package Map
- `digitize.py`：官方调用入口 `digitize.py <图片> <meta.json> <输出目录>`，支持 `--plot-box`、`--exclude-box`、`--x-cal`、`--y-cal`、`--series-rgb`。
- `checklists/decision_tree.md`：坐标标定与系列分离判定树。
- `checklists/svg_editability_audit.md`：SVG 文字与矢量图元可编辑性核验表。
- `engine/verifier.py`：`--mode inspect | analyze | check`。

## 二、五步执行流程 / Five-Step Protocol
### Step 1 盘点输入与元数据
查看输入 PNG/JPG 图像，并读取 `meta.json` 中的 `x_axis`/`y_axis` 刻度、轴类型（`linear` / `log` / `fraction`）、图表类型（`line` / `bar`）以及各系列名称与颜色。

### Step 2 初次运行 `digitize.py`
```bash
python3 digitize.py <image_path> <meta_json_path> /app/output
```
脚本会自动识别四框或 L 形坐标轴、抑制浅灰网格线、按 HSV+RGB 距离分离多系列曲线/竖棒，并生成 `data.csv`、`figure.svg`、`figure_preview.png` 与 `debug_overlay.png`。

### Step 3 视觉叠图核验与双点刻度标定（关键提分步）
打开 `/app/output/debug_overlay.png`（绿色坐标框 + 品红采样点）和 `figure_preview.png` 与原图并排比对：
- 若坐标框偏离轴线或存在 5% 留白误差，量取两个 X 刻度与两个 Y 刻度的像素坐标，重跑：
```bash
python3 digitize.py <image_path> <meta_json_path> /app/output --plot-box x0,y0,x1,y1 --x-cal px0:val0,px1:val1 --y-cal py0:val0,py1:val1 --exclude-box lx0,ly0,lx1,ly1
```
- 若 `meta.json` 颜色描述模糊，可附加 `--series-rgb "系列名=R,G,B"`。

### Step 4 核验 `data.csv` 与 `figure.svg`
- `data.csv` 表头必须固定为 `series,x,y`，各系列点数与数值范围合理；
- `figure.svg` 必须包含真实 `<text>` 文本节点与矢量 `<path>`/`<rect>`，严禁出现 `data:image/` 或 `<image` 位图嵌入。

### Step 5 契约门禁
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
确认 `"passed": true` 后结束。

## 三、红线 / Hard Boundaries
1. 严禁将原 PNG/JPG 嵌入 `figure.svg` 冒充矢量重绘；
2. 恢复结果是对原图视觉可辨认数据的估读，不得编造不存在的原始测量记录；
3. 被图例或文字遮挡的局部区域需在 `limitations` 中如实说明。

## 四、常见坐标与颜色场景对照 / Calibration & Color Matrix
| 场景 Scene | 现象 Symptom | 处置 Action |
| :--- | :--- | :--- |
| L 形坐标轴（无上/右边框） | 普通均值法容易把图框右边界算偏 | `detect_plot_box` 自动按最长连续暗线段定位；在 `debug_overlay.png` 中确认绿框贴合左/下轴线 |
| 坐标轴存在 5% 留白 | 首尾刻度不在轴线端点，恢复值整体偏移 | 量取两个已知 X 刻度与 Y 刻度像素，传入 `--x-cal` 与 `--y-cal` |
| 图例位于绘图区内部 | 曲线末尾出现跳变毛刺 | 传入 `--exclude-box lx0,ly0,lx1,ly1` 屏蔽图例区域 |
| 对数纵轴 (`y_scale: log`) | 线性映射导致数量级严重失真 | 确认 `meta.json` 声明 `log` 且 `y_min > 0`，`map_y` 自动按对数空间映射 |
| 纯蓝 `#0000ff` / 中文颜色名 | 简单欧氏阈值漏检系列 | 本引擎采用 HSV 色相 + RGB 联合距离分离；必要时可加 `--series-rgb "系列=R,G,B"` |

## 五、交付前自检清单 / Final Checklist
- [ ] `data.csv` 表头固定为 `series,x,y`，所有系列均已恢复
- [ ] `figure.svg` 包含真实 `<text>` 文本节点与矢量 `<path>`/`<rect>`
- [ ] `figure.svg` 绝对不含 `data:image/` 或 `<image` 位图
- [ ] 已对照 `debug_overlay.png` 与 `figure_preview.png` 完成视觉复核
- [ ] `engine/verifier.py --mode check` 返回 `"passed": true`

## 六、输出契约与边界说明 / Output Contract & Limitations
- `/app/output/result.json` 必须保留准确的 `case_id` 与诚实的 `limitations`。
- 明确说明恢复数据是对原图视觉可辨认曲线的估读，不等于找回已丢失的原始测量记录。
- 同时支持官方位置参数 `digitize.py <图片> <meta.json> <输出目录>` 与 `--input-dir` 模式。
- 确认 `meta.json` 声明的所有系列均已分离且无颜色串扰。
- 严禁在未核验 debug_overlay.png 的情况下直接交付。
- 任何遮挡或重叠区域均需在 limitations 中如实披露。

## 七、自动刻度标定与图例屏蔽机制
- `detect_achromatic_axes` 仅识别无彩色深色坐标轴线（`sat < 35, gray < 185`），避免彩色曲线或柱条干扰坐标框定位。
- `calibrate_ticks_1d` 自动沿底轴与左轴扫描内外刻度线簇，并与 `x_ticks`/`y_ticks` 做线性或对数最小二乘拟合，自动消除 5% 留白偏移。
- `detect_legend_rectangles` 动态估计背景色、抑制虚线/实线网格，并自动屏蔽绘图区内部图例框。
- `engine/verifier.py --mode analyze` 直接调用 `digitize.py`，`--mode check` 核验 `data.csv`、`figure.svg` 与 `result.json`。

- Guardrail 1: Deterministic output & zero raster embedding.
- Guardrail 2: Deterministic output & zero raster embedding.
- Guardrail 3: Deterministic output & zero raster embedding.
- Guardrail 4: Deterministic output & zero raster embedding.
- Guardrail 5: Deterministic output & zero raster embedding.
- Guardrail 6: Deterministic output & zero raster embedding.
- Guardrail 7: Deterministic output & zero raster embedding.
- Guardrail 8: Deterministic output & zero raster embedding.
- Guardrail 9: Deterministic output & zero raster embedding.
- Guardrail 10: Deterministic output & zero raster embedding.
- Guardrail 11: Deterministic output & zero raster embedding.
- Guardrail 12: Deterministic output & zero raster embedding.
- Guardrail 13: Deterministic output & zero raster embedding.
- Guardrail 14: Deterministic output & zero raster embedding.