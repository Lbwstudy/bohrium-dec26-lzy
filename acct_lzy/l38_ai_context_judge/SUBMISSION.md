# SUBMISSION.md — lzy-ai-context-judge (ai-53cb5f80)

## 好任务
临床与生态学稿件中，脚本命中的 AI 特征往往承担定义、方法顺序或适用边界。本任务要求严格二元判别（`应修改`/`应保留`），不改写原文、不越界。

## 好作品
采用“专家决策树 + 原生 `.docx` XML 核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | validate | check`）提取黄色高亮锚点并校验二元标签与候选覆盖率。

## 好效果
已在含黄色高亮 `C01-1..C01-3` 的合成 `.docx` 上实测通过，准确提取锚点并拦截非二元标签。
