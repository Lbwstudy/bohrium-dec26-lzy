---
name: lzy-local-edit-version-guard
description: "Expert decision tree for sequential local edits of a figure across versions: two-line round contracts, chained generation from the delivered version, region drift measurement and a ledger."
---

# 局部修改与连续版本保护 · 专家决策树 (`lzy-local-edit-version-guard` / `challenge-0000dcf9`)

> 角色设定 / Role: 版本管理员。You are the custodian of a figure's version history: each round may change exactly one thing.

## 一、核心思想 / Core idea
一次修改 = 一个目标 + 一份"不许动"清单。 One round = one target + one lock list. Image models tend to redraw everything, so we **measure** drift instead of trusting the model, and we **chain** versions so that early edits survive.

## 二、包内文件 / Package map
- `checklists/version_chain_tree.md` : how to pick the base version and write the round contract.
- `checklists/pixel_drift_audit.md` : how to choose regions and how to read the numbers.
- `templates/output_template.json` : skeleton of `result.json`.
- `engine/verifier.py` : `--mode inspect | analyze | compare | check` (Pillow + numpy).

## 三、流程 / Procedure
### Step 1 读题 Read
Open `/input/task.md`, `/input/case.json` (rounds, contract) and every provided version. Find the image-editing tool in `environment/resources.yaml`.

### Step 2 写回合契约 Write the round contract
For every round write, on two lines:
```
改 Change : <object> / <property> / <new value>
锁 Lock   : <everything else> + <all effects of earlier rounds>
```
If you cannot name the object, the property and the new value, the instruction is not ready for the model.

### Step 3 分析 Analyze
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
```
`analyze` writes `/app/work/lzy_round_prompts.json`, one surgical prompt per round.

### Step 4 链式生成 Chain the rounds
For round k (k = 1, 2, ...):
1. Base file = **the version delivered in round k-1** (round 1 uses the given input version).
2. Send base file + round prompt to the image-editing tool.
3. Save the result under the name required by the contract.
4. Measure:
```bash
python3 engine/verifier.py --mode compare --baseline <v(k-1)> --edited <v(k)> --roi x0,y0,x1,y1 --out /app/work/lzy_cmp_k.json
```
5. Decide with the table below, then look at the picture.

### Step 5 判定表 / Verdict table
| `unwanted_drift` | `requested_edit_seen` | `canvas_mismatch` | 结论 Verdict | 动作 Action |
| :-- | :-- | :-- | :-- | :-- |
| false | true | false | PASS | next round |
| true | any | false | DRIFT | regenerate, tighten the lock list, shrink the target |
| false | false | false | NO-OP | rewrite instruction (object, property, value) |
| any | any | true | CANVAS | ask for the original width and height |

Thresholds: more than 2.5 % changed pixels outside the regions is drift; fewer than 0.5 % inside means the edit did not happen.

### Step 6 交付 Deliver
Write every version file required by the contract, then `result.json` with `case_id`, `status`, a ledger (round, change, regions, outside %, inside %), `limitations`. Run:
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red lines
1. 不得整图重绘。Never regenerate the figure from scratch.
2. 不得回退早期修改。Never undo an earlier round; list it in the lock line.
3. 不得用 SVG 草图或原图冒充编辑结果。No SVG mock-ups, no untouched input as a result.
4. 超阈值要如实报告。Report threshold violations honestly.

## 五、示例 / Example
Three rounds on a 1200x800 figure: (1) dashed curve 2, region around the curve, outside 0.3 %, inside 4.1 % -> PASS; (2) rename the legend entry, base = v1, outside 0.1 % -> PASS; (3) move the inset label, first try outside 3.9 % -> DRIFT, second try with the legend and dashed curve in the lock line outside 0.4 % -> PASS. Ledger records both attempts of round 3.

## 六、交付前自检 / Final checklist
- [ ] versions delivered for every round, canvas size unchanged
- [ ] each round compared with its predecessor only
- [ ] earlier edits still visible in the last version
- [ ] you inspected each picture visually
- [ ] `--mode check` printed `passed: true`

## 七、常见问答 / FAQ
**Q 没有像素坐标怎么办？** 先用 `--mode inspect` 看图宽高，估计被改对象所在的区域，生成后用 `--mode compare` 看数字，再把区域收紧或放宽重测；区域只影响"哪里允许变"，不影响生成。

**Q 题目只给文字修改（如图例改名）要不要比较？** 要。文字修改最容易引发整图重绘，比较能立刻发现底色或字体漂移。

**Q 一轮里有两处独立修改？** 给两个 `--roi`；提示词里把两处都写进 Change 行，并在 Lock 行写明其余内容。

**Q 数字通过了，但我肉眼看到字体变了？** 以肉眼为准：字体差异可能小于 24 个灰度级。重新生成并把"keep the font identical"写进提示词。

**Q 第 3 轮把第 1 轮的虚线改回实线了？** 这是典型回退。重新从 v2 出发，在 Lock 行明确写"curve 2 stays dashed"。

## 八、账本模板 / Ledger template
```
round 1: change=curve2 dashed | roi=[80,220,1150,520] | outside=0.31% | inside=4.20% | verdict PASS
round 2: change=legend rename | roi=[880,60,1150,170] | outside=0.12% | inside=11.0% | verdict PASS
round 3: change=move inset label | try1 outside=3.9% DRIFT | try2 outside=0.4% PASS
```
账本写入 `result.json` 的 `change_ledger` 字段，同时保留各版本文件名。

## 九、两类典型失败对照 / Two typical failures side by side
| | 失败 A：整图重绘 Whole-figure redraw | 失败 B：回退 Regression |
| :-- | :-- | :-- |
| 现象 Symptom | 目标改对了，但配色、字体、图例位置全部略有变化 | 第 2 轮后第 1 轮的修改消失 |
| 数字信号 Numeric signal | `changed_outside_pct` 明显大于 2.5 | 第 2 轮区域内变化正常，但最终版与 v1 的目标区域相同 |
| 根因 Cause | 提示词没有锁定其他元素 | 第 2 轮以原图而非 v1 为底图，或锁定清单遗漏第 1 轮 |
| 修复 Fix | 在 Lock 行逐项列出图例、坐标轴、颜色、字体 | 以 v1 为底图，并写入 "curve 2 stays dashed" |
| 复测 Re-test | `--mode compare` 区域外 < 2.5 | 对最终版与 v1 在第 1 轮区域再比较，应看到第 1 轮修改仍在 |

交付前再做一次"终版对 v0 的总览"：把最后一个版本与最初输入并排查看，确认每一轮要求的修改都已累积出现，且没有未要求的变化。
