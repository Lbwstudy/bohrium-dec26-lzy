# SUBMISSION.md — lzy-sci-figure-interp (challenge-f35e4ca5)

## 好任务
临床与生物医学图表解析要求读准线性/对数/双纵轴、提取误差线与显著性标记、区分直接读数与推断，并对未提供原图的图注明确留白不编造。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`checklists/decision_tree.md` 与 `checklists/evidence_and_gaps.md` 规范三层证据标注与缺失图注处理，`engine/verifier.py`（`--mode inspect | analyze | check`）结合 Pillow 与 NumPy 自动分析图像像素与表格单位并检测 `missing_visual_gaps`。

## 好效果
在合成多曲线图、CSV 误差表与缺失图注的测试中实测通过，能够稳定输出结构化定位并拦截非法证据标签。
