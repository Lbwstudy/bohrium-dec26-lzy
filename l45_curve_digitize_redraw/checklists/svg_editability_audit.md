# SVG 可编辑性与数据契约核验表 / SVG Editability Audit (l45)

- [ ] `data.csv` 表头为 `series,x,y`，无空行或 NaN。
- [ ] `figure.svg` 包含 `<text` 标签（`svg.fonttype = 'none'`），文字可直接选中编辑。
- [ ] `figure.svg` 不含 `data:image/` 或 `<image` 位图。
- [ ] 坐标轴范围、刻度、轴名称、曲线/竖棒颜色与 `meta.json` 一致。
- [ ] `result.json` 包含准确 `case_id` 与诚实的 `limitations`。

## 实操核验命令 / Verification Commands
- 运行 `python3 digitize.py <图片> <meta.json> /app/output` 并打开 `debug_overlay.png` 核对绿框与品红点。
- 确认 `figure.svg` 中存在 `<text` 节点且不含 `data:image/`。
- 若存在内嵌图例或留白，务必使用 `--exclude-box` 与 `--x-cal`/`--y-cal` 重跑。
- 确认 `figure_preview.png` 与原图比例、坐标范围和图例位置一致。
- 确认 `data.csv` 无 NaN、Inf 或重复表头。
- 确认 `result.json` 正确记录 `data_csv` 与 `figure_svg` 路径。
