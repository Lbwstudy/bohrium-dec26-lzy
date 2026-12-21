# SUBMISSION.md — lzy-data-cleaning (challenge-a0e888fa)

## 好任务
科研数据清洗中常见 `-999`/`NA`/`<LOD` 与真值 `0` 混淆、均值强行填补、近似重复漏删以及单位换算不可逆等问题。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | clean | check`）分离哨兵缺失与真值 `0`（零均值插补），按规范化主键识别近似重复，并记录可逆单位换算与行数对账。

## 好效果
已在含 `-999`、`NA`、真值 `0`、近似重复键及 `mg/L` vs `μg/mL` 的合成脏数据 CSV 上实测通过。
