# 版面重排提示词指南 / Re-flow prompt guide (l42)

## First prompt
"重绘该关系图为{竖版/横版}页面 / redraw the relationship diagram on a {portrait/landscape} page. Node labels verbatim: <list>. Arrows (head on the right-hand name): E1: A => B, E2: ... Do not reverse, add or remove arrows. Do not overlap text. Keep generous spacing. White background."

## Layout wording
- Portrait: "arrange the nodes in horizontal tiers from top to bottom in dependency order".
- Landscape: "arrange the nodes in vertical columns from left to right".
- Crowded labels: "wrap long labels onto two lines, keep the font readable".

## Correction prompts
- Reversed: "Arrow E3 must start at B and end at C, head at C. Fix only E3; keep E1, E2, E4 unchanged."
- Extra arrow: "Remove the arrow between X and Y; it is not in the list. Keep everything else."
- Missing node: "Add node 'Z' in the second tier in the same style; keep everything else."
- Overlap: "Move the label of E5 to the right of its arrow; do not move boxes."
- Small canvas: "Use a larger canvas, at least 1200 px on the long side."

## Do not
Use words such as "beautify" or "improve"; they trigger restyling and loss of nodes. Do not resend only the failed arrow without the satisfied ones; they may regress.

## Log format
`round 1: E3 reversed -> fixed round 2; layout portrait 1200x1800; no remaining defects.`
