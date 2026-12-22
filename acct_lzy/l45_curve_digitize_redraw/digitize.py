#!/usr/bin/env python3
"""lzy-curve-digitize-redraw: Functional Curve & Bar Digitizer (challenge-c429b75d)."""
import argparse
import colorsys
import csv
import json
import math
import re
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Noto Sans CJK SC", "SimHei", "Microsoft YaHei", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

PALETTE_ZH_EN = {
    "blue": "#1f77b4", "darkblue": "#00008b", "navy": "#000080", "cyan": "#17becf",
    "orange": "#ff7f0e", "green": "#2ca02c", "red": "#d62728", "purple": "#9467bd",
    "brown": "#8c564b", "pink": "#e377c2", "gray": "#7f7f7f", "black": "#000000",
    "蓝": "#1f77b4", "深蓝": "#00008b", "红": "#d62728", "绿": "#2ca02c",
    "橙": "#ff7f0e", "紫": "#9467bd", "黑": "#000000", "灰": "#7f7f7f",
}


def decode_rgb_spec(raw: Any) -> tuple[str, np.ndarray]:
    if isinstance(raw, (list, tuple)) and len(raw) >= 3:
        vals = [float(x) * 255.0 if float(x) <= 1.0 else float(x) for x in raw[:3]]
        r, g, b = [max(0, min(255, int(round(v)))) for v in vals]
        return f"#{r:02x}{g:02x}{b:02x}", np.array([r, g, b], dtype=float)
    txt = str(raw or "#1f77b4").strip().lower()
    m = re.match(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)", txt)
    if m:
        r, g, b = [max(0, min(255, int(round(float(m.group(i)))))) for i in (1, 2, 3)]
        return f"#{r:02x}{g:02x}{b:02x}", np.array([r, g, b], dtype=float)
    for k, hx in PALETTE_ZH_EN.items():
        if k == txt or (k in txt and not txt.startswith("#")):
            txt = hx
            break
    hx = txt.lstrip("#")
    if len(hx) == 6:
        try:
            return f"#{hx}", np.array([int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)], dtype=float)
        except ValueError:
            pass
    return "#1f77b4", np.array([31.0, 119.0, 180.0], dtype=float)


def parse_chart_spec(meta: dict[str, Any], overrides: dict[str, np.ndarray] | None = None) -> dict[str, Any]:
    xa = meta.get("x_axis") if isinstance(meta.get("x_axis"), dict) else {}
    ya = meta.get("y_axis") if isinstance(meta.get("y_axis"), dict) else {}

    def _num(v: Any) -> float | None:
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
        if isinstance(v, str):
            s = v.strip().replace("^", "**")
            mp = re.match(r"^10\*\*([+-]?\d+(?:\.\d+)?)$", s)
            if mp:
                return 10.0 ** float(mp.group(1))
            try:
                return float(s)
            except ValueError:
                return None
        return None

    def _axis_bounds(ax: dict[str, Any], r_keys: tuple[str, ...], t_keys: tuple[str, ...], kmin: str, kmax: str, dlo: float, dhi: float):
        rt = ax.get("ticks")
        if rt is None:
            for tk in t_keys:
                if tk in meta:
                    rt = meta[tk]
                    break
        tvals, cats = [], []
        if isinstance(rt, list):
            for it in rt:
                nv = _num(it.get("value") if isinstance(it, dict) else it)
                if nv is not None:
                    tvals.append(nv)
                elif isinstance(it, str) and it.strip():
                    cats.append(it.strip())
        for rk in ("range", "limits"):
            if isinstance(ax.get(rk), list) and len(ax[rk]) == 2:
                return float(ax[rk][0]), float(ax[rk][1]), tvals, cats
        for fk in r_keys:
            if isinstance(meta.get(fk), list) and len(meta[fk]) == 2:
                return float(meta[fk][0]), float(meta[fk][1]), tvals, cats
        if len(tvals) >= 2:
            return min(tvals), max(tvals), tvals, cats
        if len(cats) >= 2:
            return 0.0, float(len(cats) - 1), [float(i) for i in range(len(cats))], cats
        lo, hi = ax.get("min", meta.get(kmin)), ax.get("max", meta.get(kmax))
        return (float(lo), float(hi), tvals, cats) if (lo is not None and hi is not None) else (dlo, dhi, tvals, cats)

    x_min, x_max, x_ticks, x_cats = _axis_bounds(xa, ("x_range", "xlim"), ("x_ticks", "xticks"), "x_min", "x_max", 0.0, 10.0)
    y_min, y_max, y_ticks, _ = _axis_bounds(ya, ("y_range", "ylim"), ("y_ticks", "yticks"), "y_min", "y_max", 0.0, 1.0)
    ys_raw = str(ya.get("scale") or ya.get("type") or meta.get("y_scale") or "").lower()
    if "log" in ys_raw or "对数" in ys_raw:
        y_scale = "log"
    elif any(k in ys_raw for k in ("frac", "ratio", "height", "relative", "proportion", "比例", "无刻度")) or (not y_ticks and ya.get("range") is None and meta.get("y_range") is None):
        y_scale = "fraction"
    else:
        y_scale = "linear"

    ctype = "bar" if any(k in str(meta.get("chart_type") or meta.get("type") or "line").lower() for k in ("bar", "柱", "棒")) else "line"
    raw_s = meta.get("series") or meta.get("curves") or [{"name": "S1", "color": "#1f77b4"}]
    if isinstance(raw_s, dict):
        raw_s = [{"name": k, **(v if isinstance(v, dict) else {"color": v})} for k, v in raw_s.items()]
    ov = overrides or {}
    s_out = []
    for i, item in enumerate(raw_s, 1):
        nm = str(item.get("name") or item.get("label") or f"S{i}") if isinstance(item, dict) else str(item)
        hx, rgb = decode_rgb_spec(item.get("color") if isinstance(item, dict) else "#1f77b4")
        if nm in ov:
            rgb = ov[nm]
            hx = f"#{int(rgb[0]):02x}{int(rgb[1]):02x}{int(rgb[2]):02x}"
        st = str(item.get("type", ctype)).lower() if isinstance(item, dict) else ctype
        s_out.append({"name": nm, "hex": hx, "rgb": rgb, "kind": "bar" if "bar" in st else "line"})

    return {
        "x_min": x_min, "x_max": x_max, "x_ticks": x_ticks, "x_cats": x_cats,
        "y_min": y_min, "y_max": y_max, "y_ticks": y_ticks, "y_scale": y_scale,
        "x_label": str(xa.get("label") or meta.get("x_label") or "X"),
        "y_label": str(ya.get("label") or meta.get("y_label") or "Y"),
        "title": str(meta.get("title") or "Digitized Figure"),
        "series": s_out, "plot_box": meta.get("plot_box"),
    }


def detect_achromatic_axes(arr: np.ndarray) -> tuple[int, int, int, int]:
    h, w, _ = arr.shape
    sat = arr.max(axis=2) - arr.min(axis=2)
    dark = (sat < 35.0) & (arr.mean(axis=2) < 185.0)

    def _span(m: np.ndarray) -> tuple[int, int, int]:
        if not np.any(m):
            return 0, 0, 0
        p = np.concatenate(([False], m, [False]))
        d = np.diff(p.astype(int))
        s, e = np.where(d == 1)[0], np.where(d == -1)[0] - 1
        k = int(np.argmax(e - s + 1))
        return int(e[k] - s[k] + 1), int(s[k]), int(e[k])

    hr = [(_span(dark[r, :]), r) for r in range(int(h * 0.02), int(h * 0.98))]
    vr = [(_span(dark[:, c]), c) for c in range(int(w * 0.02), int(w * 0.98))]
    hs = [(ln, s, e, r) for (ln, s, e), r in hr if ln >= w * 0.30]
    vs = [(ln, s, e, c) for (ln, s, e), c in vr if ln >= h * 0.30]
    sl, st, sr, sb = int(w * 0.10), int(h * 0.08), int(w * 0.92), int(h * 0.90)
    if hs:
        bot = [t for t in hs if t[3] > h * 0.50]
        top = [t for t in hs if t[3] < h * 0.45]
        if bot:
            bb = max(bot, key=lambda t: t[0])
            sb, sl, sr = bb[3], bb[1], bb[2]
        if top:
            st = min(top, key=lambda t: t[3])[3]
    if vs:
        lf = [t for t in vs if t[3] < w * 0.45]
        rt = [t for t in vs if t[3] > w * 0.55]
        if lf:
            lb = max(lf, key=lambda t: t[0])
            sl = lb[3]
            if not [t for t in hs if t[3] < h * 0.45]:
                st = lb[1]
        if rt:
            sr = max(rt, key=lambda t: t[3])[3]
    return (sl, st, sr, sb) if (sr - sl) >= w * 0.20 and (sb - st) >= h * 0.20 else (int(w * 0.10), int(h * 0.08), int(w * 0.92), int(h * 0.90))


def calibrate_ticks_1d(arr: np.ndarray, sl: int, st: int, sr: int, sb: int, x_ticks: list[float], y_ticks: list[float], y_scale: str):
    h, w, _ = arr.shape
    dark = ((arr.max(axis=2) - arr.min(axis=2)) < 35.0) & (arr.mean(axis=2) < 185.0)

    def _clusters(sig: np.ndarray) -> list[float]:
        idx = np.where(sig)[0]
        if len(idx) == 0:
            return []
        return [float(np.mean(g)) for g in np.split(idx, np.where(np.diff(idx) > 2)[0] + 1) if len(g) <= 6]

    xc, yc = None, None
    if len(x_ticks) >= 2:
        for b in (dark[min(h - 1, sb + 2):min(h, sb + 7), sl:sr + 1], dark[max(0, sb - 6):max(1, sb - 1), sl:sr + 1]):
            if b.shape[0] > 0:
                cs = [sl + c for c in _clusters(b.mean(axis=0) > 0.35)]
                if len(cs) == len(x_ticks):
                    m, c0 = np.polyfit(cs, sorted(x_ticks), 1)
                    xc = (float(sl), float(m * sl + c0), float(sr), float(m * sr + c0))
                    break
    if len(y_ticks) >= 2:
        ys_s = sorted(y_ticks, reverse=True)
        for b in (dark[st:sb + 1, max(0, sl - 6):max(1, sl - 1)], dark[st:sb + 1, min(w - 1, sl + 2):min(w, sl + 7)]):
            if b.shape[1] > 0:
                cs = [st + r for r in _clusters(b.mean(axis=1) > 0.35)]
                if len(cs) == len(ys_s):
                    if y_scale == "log" and all(v > 0 for v in ys_s):
                        m, c0 = np.polyfit(cs, [math.log10(v) for v in ys_s], 1)
                        yc = (float(st), 10.0 ** float(m * st + c0), float(sb), 10.0 ** float(m * sb + c0))
                    else:
                        m, c0 = np.polyfit(cs, ys_s, 1)
                        yc = (float(st), float(m * st + c0), float(sb), float(m * sb + c0))
                    break
    return xc, yc


def detect_legend_rectangles(sub: np.ndarray, exclude_boxes: list[tuple[int, int, int, int]], x0: int, y0: int) -> np.ndarray:
    work = sub.copy()
    bh, bw, _ = work.shape
    bg = np.median(work, axis=(0, 1))
    for ex0, ey0, ex1, ey1 in exclude_boxes:
        sx0, sy0, sx1, sy1 = max(0, ex0 - x0), max(0, ey0 - y0), min(bw, ex1 - x0), min(bh, ey1 - y0)
        if sx1 > sx0 and sy1 > sy0:
            work[sy0:sy1, sx0:sx1] = bg
    sat = work.max(axis=2) - work.min(axis=2)
    dist = np.linalg.norm(work - bg, axis=2)
    fg = dist > 28.0
    neut = (sat < 22.0) & fg
    fg[neut.mean(axis=1) > 0.25, :] = False
    fg[:, neut.mean(axis=0) > 0.25] = False

    frame = (sat < 25.0) & (work.mean(axis=2) < 210.0) & (dist > 25.0)
    rows = np.where(frame.mean(axis=1) > 0.08)[0]
    for rt in rows:
        cols = np.where(frame[rt, :])[0]
        if len(cols) < 2:
            continue
        lx0, lx1 = int(cols[0]), int(cols[-1])
        if not (bw * 0.08 <= (lx1 - lx0) <= bw * 0.48):
            continue
        for rb in rows:
            if (bh * 0.06 <= (rb - rt) <= bh * 0.42) and frame[rb, lx0:lx1 + 1].mean() > 0.70 and frame[rt:rb + 1, lx0].mean() > 0.70:
                fg[max(0, rt - 2):min(bh, rb + 3), max(0, lx0 - 2):min(bw, lx1 + 3)] = False
                break
    return fg


def build_series_masks(sub: np.ndarray, fg: np.ndarray, series_list: list[dict[str, Any]]) -> list[np.ndarray]:
    sat = sub.max(axis=2) - sub.min(axis=2)
    val = sub.max(axis=2)
    if len(series_list) == 1:
        c = fg & (sat > 22.0)
        return [c if np.any(c) else fg]
    norm = sub / 255.0
    r, g, b = norm[..., 0], norm[..., 1], norm[..., 2]
    cm, cn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    df = cm - cn
    h_arr = np.zeros_like(cm)
    nz = df > 1e-6
    h_arr[nz & (cm == r)] = ((g[nz & (cm == r)] - b[nz & (cm == r)]) / df[nz & (cm == r)]) % 6.0
    h_arr[nz & (cm == g)] = ((b[nz & (cm == g)] - r[nz & (cm == g)]) / df[nz & (cm == g)]) + 2.0
    h_arr[nz & (cm == b)] = ((r[nz & (cm == b)] - g[nz & (cm == b)]) / df[nz & (cm == b)]) + 4.0
    h_arr = (h_arr / 6.0) % 1.0

    chrom_fg, dark_fg = fg & (sat > 22.0), fg & (sat <= 22.0) & (val < 110.0)
    masks = [np.zeros(sub.shape[:2], dtype=bool) for _ in series_list]
    c_idx, a_idx, ths = [], [], []
    for i, s in enumerate(series_list):
        th, ts, tv = colorsys.rgb_to_hsv(*(s["rgb"] / 255.0))
        ths.append(th)
        (a_idx if (ts < 0.18 and tv < 0.45) else c_idx).append(i)
    for i in a_idx:
        masks[i] = dark_fg
    if c_idx:
        ds = [np.minimum(np.abs(h_arr - ths[i]), 1.0 - np.abs(h_arr - ths[i])) * 2.4 + (np.linalg.norm(sub - series_list[i]["rgb"], axis=2) / 441.67) * 0.65 for i in c_idx]
        stk = np.stack(ds, axis=0)
        bp, bs = np.argmin(stk, axis=0), np.min(stk, axis=0)
        for p, i in enumerate(c_idx):
            masks[i] = chrom_fg & (bp == p) & (bs < 0.68)
    return masks


def run_digitization(img_path: Path, raw_meta: dict[str, Any], out_dir: Path, ov_box=None, ex_boxes=None, x_cal=None, y_cal=None, s_rgb=None) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = parse_chart_spec(raw_meta, overrides=s_rgb)
    im = Image.open(img_path).convert("RGB")
    arr = np.asarray(im, dtype=float)
    h, w, _ = arr.shape
    sl, st, sr, sb = ov_box if ov_box else (tuple(int(v) for v in spec["plot_box"]) if spec["plot_box"] else detect_achromatic_axes(arr))
    axc, ayc = calibrate_ticks_1d(arr, sl, st, sr, sb, spec["x_ticks"], spec["y_ticks"], spec["y_scale"])
    x_cal = x_cal if x_cal is not None else axc
    y_cal = y_cal if y_cal is not None else ayc

    x0, y0, x1, y1 = max(0, sl + 2), max(0, st + 2), min(w, sr - 1), min(h, sb - 1)
    fg = detect_legend_rectangles(arr[y0:y1, x0:x1], list(ex_boxes or []), x0, y0)
    masks = build_series_masks(arr[y0:y1, x0:x1], fg, spec["series"])

    def _mx(px: float) -> float:
        if x_cal:
            return x_cal[1] + ((px - x_cal[0]) / max(1e-6, x_cal[2] - x_cal[0])) * (x_cal[3] - x_cal[1])
        return spec["x_min"] + ((px - sl) / max(1, sr - sl)) * (spec["x_max"] - spec["x_min"])

    def _my(py: float) -> float:
        if y_cal:
            t = (py - y_cal[0]) / max(1e-6, y_cal[2] - y_cal[0])
            if spec["y_scale"] == "log" and y_cal[1] > 0 and y_cal[3] > 0:
                return 10.0 ** (math.log10(y_cal[1]) + t * (math.log10(y_cal[3]) - math.log10(y_cal[1])))
            return max(0.0, min(1.0, y_cal[1] + t * (y_cal[3] - y_cal[1]))) if spec["y_scale"] == "fraction" else y_cal[1] + t * (y_cal[3] - y_cal[1])
        f = max(0.0, min(1.0, 1.0 - ((py - st) / max(1, sb - st))))
        if spec["y_scale"] == "log" and spec["y_min"] > 0 and spec["y_max"] > 0:
            return 10.0 ** (math.log10(spec["y_min"]) + f * (math.log10(spec["y_max"]) - math.log10(spec["y_min"])))
        return f if spec["y_scale"] == "fraction" else spec["y_min"] + f * (spec["y_max"] - spec["y_min"])

    rows, pts = [], []
    bh, bw = masks[0].shape
    fig, ax = plt.subplots(figsize=(6.8, 4.6), dpi=200)
    for sdef, m in zip(spec["series"], masks):
        xs, ys = [], []
        if sdef["kind"] == "bar":
            ch = m.sum(axis=0) > max(2, int(bh * 0.02))
            for cx in range(1, bw - 1):
                if not ch[cx] and ch[cx - 1] and ch[cx + 1]:
                    ch[cx] = True
            in_b, st_x, bars = False, 0, []
            for cx in range(bw):
                if ch[cx] and not in_b:
                    in_b, st_x = True, cx
                elif not ch[cx] and in_b:
                    in_b = False
                    bars.append((st_x, cx - 1))
            if in_b:
                bars.append((st_x, bw - 1))
            for bx0, bx1 in bars:
                if bx1 - bx0 < 2:
                    continue
                yi = np.where(m[:, bx0:bx1 + 1])[0]
                if len(yi):
                    ty = float(np.percentile(yi, 5))
                    xv, yv = round(_mx(x0 + 0.5 * (bx0 + bx1)), 4), round(_my(y0 + ty), 4)
                    xs.append(xv); ys.append(yv); rows.append((sdef["name"], xv, yv)); pts.append((int(x0 + 0.5 * (bx0 + bx1)), int(y0 + ty)))
            if xs:
                ax.bar(xs, ys, width=(spec["x_max"] - spec["x_min"]) / max(4, len(xs) * 2.2), color=sdef["hex"], label=sdef["name"], alpha=0.88)
        else:
            py_prev = None
            for px in range(0, bw, max(1, bw // 160)):
                yi = np.where(m[:, px])[0]
                if len(yi):
                    cs = np.split(yi, np.where(np.diff(yi) > 6)[0] + 1)
                    py = float(np.median(cs[0])) if (len(cs) == 1 or py_prev is None) else float(np.median(min(cs, key=lambda c: abs(float(np.median(c)) - py_prev))))
                    py_prev = py
                    xv, yv = round(_mx(x0 + px), 4), round(_my(y0 + py), 4)
                    xs.append(xv); ys.append(yv); rows.append((sdef["name"], xv, yv)); pts.append((int(x0 + px), int(y0 + py)))
            if xs:
                ax.plot(xs, ys, color=sdef["hex"], linewidth=2.0, label=sdef["name"])

    csv_p = out_dir / "data.csv"
    with csv_p.open("w", encoding="utf-8", newline="") as f:
        w_csv = csv.writer(f); w_csv.writerow(["series", "x", "y"]); w_csv.writerows(rows)
    ax.set_xlim(spec["x_min"], spec["x_max"])
    if spec["x_ticks"]:
        ax.set_xticks(spec["x_ticks"])
        if spec["x_cats"] and len(spec["x_cats"]) == len(spec["x_ticks"]):
            ax.set_xticklabels(spec["x_cats"])
    if spec["y_scale"] == "log" and spec["y_min"] > 0 and spec["y_max"] > 0:
        ax.set_yscale("log"); ax.set_ylim(spec["y_min"], spec["y_max"])
    elif spec["y_scale"] == "fraction":
        ax.set_ylim(0.0, 1.0)
    else:
        ax.set_ylim(spec["y_min"], spec["y_max"])
    if spec["y_ticks"] and spec["y_scale"] != "fraction":
        ax.set_yticks(spec["y_ticks"])
    ax.set_xlabel(spec["x_label"]); ax.set_ylabel(spec["y_label"]); ax.set_title(spec["title"])
    if rows:
        ax.legend(frameon=False)
    fig.tight_layout()
    svg_p = out_dir / "figure.svg"
    fig.savefig(svg_p); fig.savefig(out_dir / "figure_preview.png", dpi=200); plt.close(fig)
    dbg = im.copy(); dr = ImageDraw.Draw(dbg); dr.rectangle([sl, st, sr, sb], outline=(0, 200, 0), width=2)
    for sx, sy in pts[::2]:
        dr.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 0, 255))
    dbg.save(out_dir / "debug_overlay.png")
    stxt = svg_p.read_text(encoding="utf-8")
    return {
        "case_id": raw_meta.get("case_id", "l45-case"), "status": "completed",
        "plot_box_px": [sl, st, sr, sb], "points_recovered": len(rows),
        "editable_svg_text_confirmed": ("<text" in stxt) and ("data:image/" not in stxt) and ("<image" not in stxt),
        "data_csv": str(csv_p), "figure_svg": str(svg_p),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="lzy-curve-digitize-redraw CLI")
    ap.add_argument("pos_args", nargs="*")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--out-dir", default="/app/output")
    ap.add_argument("--plot-box", default=None)
    ap.add_argument("--exclude-box", action="append", default=[])
    ap.add_argument("--x-cal", default=None)
    ap.add_argument("--y-cal", default=None)
    ap.add_argument("--series-rgb", action="append", default=[])
    args = ap.parse_args()

    ov = tuple(int(v) for v in args.plot_box.split(",")) if args.plot_box else None
    ex = [tuple(int(v) for v in b.split(",")) for b in args.exclude_box]
    def _pc(s):
        a, b = s.split(","); p0, v0 = a.split(":"); p1, v1 = b.split(":")
        return float(p0), float(v0), float(p1), float(v1)
    xc = _pc(args.x_cal) if args.x_cal else None
    yc = _pc(args.y_cal) if args.y_cal else None
    srgb = {k.strip(): np.array([float(x) for x in v.split(",")], dtype=float) for k, v in (i.split("=", 1) for i in args.series_rgb)}

    if len(args.pos_args) == 3:
        im_p, mt_p, od = Path(args.pos_args[0]), Path(args.pos_args[1]), Path(args.pos_args[2])
        mt = json.loads(mt_p.read_text(encoding="utf-8")) if mt_p.is_file() else {}
        res = run_digitization(im_p, mt, od, ov, ex, xc, yc, srgb)
        (od / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"status": "ok", "points": res["points_recovered"]}))
        return 0

    in_d = Path(args.input_dir)
    cp = Path(args.case_json) if args.case_json else (in_d / "meta.json" if (in_d / "meta.json").is_file() else in_d / "case.json")
    mt = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    od = Path(args.out).parent if args.out else Path(args.out_dir)
    imgs = sorted(list(in_d.rglob("*.png")) + list(in_d.rglob("*.jpg")) + list(in_d.rglob("*.jpeg")))
    res = run_digitization(imgs[0], mt, od, ov, ex, xc, yc, srgb) if imgs else {"case_id": mt.get("case_id", "l45-case"), "status": "no_image", "points_recovered": 0}
    (Path(args.out) if args.out else od / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
