# SUBMISSION.md — lzy-data-viz (challenge-9562cc8d)

## 好任务
科研数据可视化要求图表元素与 SQLite/CSV 源数据一一对应，配色对色盲友好，并输出 300-DPI PNG 与可编辑矢量 SVG。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | render | audit-fig | check`）使用 Okabe-Ito 调色板渲染 300-DPI PNG 与含 `<text>` 的真矢量 SVG，并通过 `--mode audit-fig` 拦截假矢量位图。

## 好效果
已在真实 SQLite 数据库上实测通过 `--mode render` 与 `--mode audit-fig`。
