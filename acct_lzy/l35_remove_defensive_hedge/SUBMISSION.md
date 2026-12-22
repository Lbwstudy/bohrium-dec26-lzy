# SUBMISSION.md — lzy-remove-defensive-hedge (challenge-44dab433)

## 好任务
临床与生物医学论文讨论改写时，需清除无据疑虑与空泛退让，同时严格保住非随机设计边界、阴性结果与锁定片段。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | diff | check`）逐句区分三类冗余设防与四类受保护边界，并通过 `--mode diff` 核验锁定片段与数字零丢失。

## 好效果
已在合成临床观察性队列稿件上实测通过，能准确锁定边界句并拦截锁定片段篡改。
