# SUBMISSION.md — lzy-exp-param-optim (challenge-ec02b694)

## 好任务
实验参数优化需在有限参数域与预算/机时合同下对 3 个候选版本做真实算术校验与排序。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | check`）校验有限域与成本/机时算术。

## 好效果
已在含越界参数与超预算版本的 3 方案合成案例上实测通过。
