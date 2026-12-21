# SUBMISSION.md — lzy-discussion-hedge-prevent (challenge-b54a152b)

## 好任务
医学与科研论文讨论起草时，需防止把提纲中的待核实问题写成既定缺陷，并确保交付干净的讨论正文而不附带来源表。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | gate | check`）完成四桶分流，并用 `--mode gate` 校验字数区间与正文零表格泄露。

## 好效果
已在合成提纲与字数预算 `[80, 140]` 案例上实测通过，成功拦截泄露表格与超限字数。
