# SUBMISSION.md — lzy-multi-db-search (challenge-5c918ff0)

## 好任务
先统一字段，再按 DOI/标题去重并保留全部来源库标签。

## 好作品
采用专家决策树 + 函数式核查器 `engine/verifier.py`（`--mode inspect | analyze | check`）。

## 好效果
已在合成案例上完成 E2E 实测通过。
