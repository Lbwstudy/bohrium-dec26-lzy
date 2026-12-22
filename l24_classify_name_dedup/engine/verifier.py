#!/usr/bin/env python3
"""科研文件分类命名与去重 engine for challenge-666fefb0"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-666fefb0"


def read_workspace(root):
    ws = {"case": {}, "texts": {}, "tables": {}, "jsons": {}}
    if not os.path.isdir(root):
        return ws
    for cur, _dirs, names in os.walk(root):
        for nm in sorted(names):
            fp = Path(cur) / nm
            rel = fp.relative_to(root).as_posix()
            ext = fp.suffix.lower()
            try:
                raw = fp.read_text(encoding="utf-8", errors="replace")
                if ext == ".json":
                    obj = json.loads(raw)
                    if nm in ("case.json", "input.json") and isinstance(obj, dict) and not ws["case"]:
                        ws["case"] = obj
                    else:
                        ws["jsons"][rel] = obj
                elif ext == ".csv":
                    ws["tables"][rel] = list(csv.DictReader(raw.splitlines()))
                elif ext in (".md", ".txt"):
                    ws["texts"][rel] = raw
            except (OSError, ValueError):
                continue
    return ws


def body_text(ws):
    extra = [ws["case"][k] for k in ("manuscript", "text", "draft", "content") if isinstance(ws["case"].get(k), str)]
    return "\n".join(list(ws["texts"].values()) + extra)


import hashlib

EXT_MAP = {
    ".pdf": "paper", ".tex": "manuscript", ".docx": "manuscript", ".doc": "manuscript",
    ".csv": "dataset", ".tsv": "dataset", ".xlsx": "dataset", ".parquet": "dataset",
    ".py": "code", ".r": "code", ".m": "code", ".sh": "code",
    ".png": "figure", ".jpg": "figure", ".svg": "figure", ".eps": "figure",
    ".pptx": "slide", ".ppt": "slide", ".md": "note", ".txt": "note",
    ".bib": "bibliography", ".ris": "bibliography", ".json": "config_or_data", ".yaml": "config_or_data",
}


def analyze(ws):
    root = Path(ws.get("root", ".")) if "root" in ws else None
    all_files = sorted(list(ws["texts"]) + list(ws["tables"]) + list(ws["jsons"]))
    seen_n, hashes, workorder, collisions, toks = {}, {}, [], [], []
    for rel in all_files:
        p = Path(rel)
        cat = EXT_MAP.get(p.suffix.lower(), "config_or_data")
        slug = re.sub(r"[^a-z0-9]+", "_", p.stem.lower()).strip("_")[:40] or "item"
        base = f"{cat}_{slug}{p.suffix.lower()}"
        cnt = seen_n.get(base, 0) + 1
        seen_n[base] = cnt
        canon = base if cnt == 1 else f"{cat}_{slug}_dup{cnt}{p.suffix.lower()}"
        if cnt > 1:
            collisions.append({"original": rel, "resolved": canon})
        raw_txt = ws["texts"].get(rel) or json.dumps(ws["jsons"].get(rel, ws["tables"].get(rel, "")), sort_keys=True)
        sha = hashlib.sha256(raw_txt.encode("utf-8", errors="replace")).hexdigest()
        rec = {"rel_path": rel, "category": cat, "canonical_name": canon, "sha256": sha}
        workorder.append(rec)
        hashes.setdefault(sha, []).append(rec)
        toks.append((rel, sha, set(re.findall(r"[a-z0-9]{3,}", raw_txt.lower()))))

    exact = [{"sha256": h, "files": [x["rel_path"] for x in g]} for h, g in hashes.items() if len(g) > 1]
    near = []
    for i in range(len(toks)):
        for j in range(i + 1, len(toks)):
            p1, h1, t1 = toks[i]
            p2, h2, t2 = toks[j]
            if h1 != h2 and t1 and t2:
                jac = len(t1 & t2) / len(t1 | t2)
                if jac >= 0.60:
                    near.append({"file_a": p1, "file_b": p2, "jaccard": round(jac, 3), "action": "manual_review_never_autodelete"})
    return {
        "workorder": workorder, "exact_duplicates": exact, "near_duplicate_candidates": near,
        "naming_collisions_resolved": collisions,
        "counts": {"total_files": len(workorder), "exact_dup_groups": len(exact), "near_dup_pairs": len(near)},
    }


def inspect_workspace(ws, root):
    return {
        "challenge_id": CID,
        "mode": "inspect",
        "input_dir": str(root),
        "case_json_found": bool(ws["case"]),
        "files": sorted(list(ws["texts"]) + list(ws["tables"]) + list(ws["jsons"])),
    }


def check_contract(case_p, res_p):
    cobj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    robj = json.loads(res_p.read_text(encoding="utf-8"))
    problems = []
    for field in cobj.get("output_contract", {}).get("required_fields", []):
        if field not in robj:
            problems.append("Missing field: " + field)
    for field in ("case_id", "status"):
        if not robj.get(field):
            problems.append("Missing " + field)
    return {"passed": not problems, "errors": problems, "case_id": robj.get("case_id")}


def main():
    ap = argparse.ArgumentParser(description=CID + " verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if args.mode == "check":
        cp = Path(args.case_json) if args.case_json else Path(args.input_dir) / "case.json"
        payload = check_contract(cp, Path(args.result_json))
    else:
        ws = read_workspace(args.input_dir)
        if args.mode == "inspect":
            payload = inspect_workspace(ws, args.input_dir)
        else:
            payload = analyze(ws)
            payload.setdefault("case_id", ws["case"].get("case_id", CID + "-case"))
            payload.setdefault("status", "completed")
            payload.setdefault("challenge_id", CID)
    dest.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
