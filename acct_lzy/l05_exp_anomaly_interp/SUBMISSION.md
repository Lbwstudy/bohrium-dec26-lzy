# SUBMISSION.md — lzy-exp-anomaly-interp (challenge-8354c69a)

## 好任务
临床与计算实验异常解释需遍历多表单工作簿，准确定位离群点并严格区分观测异常与未证实假说。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | check`）原生解析 `.xlsx` 多表单 XML 并用 MAD 稳健检测离群值。

## 好效果
已在合成多表单 `.xlsx` 含 10-sigma 离群值案例上实测通过。
