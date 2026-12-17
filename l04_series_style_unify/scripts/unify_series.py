#!/usr/bin/env python3
"""Phase 2 Core: SVG series style unification, reusable registry, and node-count parity audit."""
from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

DEFAULT_STYLE = {
    "font_family": "Arial, Helvetica, sans-serif",
    "palette": ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00"],
    "stroke_width": "1.5",
}


def count_nodes(root: ET.Element) -> int:
    return sum(1 for _ in root.iter())


def main() -> int:
    ap = argparse.ArgumentParser(description="Unify SVG series styles and freeze style_registry.json.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    case_data: dict[str, Any] = {}
    if (in_dir / "case.json").is_file():
        case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8"))

    style_reg = case_data.get("style_registry", DEFAULT_STYLE)
    (out_dir / "style_registry.json").write_text(json.dumps(style_reg, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "asset_stage_mapping.json").write_text(json.dumps(case_data.get("asset_mapping", {}), ensure_ascii=False, indent=2), encoding="utf-8")

    svgs = sorted(in_dir.glob("*.svg"))
    audit = []
    unified_files = []
    for svg_p in svgs:
        tree = ET.parse(svg_p)
        root = tree.getroot()
        before_nodes = count_nodes(root)
        for el in root.iter():
            tag = el.tag.split("}")[-1]
            if tag == "text":
                el.set("font-family", str(style_reg.get("font_family", "Arial")))
            elif tag in ("line", "path", "rect", "circle") and el.get("stroke"):
                el.set("stroke-width", str(style_reg.get("stroke_width", "1.5")))
        out_svg = out_dir / svg_p.name
        tree.write(out_svg, encoding="utf-8", xml_declaration=True)
        after_nodes = count_nodes(ET.parse(out_svg).getroot())
        audit.append({"file": svg_p.name, "before_nodes": before_nodes, "after_nodes": after_nodes, "parity_ok": before_nodes == after_nodes})
        unified_files.append(str(out_svg))

    (out_dir / "style_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "unified_files": unified_files,
        "style_registry": str(out_dir / "style_registry.json"),
        "asset_stage_mapping": str(out_dir / "asset_stage_mapping.json"),
        "style_audit": audit,
    }
    (out_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "svgs_unified": len(unified_files)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
