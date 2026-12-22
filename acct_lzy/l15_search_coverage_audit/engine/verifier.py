#!/usr/bin/env python3
"""检索覆盖度审计 engine for challenge-0467f5db"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-0467f5db"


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


DB_UNIVERSE = ("pubmed", "web of science", "scopus", "ieee xplore", "arxiv", "embase")
FIELD_TAGS = ("[tiab]", "[mesh terms]", "[title/abstract]", "[mesh]", "ts=", "ti=", "ab=", "title-abs-key(", "all:", "ti:", "abs:")


def _norm_key(rec):
    doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", str(rec.get("doi") or "").strip().lower())
    return doi or re.sub(r"[^a-z0-9]+", "", str(rec.get("title") or "").lower())


def _query_issues(q):
    issues = []
    if q.count("(") != q.count(")"):
        issues.append("unbalanced_parentheses")
    if q.count('"') % 2:
        issues.append("unbalanced_quotes")
    if re.search(r"\b(AND|OR|NOT)\s*$|^\s*(AND|OR)\b|\b(AND|OR|NOT)\s+(AND|OR|NOT)\b", q):
        issues.append("dangling_boolean_operator")
    if not any(tag in q.lower() for tag in FIELD_TAGS):
        issues.append("no_field_tag")
    groups = re.findall(r"\(([^()]*\bOR\b[^()]*)\)", q)
    if not groups:
        issues.append("no_synonym_cluster")
    return issues, len(groups)


def analyze(ws):
    case = ws["case"]
    queries = case.get("queries") or ([case["query"]] if case.get("query") else [])
    audits = []
    for q in queries:
        text = q if isinstance(q, str) else str(q.get("query", ""))
        found, clusters = _query_issues(text)
        audits.append({"query": text, "issues": found, "synonym_clusters": clusters})
    dbs = [str(d).lower() for d in case.get("databases") or []]
    missing_dbs = [d for d in DB_UNIVERSE if not any(d in x for x in dbs)] if dbs else []
    seeds = [s for s in case.get("seed_papers") or [] if isinstance(s, dict)]
    pool = {_norm_key(r) for r in (case.get("retrieved") or case.get("results") or []) if isinstance(r, dict)}
    missed = [s for s in seeds if _norm_key(s) not in pool]
    recall = round(1 - len(missed) / len(seeds), 4) if seeds else None
    bias = []
    if dbs and not any("embase" in d or "pubmed" in d for d in dbs):
        bias.append("no biomedical database searched")
    if dbs and not any("arxiv" in d or "ieee" in d for d in dbs):
        bias.append("no preprint/engineering source searched")
    return {"query_audits": audits, "database_coverage": {"searched": dbs, "missing_from_standard_set": missing_dbs, "bias_notes": bias},
            "seed_paper_recall": recall, "missed_seed_papers": [{"id": s.get("id"), "title": s.get("title")} for s in missed],
            "totals": {"queries": len(audits), "seeds": len(seeds), "missed": len(missed)},
            "uncertainties": [] if queries else ["no queries supplied"]}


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
