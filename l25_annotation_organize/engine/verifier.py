#!/usr/bin/env python3
"""阅读批注与知识沉淀 engine for challenge-c050aaed"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-c050aaed"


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


def analyze(ws):
    case = ws["case"]
    anns = list(case.get("annotations") or [])
    for rel, txt in ws["texts"].items():
        for ln in txt.splitlines():
            if ln.strip():
                anns.append({"doc_id": rel, "quote": ln.strip(), "tags": ["note"], "kind": "note"})
    seen_pairs, deduped, orphans, tag_idx, doc_idx = set(), [], [], {}, {}
    for idx, a in enumerate(anns, 1):
        if not isinstance(a, dict):
            continue
        did = str(a.get("doc_id") or "").strip()
        quote = str(a.get("quote") or a.get("text") or "").strip()
        if not did:
            orphans.append({"index": idx, "quote": quote[:120], "reason": "missing_doc_id"})
            continue
        pair = (did, quote)
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        raw_tags = a.get("tags") or []
        if isinstance(raw_tags, str):
            raw_tags = re.split(r"[,;]+", raw_tags)
        tags = sorted({t.strip().lower() for t in raw_tags if str(t).strip()})
        item = {"id": f"A{len(deduped)+1}", "doc_id": did, "quote": quote, "tags": tags, "kind": a.get("kind", "highlight")}
        deduped.append(item)
        doc_idx.setdefault(did, []).append(item["id"])
        for tg in tags:
            tag_idx.setdefault(tg, []).append(item["id"])
    cards = [{"tag": tg, "annotation_ids": ids, "doc_count": len({d for aid in ids for d in doc_idx if aid in doc_idx[d]})}
             for tg, ids in sorted(tag_idx.items())]
    return {
        "annotations": deduped, "orphan_annotations": orphans,
        "tag_index": tag_idx, "doc_index": doc_idx, "concept_cards": cards,
        "counts": {"deduped": len(deduped), "orphans": len(orphans), "tags": len(tag_idx)},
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
