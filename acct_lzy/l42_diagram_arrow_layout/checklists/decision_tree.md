# 箭头判定树 / Edge audit tree (l42)

For every record `E<k>: src => dst` ask in this order:

1. **Does the picture contain exactly one arrow between these two boxes in this direction?**
   - none -> MISSING: regenerate and restate the list.
   - two -> DUPLICATE: ask to delete the extra arrow.
2. **Where is the arrowhead?**
   - at dst -> continue.
   - at src -> REVERSED: regenerate with "E<k> must end at dst".
   - at both ends -> only acceptable if the case asks for a double-headed arrow.
3. **Do both ends touch the boxes?** A floating end is a defect even when the direction is right.
4. **Does the line cross a third box or a label?** If yes, route around or move the label.
5. **Is the label (if any) close to this arrow and not to a neighbour?**

Special inputs:
- Self loop `A => A`: draw a small loop on A, mention it in limitations if it looks unintended.
- Mutual pair `A => B` and `B => A`: two separate arrows with a visible gap.
- Isolated node: keep it, same style, no arrow.

Tick `tick_head` after step 2 and `tick_tail` after step 3 only while looking at the generated picture.

Round bookkeeping: round number, defects found, prompt sentence used, result. Three rounds at most.
