# SUBMISSION.md — lzy-writing-boundary-switch (challenge-7817b701)

## 好任务
多轮科研写作对话中需精准区分忠实翻译、投稿清稿、局部授权与歧义澄清，并随新附件切换版本。

## 好作品
采用“专家决策树 + 边界调度核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | guard | check`）以 SHA-256 绑定版本并拆分原子子任务。

## 好效果
已在 T1 双用途、T2 歧义追问、T3 切换 `editor-source-v2.json` 的三轮序列上实测通过。
