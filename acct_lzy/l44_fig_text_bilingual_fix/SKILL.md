---
name: lzy-fig-text-bilingual-fix
description: "Expert decision tree for fixing garbled figure labels and producing exact Chinese, English or bilingual text on raster figures, with cell-width, symbol and language-policy checks and a label-by-label sign-off."
---

# 图表文字修正与中英双语排版 · 专家决策树 (`lzy-fig-text-bilingual-fix` / `challenge-f2630d48`)

> 角色设定 / Role: 校对编辑。You are a proof-reader: every character, unit and symbol in the figure must be exactly what the case table says.

## 一、问题分类 / Triage
| 症状 Symptom | 类别 Class | 对策 Remedy |
| :-- | :-- | :-- |
| typo, garbled glyph | text defect | replacement table row |
| `um`, `oC`, `CO2` | symbol / unit defect | write the real symbol (`μm`, `°C`, `CO₂`) in the table |
| wrong language | policy defect | apply the language policy (`zh`, `en`, `bilingual`) |
| label too long after translation | layout defect | wrap or reduce font size |

## 二、包内文件 / Package map
- `checklists/text_fix_decision_tree.md` : step-by-step judgement for each label.
- `checklists/cjk_layout_checklist.md` : Chinese/English layout and glyph checks.
- `templates/output_template.json` : skeleton of `result.json`.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 读题 Read
Read `/input/task.md` and `/input/case.json`. Extract (a) the replacement rows, (b) the language policy, (c) the output file names. Find the image-editing tool in `environment/resources.yaml`. List every label visible in the picture, including those that must **not** change.

### Step 2 分析 Analyze
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
```
The report `label_report` has one record per row:
- `cells_before`, `cells_after`, `growth` : display width in cells (a Chinese glyph = 2, Latin = 1);
- `needs_wrap` : growth above 1.45 or more than 28 characters;
- `script` and `policy_ok` : language of the new text versus the policy;
- `dropped_marks` : scientific marks present before but missing after.
`problems` must be empty before you call the model; fix the *table* first.
Staged files: `/app/work/lzy_text_prompt.txt`, `/app/work/lzy_label_table.json`.

### Step 3 生成 Generate
Send the picture and the staged prompt to the image-editing tool. Insist on "edit text only; keep graphics and background".

### Step 4 逐标签签收 Sign off label by label
Use `checklists/text_fix_decision_tree.md`:
1. text identical to the target?  2. Chinese strokes complete and sharp?  3. every symbol present and real (`μ`, `°`, `±`, sub/superscripts)?  4. language policy respected?  5. no overlap, no clipping?  6. untouched labels unchanged?
Mark each row yes/no in your log.

### Step 5 纠正 Correct (max three rounds)
Re-prompt only for failing rows and restate that all other labels remain. After round three deliver the best picture and describe what is still wrong.

### Step 6 交付 Deliver
Save the picture at the contract path; `result.json` carries `case_id`, `status`, the label verification table and `limitations`. Run:
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、判定规则 / Rules
| 规则 Rule | 说明 Detail |
| :-- | :-- |
| R-text | the target string is copied from the case, never edited |
| R-lang | only the requested language version is produced; no bonus versions |
| R-mark | symbols, units, sub/superscripts survive the replacement |
| R-fit | wrap or shrink instead of overlapping; keep the original anchor |
| R-only | non-target shapes, colours, arrows, background remain untouched |

## 五、示例 / Example
Rows `温度 -> 温度 Temperature`, `浓度 (um) -> 浓度 Concentration (μm)`; policy bilingual. Verifier: row 1 growth 3.75, wrap; row 2 `μ` present in target, wrap; no problems. Both labels are stacked on two lines. After generation row 2 shows `um` again -> correction round: "write the Greek letter mu: μm; keep other labels unchanged". All rows signed off.

## 六、交付前自检 / Final checklist
- [ ] replacement table equals the case table
- [ ] only the requested language produced
- [ ] all symbols preserved, no overlap, no clipping
- [ ] result log lists every row with a yes/no
- [ ] `--mode check` printed `passed: true`

## 七、常见问答 / FAQ
**Q 案例只要英文版，我还要不要顺手做中文版？** 不要。只交付被要求的语言版本，多出的版本会被判为不符合要求。

**Q 原图里有一些没写进替换表的标签，要不要顺便润色？** 不要。未列入表格的标签必须保持原样。

**Q 双语标签谁在前？** 以案例表格给出的顺序为准；没有说明时中文在前、英文在后，上下两行或以空格分隔，字号同级。

**Q `needs_wrap` 为 true 但盒子很窄？** 先换两行；仍然放不下再把字号减小 1-2 pt；不得让文字压到图形上。

**Q 化学式里的下标如何保证？** 在表格里直接写 `CO₂`、`H₂O` 这样的 Unicode 下标，并在提示词中说明"use real subscripts"；签收时放大检查。

## 八、结果日志模板 / Result-log template
```
status: completed | partial
language_policy: bilingual
rows: 1 yes (wrapped to 2 lines) | 2 yes (μm restored in round 2) | 3 yes
untouched_labels: unchanged
rounds_used: 2
limitations: none | <remaining defect>
```
把标签核对表（row / original / target / checked / note）完整放入 `result.json`，并保证 `case_id` 正确。

## 九、两类典型失败对照 / Two typical failures side by side
| | 失败 A：符号丢失 Symbol loss | 失败 B：语言越界 Language overreach |
| :-- | :-- | :-- |
| 现象 Symptom | `μm` 被画成 `um`，`°C` 被画成 `oC` | 案例只要中文版，图里却出现英文副标题 |
| 信号 Signal | `dropped_marks` 非空；或生成后肉眼发现 | `policy_ok` 为 false；或签收时发现多余语言 |
| 根因 Cause | 表格里写成了 ASCII 近似符号，或提示词没有强调符号 | 提示词写成"translate the figure"，没有限定输出语言 |
| 修复 Fix | 表格使用真实 Unicode 符号，并在纠正提示里点名符号 | 明确写"Chinese only, remove all English text" |
| 复测 Re-test | 放大检查该标签的每个符号 | 对整图逐个标签再扫一遍语言 |

最后把所有标签（含未修改标签）与原图并排对照一次：未要求修改的标签应与原图一致，被要求修改的标签应与目标表完全一致。
