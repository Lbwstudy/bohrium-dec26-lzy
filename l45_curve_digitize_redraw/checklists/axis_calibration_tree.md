# Axis & Tick Calibration Guide
- Use `debug_overlay.png` (green `plot_box`, magenta points) to inspect spine alignment.
- For padded Matplotlib/Seaborn plots, measure 2 exact tick pixels and pass `--x-cal px0:val0,px1:val1 --y-cal py0:val0,py1:val1`.
- For inner legends overlapping curves, pass `--exclude-box lx0,ly0,lx1,ly1`.
