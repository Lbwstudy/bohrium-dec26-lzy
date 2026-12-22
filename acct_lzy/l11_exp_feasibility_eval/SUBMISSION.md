# SUBMISSION.md — lzy-exp-feasibility-eval (challenge-2e2c5820)

## 好任务
实验方案可行性评估需对 3 个候选版本做四态资源分类并给出可执行结论。

## 好作品
采用“专家决策树 + 四态核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | check`）输出 `已具备`/`可外协`/`需采购`/`不具备` 与三类可行性结论。

## 好效果
已在含三类结论的 3 版本合成可行性案例上实测通过。
