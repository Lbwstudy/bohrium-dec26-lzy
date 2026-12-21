# SUBMISSION.md — lzy-formula-math-reasoning (challenge-7c37626c)

## 好任务
公式解析与数学推理需对齐符号定义、核验 SI 量纲齐次性并安全执行数值检验。

## 好作品
采用“专家决策树 + 量纲核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | check`）基于 `ast.parse` 安全核验 5 维 SI 量纲。

## 好效果
已在含 `F = m * a`（通过）与 `E = m * v`（拦截）的合成案例上实测通过。
