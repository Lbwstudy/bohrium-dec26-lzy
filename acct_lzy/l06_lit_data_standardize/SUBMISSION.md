# SUBMISSION.md — lzy-lit-data-standardize (challenge-f4bca185)

## 好任务
文献数据标准化需防止跨条件错并、保留原值与换算公式，并隔离未知单位。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | check`）按 `(paper_id, condition, metric)` 去重并隔离未知单位。

## 好效果
已在含同条件重复、不同温度条件与未知单位的合成文献 CSV 上实测通过。
