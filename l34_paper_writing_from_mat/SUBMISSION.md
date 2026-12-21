# SUBMISSION.md — lzy-paper-writing-from-mat (challenge-308a6fdc)

## 好任务
临床与科研论文从原始材料成文时，需保证所有数值、样本量与引文有据可查，缺项显式标 `[GAP]`，并交付完整可编辑正文而非提纲。

## 好作品
采用“专家决策树 + 轻量核查器”架构：`engine/verifier.py`（`--mode inspect | analyze | audit | check`）支持 `.docx` XML、`.csv/.tsv` 与 `.bib/.md` 事实提取，并用 `--mode audit` 自动拦截无据数字与孤立引文。

## 好效果
已在合成 `.docx` + `.csv` + `.md` 材料与含故意错误数字/引文的草稿上实测通过，准确检出 `ungrounded_numbers` 与 `orphan_citations`。
