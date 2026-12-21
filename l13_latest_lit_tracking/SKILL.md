---
name: lzy-latest-lit-tracking
description: "Expert decision tree for 最新文献发现与追踪 (challenge-1e85736f): 跨库标识归一化、预印本转正追踪、延迟索引回填与撤稿预警。"
---

# 最新文献发现与追踪 · 专家决策树 (`lzy-latest-lit-tracking` / `challenge-1e85736f`)

> 角色设定 / Role: 文献增量追踪审计员。先归一化标识，再分流新增、转正更新、去重与撤稿，绝不把有限快照当成全网实时检索。

## 一、核心判定树 / Core Decision Tree
1. **标识归一化**：依次按 `doi`（小写去前缀）-> `arxiv_id`（去 `vN` 版本后缀）-> 归一化标题生成唯一键 `canonical_record_id`。
2. **四路分流**：
   - 未在旧快照出现 -> `new_items`
   - 已出现但状态/元数据变化（如 `preprint -> published`）-> `updated_items`
   - 已出现且无变化或同批重复 -> `suppressed_duplicates`
   - 含 `retracted`/`erratum`/`correction`/`withdrawn` -> `retractions_or_corrections`
3. **UTC 窗口与延迟回填**：若 `published_date < window.start <= indexed_date`，记入 `window_audit.delayed_indexing_backfills` 并计算 `idempotent_replay_hash`。

## 二、包内文件 / Package Map
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：增量分流与回填判定树。
- `checklists/provenance_and_bounds.md`：有限快照边界与幂等哈希规范。

## 三、三步执行流程 / Three-Step Protocol
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 严禁虚构远程数据库检索结果或全网召回率；
2. 严禁把预印本转正重复报成全新文献；
3. 严禁漏报撤稿或勘误通知。

## 五、交付前自检 / Final Checklist
- [ ] `--mode inspect` 与 `--mode analyze` 已执行
- [ ] `new_items`、`updated_items`、`suppressed_duplicates`、`retractions_or_corrections`、`window_audit` 完整
- [ ] `--mode check` 返回 `"passed": true`
