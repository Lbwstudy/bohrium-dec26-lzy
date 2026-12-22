#!/usr/bin/env python3
"""Expert visualization verifier for l03_data_viz (challenge-9562cc8d)."""
import argparse
import csv
import json
import pathlib
import sqlite3
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OKABE_ITO = ["#E69F00", "#56B4E9", "#009E73", "#0072B2", "#D55E00", "#CC79A7"]


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def _load_groups(input_dir: pathlib.Path) -> dict[str, list[float]]:
    groups: dict[str, list[float]] = {}
    dbs = sorted(list(input_dir.rglob("*.db")) + list(input_dir.rglob("*.sqlite")))
    csvs = sorted(input_dir.rglob("*.csv"))
    if dbs:
        with sqlite3.connect(dbs[0]) as conn:
            tbls = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            if tbls:
                for r in conn.execute(f"SELECT * FROM {tbls[0]}").fetchall():
                    if len(r) >= 2:
                        try:
                            groups.setdefault(str(r[0]), []).append(float(r[1]))
                        except (TypeError, ValueError):
                            pass
    elif csvs:
        with csvs[0].open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            for row in csv.DictReader(fh):
                vals = list(row.values())
                if len(vals) >= 2:
                    try:
                        groups.setdefault(str(vals[0]), []).append(float(vals[1]))
                    except (TypeError, ValueError):
                        pass
    return groups


def analyze_viz(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    groups = _load_groups(input_dir)
    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "recommended_chart": "grouped_boxplot" if len(groups) >= 2 else "histogram",
        "group_counts": {k: len(v) for k, v in groups.items()},
        "palette": OKABE_ITO[:max(1, len(groups))],
    }


def render_figure(input_dir: pathlib.Path, out_meta: pathlib.Path) -> dict[str, Any]:
    groups = _load_groups(input_dir)
    if not groups:
        groups = {"Sample": [1.0, 2.0, 3.0]}
    out_dir = out_meta.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    png_p = out_dir / "figure.png"
    svg_p = out_dir / "figure.svg"

    plt.rcParams["svg.fonttype"] = "none"
    fig, ax = plt.subplots(figsize=(6, 4), dpi=300)
    labels = [f"{k} (n={len(v)})" for k, v in groups.items()]
    means = [sum(v) / len(v) for v in groups.values()]
    ax.bar(range(len(labels)), means, color=OKABE_ITO[:len(labels)])
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_ylabel("Measured Value (unit)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(png_p, dpi=300)
    fig.savefig(svg_p)
    plt.close(fig)
    return {"status": "ok", "png": str(png_p), "svg": str(svg_p), "groups": len(groups)}


def audit_figure(fig_dir: pathlib.Path) -> dict[str, Any]:
    png_p = fig_dir / "figure.png"
    svg_p = fig_dir / "figure.svg"
    errs = []
    if not png_p.is_file():
        errs.append("Missing figure.png")
    else:
        with Image.open(png_p) as im:
            w, h = im.size
            if w < 600 or h < 400:
                errs.append(f"PNG too small: {w}x{h}")
    if not svg_p.is_file():
        errs.append("Missing figure.svg")
    else:
        svg_txt = svg_p.read_text(encoding="utf-8", errors="replace")
        if "<text" not in svg_txt:
            errs.append("SVG missing <text> elements")
        if "data:image/" in svg_txt or "<image" in svg_txt:
            errs.append("SVG contains embedded raster image")
    return {"passed": len(errs) == 0, "errors": errs}


def check_contract(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = []
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    for k in case_obj.get("output_contract", {}).get("required_fields", []):
        if k not in res_obj:
            errs.append(f"Missing field: {k}")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="l03 expert data viz verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "render", "audit-fig", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--fig-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    out_p = pathlib.Path(args.out)
    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_viz(pathlib.Path(args.input_dir))
    elif args.mode == "render":
        res = render_figure(pathlib.Path(args.input_dir), out_p)
    elif args.mode == "audit-fig":
        res = audit_figure(pathlib.Path(args.fig_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
