---
name: lzy-diagram-arrow-layout
description: "Expert decision tree for repairing arrow direction and re-flowing relationship diagrams: ask the right questions, compile the edit prompt with the verifier, call the image-editing model and sign off every arrow."
---

# 关系图箭头校正与版面重排 · 专家决策树 (`lzy-diagram-arrow-layout` / `challenge-1233bebf`)

> 角色设定 / Role: 你是一位审稿级科研绘图编辑。You act as a figure editor who signs off a diagram only when every arrow has been personally checked.

## 一、先问五个问题 / Five questions before touching anything
| # | 问题 Question | 答案来自 Where the answer comes from | 若答案缺失 If missing |
| :-- | :-- | :-- | :-- |
| Q1 | 需要的关系是什么？What relations are required? | `/input/case.json` (`edges` / `relations`) and `task.md` | stop and read the task again; never guess from the picture |
| Q2 | 目标版面是竖版还是横版？Target page? | `target_layout` / `orientation`; otherwise verifier suggestion | use `--mode analyze` suggestion, say so in notes |
| Q3 | 节点标签是否必须逐字保留？Labels verbatim? | default yes | translate only when the case asks |
| Q4 | 哪个工具能改图？Which tool edits images? | `environment/resources.yaml` | declare `status: partial`, do not fake a picture |
| Q5 | 交付文件名与字段？Deliverable names and fields? | `output_contract` | read it before writing anything |

## 二、仓库结构 / Package map
- `checklists/edge_audit_tree.md` : decision tree for judging each arrow.
- `checklists/reflow_prompt_guide.md` : wording of the first prompt and of correction prompts.
- `templates/output_template.json` : skeleton of `result.json`.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、执行流程 / Procedure
### Step 1 盘点 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
Look at the list of pictures and their orientation. Open each picture and describe in one sentence what its arrows currently say.

### Step 2 分析 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
```
`topology` tells you whether the *given relations* contain self loops, repeated edges, mutual pairs, isolated or undeclared nodes. `layout` gives tiers (rows or columns), the widest tier and a suggested orientation. The same call writes two staged files:
- `/app/work/lzy_edit_prompt.txt` : bilingual prompt with the verbatim node list and the arrows `E1 ... En` written as `src => dst`.
- `/app/work/lzy_edge_tickbox.json` : a tick-box list, one record per arrow.

### Step 3 生成 Generate
Hand the original picture, the staged prompt and the orientation to the image-editing tool from Q4. Ask for a raster picture. Do not draw anything yourself.

### Step 4 逐箭头签收 Sign off arrow by arrow
Open the generated picture and apply `checklists/edge_audit_tree.md` to every record of the tick-box list:
1. Is the arrowhead at the **dst** end?  2. Does the tail touch the **src** box?  3. Does the line avoid every third box and every label?  4. Is the label (if any) next to its arrow?
Tick `tick_head` and `tick_tail` only after looking. One wrong arrow means the round fails.

### Step 5 纠正 Correct (max three rounds)
Re-prompt with a *targeted* sentence (see `reflow_prompt_guide.md`) and keep the satisfied arrows listed as "unchanged". After round three stop and report the remaining defects.

### Step 6 交付 Deliver
Save the final picture at the contract path, fill `result.json` (case id, status, correction log, limitations) and run:
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --image /app/output/<figure>.png --orientation portrait --out /app/work/lzy_check.json
```
`passed: true` is mandatory.

## 四、判定规则 / Decision rules
| 情形 Situation | 判定 Verdict | 动作 Action |
| :-- | :-- | :-- |
| arrow reversed | FAIL round | regenerate, name the edge and its correct direction |
| arrow missing | FAIL round | regenerate, restate the whole arrow list |
| extra arrow not in the list | FAIL round | regenerate with "draw only the listed arrows" |
| node renamed or dropped | FAIL round | resend verbatim node list, "all N nodes remain" |
| label overlaps line or box | FAIL layout | move that label only; keep everything else |
| picture shorter than 600 px on both sides | FAIL gate | ask for larger canvas |
| orientation differs from target | FAIL gate | regenerate with explicit orientation |

## 五、不可违反的边界 / Hard boundaries
1. 不得用手绘 SVG 或未改动的原图冒充结果。Never submit a hand-made SVG or the untouched input as the result.
2. 不得编造关系，也不得悄悄"修正"输入关系中的自环、重复边；写进 `limitations`。Do not invent relations; report oddities.
3. 未亲自检查的箭头不得勾选。Only tick what you inspected.
4. `/app/output/` 只放最终图与 `result.json`；诊断文件在 `/app/work/`。

## 六、示例 / Worked example
Relations: `A=>B, B=>C, A=>D, D=>C`, target portrait. Verifier: 3 tiers `[A] [B,D] [C]`, no anomalies, suggestion landscape but the case demands portrait, so portrait is used. First picture: `D=>C` is reversed. Round 2 prompt: "Arrow E4 must run from D to C with the head at C; keep E1-E3 unchanged." Picture passes all four tick-boxes. Result log: `E4 re-pointed in round 2`, status `completed`.

## 七、交付前自检 / Final checklist
- [ ] all required arrows ticked after inspection
- [ ] node labels identical to the case
- [ ] orientation and resolution gate passed
- [ ] `result.json` has exact `case_id`, status, log, limitations
- [ ] `--mode check` printed `passed: true`

## 八、常见问答 / FAQ
**Q 输入图中的箭头与题目关系冲突，以谁为准？** 以 `case.json` / 题面给出的关系为准；图中现有箭头只是"待修正对象"。Relations in the case win over what the picture shows.

**Q 关系表里同一对节点出现两次怎么办？** 只画一条，并在 `limitations` 写明"input listed E2 twice"。

**Q 横版改竖版后某一层节点太多？** 先看 `widest_tier`：大于 4 时可把该层拆成两行，仍保持同层节点的相对顺序，同时在提示词里写明"two rows inside tier 2".

**Q 图里有颜色编码（红=抑制，蓝=促进）怎么办？** 颜色是关系的一部分：把"E3 红色/inhibition"写进该箭头的提示，并在签收时一并核对颜色。

**Q 模型把箭头画成了弯线可以吗？** 可以，只要两端接触正确的盒子、箭头朝向正确且不穿过其他对象。

## 九、结果日志模板 / Result-log template
```
status: completed | partial
orientation: portrait 1200x1800
arrows: E1 ok; E2 ok; E3 re-pointed in round 2; E4 ok
labels: all 6 node labels verbatim
rounds_used: 2
limitations: none | <what remains>
```
把该日志的核心字段放进 `result.json`，并保证 `case_id` 与输入完全一致。
