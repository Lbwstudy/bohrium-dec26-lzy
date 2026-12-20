# 坐标标定与系列分离判定树 / Calibration Decision Tree (l45)

1. **四框还是 L 形坐标轴？** `detect_plot_box` 通过最长连续暗线段自动识别；在 `debug_overlay.png` 中核对绿色框是否紧贴轴线。
2. **是否存在留白（Padding）？** 若首尾刻度不在轴框边缘，量取两个已知刻度像素并传入 `--x-cal` 与 `--y-cal`。
3. **纵轴是对数还是比例？** 检查 `meta.json` 的 `y_scale`（`linear` / `log` / `fraction`），`map_y` 会自动按对数或高度比例映射。
4. **图例是否干扰曲线？** 若图例位于绘图区内，传入 `--exclude-box lx0,ly0,lx1,ly1` 屏蔽图例区域。

## 实操核验命令 / Verification Commands
- 运行 `python3 digitize.py <图片> <meta.json> /app/output` 并打开 `debug_overlay.png` 核对绿框与品红点。
- 确认 `figure.svg` 中存在 `<text` 节点且不含 `data:image/`。
- 若存在内嵌图例或留白，务必使用 `--exclude-box` 与 `--x-cal`/`--y-cal` 重跑。
