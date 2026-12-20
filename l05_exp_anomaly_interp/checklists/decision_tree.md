# Expert Decision Tree — 实验异常值检测与物理机制归因 (`challenge-8354c69a`)

## Core Invariants
- Separate instrument/sensor artifact from genuine physical signal
- Compare robust IQR/MAD and z-score flags against baseline
- Never silently delete flagged points

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Drift trends mistaken for point outliers | Disclose explicitly & apply conservative fallback |
| Multimodal baseline distributions | Disclose explicitly & apply conservative fallback |
