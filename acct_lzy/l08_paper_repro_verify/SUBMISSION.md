# SUBMISSION.md — lzy-paper-repro-verify (challenge-da62e8d4)

## 好任务
论文复现与方法验证需真实执行候选数值脚本，按 `abs_tol` 比对基准并归因差异。

## 好作品
采用“专家决策树 + 真实复现核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | check`）执行候选脚本并核对容差。

## 好效果
已在含双候选脚本的合成复现案例上实测通过。
