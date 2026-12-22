# SUBMISSION.md — lzy-stat-analysis (challenge-c0e1e220)

## 好任务
统计分析常因忽略前提假设、只报 `p` 值不报效应量与 95% CI、或未做多重比较校正而导致误读。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | check`）支持直接读取 `.sqlite`/`.db` 与 `.csv`，计算描述统计、Welch `t`-test、`Cohen's d` 与 95% 置信区间。

## 好效果
已在合成双组 SQLite 数据库上实测通过，准确输出 `p_value`、`cohens_d` 与 `diff_ci_95`。
