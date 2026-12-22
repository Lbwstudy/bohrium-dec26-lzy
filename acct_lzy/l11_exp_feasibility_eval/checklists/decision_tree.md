# 六关口判定树 (l11)

| 关口 | 输入键 | 通过 | 风险 | 失败 |
| :--- | :--- | :--- | :--- | :--- |
| 设备量程 | `equipment[].required_range/available_range` | 全部覆盖 | 一半以上覆盖 | 少于一半 |
| 试剂预算 | `reagents[].cost*qty`、`budget` | ≤0.90 | ≤1.00 | >1.00 |
| 排期与机时 | `timeline.required_days/available_days/slots` | ≤0.90 | ≤1.00 | >1.00 或槽位不足 |
| 统计功效 | `effect_size`、`n_per_group` | n≥所需 | n≥70% | 更低 |
| 对照设置 | `controls[]` | 阳性+阴性 | 缺其一 | 无 |
| 安全合规 | `safety.hazards/approvals` | 全部审批 | - | 任一未审批 |

阻断关口：设备量程与安全合规。比值 1.12 表示需求比现有容量多 12%。
