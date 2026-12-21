# SUBMISSION.md — lzy-exp-protocol-design (challenge-cf1995b5)

## 好任务
实验方案生成与优化需核查对照完整性、步骤依赖 DAG 无环性及预算算术。

## 好作品
采用“专家决策树 + 拓扑核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | check`）检测缺失对照、循环依赖与预算超限。

## 好效果
已在含缺阴性对照与循环依赖的 3 版本合成方案上实测通过。
