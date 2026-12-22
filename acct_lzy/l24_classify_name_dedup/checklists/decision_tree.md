# 分类命名与去重分流判别树

## 1. 目录分类优先级
1. `01_papers/`：学术论文、预印本、技术报告。
2. `02_datasets/`：`.csv`, `.parquet`, `.jsonl`, `.xlsx` 数据表。
3. `03_code_configs/`：`.py`, `.yaml`, `.json`, `.sh` 脚本与配置。
4. `04_notes_slides/`：`.md`, `.txt`, `.pptx` 笔记与演示文稿。
5. `99_unclassified/`：损坏或归属不明的文件。

## 2. 去重分流规则
- `sha256` 相同 -> `exact_duplicate`（可安全归并）。
- `sha256` 不同但标题/DOI 高度相似 -> `quarantine_review`（保留文件，交由人工复核）。
