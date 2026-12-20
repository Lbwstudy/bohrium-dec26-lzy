# 版本链判定树 / Version chain tree (l43)

Q1 **Which file is the base of round k?**
- Round 1: the version given in the input.
- Round k > 1: the file you delivered for round k-1. Never the original again.

Q2 **What is the single change?** Name object, property, new value. If one of the three is missing, rewrite the instruction before calling the model.

Q3 **What must stay?** Everything else plus the cumulative effects of earlier rounds. Write them into the prompt as a sentence.

Q4 **Where is the region of interest?** The smallest box around the edited object plus 8-16 px. Several separate edits -> several boxes.

Q5 **After generation:**
- canvas size equal to the base? if not -> regenerate with the original size.
- compare numbers pass? if not -> see `pixel_drift_audit.md`.
- did you look at the picture and see the change? if not -> do not tick.

Prompt skeleton: "Edit the attached figure (version v{k-1}). Change only: {change}. Keep all other elements exactly as they are, including {lock list}. Keep the canvas {W}x{H}."

Traps: vague wording ("clean up"), forgetting an earlier change in the lock list, using the original as the base for every round (produces independent single-edit versions instead of a cumulative history).
