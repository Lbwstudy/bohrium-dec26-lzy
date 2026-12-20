# Expert Decision Tree — 科研文件接入、元数据抽取与版本管理 (`challenge-2bfd9194`)

## Core Invariants
- Inventory file types, sizes, hashes, and directory hierarchy
- Detect duplicate files and version diffs
- Warn explicitly on unreadable/restricted files

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Corrupted or zero-byte files | Disclose explicitly & apply conservative fallback |
| Encoding mismatches (UTF-8 vs GBK) | Disclose explicitly & apply conservative fallback |
