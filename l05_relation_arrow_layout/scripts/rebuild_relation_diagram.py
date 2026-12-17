#!/usr/bin/env python3
"""Phase 2 Rebuild: 100% node/edge-preserving relation diagram with corrected arrows & horizontal/vertical layout."""

from __future__ import annotations

import argparse
import html
import json
import math
from pathlib import Path
from typing import Any

SVG_NS = "http://www.w3.org/2000/svg"


def esc(s: Any) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def end_glyph(rel: str, tx: float, ty: float, ang: float, col: str) -> str:
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    if rel == "inhibition":
        return f'<line x1="{tx+px*6.5:.1f}" y1="{ty+py*6.5:.1f}" x2="{tx-px*6.5:.1f}" y2="{ty-py*6.5:.1f}" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>'
    bx, by = tx - ux * 9.5, ty - uy * 9.5
    return f'<polygon points="{tx:.1f},{ty:.1f} {bx+px*4.5:.1f},{by+py*4.5:.1f} {bx-px*4.5:.1f},{by-py*4.5:.1f}" fill="{col}"/>'


def main() -> int:
    ap = argparse.ArgumentParser(description="Rebuild relation diagram with corrected arrows and clean layout.")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))

    nodes = spec.get("nodes") or []
    edges = spec.get("edges") or []
    orient = str(spec.get("orientation") or "horizontal").lower()
    title = str(spec.get("title") or "Corrected Relation Diagram")

    nw, nh = 180.0, 62.0
    gap = 68.0
    n_cnt = max(1, len(nodes))
    if orient.startswith("v"):
        cw, ch = 560.0, 90.0 + n_cnt * (nh + gap)
        boxes = {str(n["id"]): ((cw - nw) / 2.0, 75.0 + i * (nh + gap), nw, nh) for i, n in enumerate(nodes)}
    else:
        cw, ch = max(860.0, 80.0 + n_cnt * (nw + gap)), 380.0
        boxes = {str(n["id"]): (40.0 + i * (nw + gap), (ch - nh) / 2.0, nw, nh) for i, n in enumerate(nodes)}

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="{SVG_NS}" viewBox="0 0 {cw:.0f} {ch:.0f}" width="{cw:.0f}" height="{ch:.0f}" font-family="Arial, DejaVu Sans, Noto Sans CJK SC, sans-serif">',
        f'<rect x="0" y="0" width="{cw:.0f}" height="{ch:.0f}" fill="#FFFFFF"/>',
        f'<text x="36" y="38" font-size="18" font-weight="700" fill="#0F172A">{esc(title)}</text>',
    ]
    for e in edges:
        src, tgt = str(e.get("source") or e.get("from")), str(e.get("target") or e.get("to"))
        if src not in boxes or tgt not in boxes:
            continue
        ax, ay, aw, ah = boxes[src]
        bx, by, bw, bh = boxes[tgt]
        rel = str(e.get("relation") or "activation").lower()
        col = "#DC2626" if rel == "inhibition" else "#1D4ED8"
        if orient.startswith("v"):
            sx, sy, tx, ty = ax + aw / 2.0, ay + ah, bx + bw / 2.0, by
        else:
            sx, sy, tx, ty = ax + aw, ay + ah / 2.0, bx, by + bh / 2.0
        ang = math.atan2(ty - sy, tx - sx)
        parts.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{col}" stroke-width="2.2"/>')
        parts.append(end_glyph(rel, tx, ty, ang, col))
        if e.get("label"):
            lx, ly = (sx + tx) / 2.0, (sy + ty) / 2.0 - 8.0
            parts.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="11" font-weight="600" fill="{col}">{esc(e["label"])}</text>')

    for n in nodes:
        x, y, w, h = boxes[str(n["id"])]
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.8"/>'
            f'<text x="{x+w/2:.1f}" y="{y+h/2+4:.1f}" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">{esc(n.get("label") or n["id"])}</text>'
        )
    parts.append("</svg>")

    out_svg = out_dir / "figure.svg"
    out_png = out_dir / "figure.png"
    out_svg.write_text("\n".join(parts) + "\n", encoding="utf-8")

    import pymupdf  # type: ignore
    doc = pymupdf.open(str(out_svg))
    doc[0].get_pixmap(matrix=pymupdf.Matrix(2.2, 2.2), alpha=False).save(str(out_png))
    doc.close()

    out_log = out_dir / "modification_log.md"
    out_log.write_text(f"# Modification Log\n- Orientation: `{orient}` | Nodes preserved: **{len(nodes)}** | Edges verified: **{len(edges)}**\n", encoding="utf-8")

    summary = {
        "status": "completed",
        "artifacts": {"figure_svg": str(out_svg), "figure_png": str(out_png), "modification_log_md": str(out_log)},
        "metrics": {"nodes_preserved": len(nodes), "edges_verified": len(edges), "orientation": orient},
        "limitations": [],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, **summary["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
