#!/usr/bin/env python3
"""庐州月 verifier for l42_diagram_arrow_layout (challenge-1233bebf).

--mode inspect  : list the workspace and raster geometry
--mode analyze  : validate edge topology, compute a layered layout, stage prompt files in /app/work
--mode check    : contract check of result.json (+ optional rendered image gate via --image)
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

try:
    from PIL import Image
except Exception:  # pragma: no cover
    Image = None

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "output_template.json"
SMALLEST_ACCEPTABLE = 600


def _name(n: Any) -> str:
    return str(n.get("id", n.get("label", ""))) if isinstance(n, dict) else str(n)


def _pairs(edges: list[Any]) -> list[dict[str, str]]:
    rows = []
    for e in edges:
        if isinstance(e, dict):
            rows.append({"src": str(e.get("from", e.get("source", ""))), "dst": str(e.get("to", e.get("target", ""))), "tag": str(e.get("label", ""))})
        elif isinstance(e, (list, tuple)) and len(e) >= 2:
            rows.append({"src": str(e[0]), "dst": str(e[1]), "tag": str(e[2]) if len(e) > 2 else ""})
    return rows


def validate_edge_topology(nodes: list[Any], edges: list[Any]) -> dict[str, Any]:
    names = [_name(n) for n in nodes]
    rows = _pairs(edges)
    seen: dict[tuple[str, str], int] = defaultdict(int)
    for r in rows:
        seen[(r["src"], r["dst"])] += 1
    loops = sorted({s for (s, d) in seen if s == d})
    repeated = [{"src": s, "dst": d, "times": c} for (s, d), c in seen.items() if c > 1]
    mutual = sorted({tuple(sorted((s, d))) for (s, d) in seen if s != d and (d, s) in seen})
    used = {x for (s, d) in seen for x in (s, d)}
    isolated = [n for n in names if n not in used]
    undeclared = sorted(u for u in used if names and u not in names)
    return {
        "nodes": len(names), "edges": len(rows), "self_loops": loops, "repeated_edges": repeated,
        "mutual_pairs": [list(m) for m in mutual], "isolated_nodes": isolated, "undeclared_endpoints": undeclared,
    }


def compute_layered_layout(nodes: list[Any], edges: list[Any]) -> dict[str, Any]:
    """Longest-path layering (Kahn); nodes on a cycle are reported separately."""
    names = [_name(n) for n in nodes] or sorted({x for r in _pairs(edges) for x in (r["src"], r["dst"])})
    succ: dict[str, set[str]] = {n: set() for n in names}
    indeg = {n: 0 for n in names}
    for r in _pairs(edges):
        s, d = r["src"], r["dst"]
        if s == d or s not in succ or d not in succ or d in succ[s]:
            continue
        succ[s].add(d)
        indeg[d] += 1
    depth = {n: 0 for n in names if indeg[n] == 0}
    ready = [n for n in names if indeg[n] == 0]
    while ready:
        cur = ready.pop(0)
        for nx in sorted(succ[cur]):
            depth[nx] = max(depth.get(nx, 0), depth[cur] + 1)
            indeg[nx] -= 1
            if indeg[nx] == 0:
                ready.append(nx)
    cyc = [n for n in names if n not in depth]
    tiers: dict[int, list[str]] = defaultdict(list)
    for n, k in depth.items():
        tiers[k].append(n)
    tier_list = [sorted(tiers[k]) for k in sorted(tiers)]
    widest = max((len(t) for t in tier_list), default=0)
    return {"tiers": tier_list, "tier_count": len(tier_list), "widest_tier": widest, "cyclic_nodes": cyc,
            "suggested_orientation": "portrait" if len(tier_list) >= 4 and widest <= 4 else "landscape"}


def verify_rendered_diagram(image: Path, orientation: str) -> dict[str, Any]:
    verdict: dict[str, Any] = {"image": str(image), "found": image.is_file(), "pass": False, "notes": []}
    if not image.is_file() or Image is None:
        verdict["notes"].append("image missing or Pillow unavailable")
        return verdict
    with Image.open(image) as im:
        w, h = im.size
    verdict.update({"width": w, "height": h})
    if max(w, h) < SMALLEST_ACCEPTABLE:
        verdict["notes"].append("both sides below 600 px")
    if orientation == "portrait" and w >= h:
        verdict["notes"].append("target portrait, picture is not taller than wide")
    if orientation == "landscape" and h > w:
        verdict["notes"].append("target landscape, picture is taller than wide")
    verdict["pass"] = not verdict["notes"]
    return verdict


def stage_prompt(nodes: list[Any], edges: list[Any], orientation: str, work: Path) -> dict[str, str]:
    work.mkdir(parents=True, exist_ok=True)
    rows = _pairs(edges)
    todo = []
    lines = []
    for i, r in enumerate(rows, 1):
        todo.append({"id": f"E{i}", "from": r["src"], "to": r["dst"], "label": r["tag"], "tick_head": False, "tick_tail": False})
        lines.append(f"E{i}: {r['src']} => {r['dst']}" + (f" [{r['tag']}]" if r["tag"] else ""))
    text = (
        f"任务 / Task: redraw the relationship diagram, {orientation} page.\n"
        "节点 / Nodes (verbatim): " + "; ".join(_name(n) for n in nodes) + "\n"
        "箭头 / Arrows (head on the right-hand name):\n" + "\n".join(lines) + "\n"
        "禁止 / Forbidden: reversing, adding or removing arrows; renaming nodes; overlapping text; cramped spacing.\n"
    )
    (work / "lzy_edit_prompt.txt").write_text(text, encoding="utf-8")
    (work / "lzy_edge_tickbox.json").write_text(json.dumps(todo, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"prompt": str(work / "lzy_edit_prompt.txt"), "tickbox": str(work / "lzy_edge_tickbox.json")}


def run_inspect(in_dir: Path) -> dict[str, Any]:
    pics = []
    if Image is not None and in_dir.is_dir():
        for p in sorted(list(in_dir.rglob("*.png")) + list(in_dir.rglob("*.jpg")) + list(in_dir.rglob("*.jpeg"))):
            try:
                with Image.open(p) as im:
                    pics.append({"file": p.name, "w": im.width, "h": im.height, "orientation": "portrait" if im.height > im.width else "landscape"})
            except Exception as exc:
                pics.append({"file": p.name, "error": str(exc)})
    files = sorted(p.relative_to(in_dir).as_posix() for p in in_dir.rglob("*") if p.is_file()) if in_dir.is_dir() else []
    return {"challenge_id": "challenge-1233bebf", "files": files[:80], "pictures": pics}


def run_analyze(in_dir: Path, out: Path, case_json: Path | None) -> dict[str, Any]:
    cp = case_json if case_json else in_dir / "case.json"
    case = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    nodes, edges = case.get("nodes") or [], case.get("edges") or case.get("relations") or []
    topo = validate_edge_topology(nodes, edges)
    layout = compute_layered_layout(nodes, edges)
    orient = case.get("target_layout") or case.get("orientation") or layout["suggested_orientation"]
    staged = stage_prompt(nodes, edges, orient, out.parent)
    tpl = json.loads(TEMPLATE.read_text(encoding="utf-8")) if TEMPLATE.is_file() else {}
    tpl.update({"case_id": case.get("case_id", "l42-case"), "challenge_id": "challenge-1233bebf", "status": "completed",
                "output_mode": "work_only", "topology": topo, "layout": layout, "orientation": orient, "staged": staged})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(tpl, ensure_ascii=False, indent=2), encoding="utf-8")
    return tpl


def run_check(case_json: Path, result_json: Path, image: Path | None, orientation: str) -> dict[str, Any]:
    if not result_json.is_file():
        return {"passed": False, "errors": [f"missing {result_json}"]}
    res = json.loads(result_json.read_text(encoding="utf-8"))
    errs = []
    if case_json.is_file():
        c = json.loads(case_json.read_text(encoding="utf-8"))
        errs += [f"missing required field: {k}" for k in (c.get("output_contract") or {}).get("required_fields", []) if k not in res]
        if c.get("case_id") and res.get("case_id") != c["case_id"]:
            errs.append("case_id mismatch")
    gate = verify_rendered_diagram(image, orientation) if image else None
    if gate and not gate["pass"]:
        errs += gate["notes"]
    return {"passed": not errs, "errors": errs, "image_gate": gate}


def main() -> int:
    ap = argparse.ArgumentParser(description="lzy verifier for l42 diagram arrows")
    ap.add_argument("--mode", choices=["inspect", "analyze", "check"], required=True)
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json", default=None)
    ap.add_argument("--result-json", default="/app/output/result.json")
    ap.add_argument("--image", default=None)
    ap.add_argument("--orientation", default="portrait")
    ap.add_argument("--out", default="/app/work/lzy_out.json")
    a = ap.parse_args()
    out = Path(a.out)
    if a.mode == "inspect":
        res = run_inspect(Path(a.input_dir))
    elif a.mode == "analyze":
        res = run_analyze(Path(a.input_dir), out, Path(a.case_json) if a.case_json else None)
    else:
        cj = Path(a.case_json) if a.case_json else Path(a.input_dir) / "case.json"
        res = run_check(cj, Path(a.result_json), Path(a.image) if a.image else None, a.orientation)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "mode": a.mode}))
    return 0 if (a.mode != "check" or res.get("passed")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
