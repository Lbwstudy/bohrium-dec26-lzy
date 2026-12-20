#!/usr/bin/env python3
"""庐州月 verifier for l37_bilingual_terminology (challenge-4ca18f1d).

Domain: biostatistics and clinical-trial methodology (38-term seed library, sources B001-B010).

--mode inspect : list the workspace (cases, libraries, source-cards)
--mode analyze : C01 review | C02 offline construction | C03 maintenance (auto, or --stage c01|c02|c03)
--mode check   : contract check of result.json
Offline by design: no claim of network search is ever written.
"""
import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any

SEED = Path(__file__).resolve().parent.parent / "resources"
CARD_ROW = re.compile(r"^\s*[-*]\s*(?P<e>[^|]+?)\s*\|\s*(?P<z>[^|]+?)\s*\|\s*\"?(?P<q>[^|\"]*)\"?\s*\|\s*(?P<l>.+?)\s*$")


def read_json(p: Path | None, fallback: Any) -> Any:
    if p is None or not p.is_file():
        return fallback
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return fallback


def key(s: str) -> str:
    return re.sub(r"[\s\-_]+", " ", (s or "").strip().lower())


def locate(root: Path, fname: str) -> Path | None:
    for c in (root / fname, root / "cases" / "C01" / fname, root / "cases" / "C02" / fname, root / "cases" / "C03" / fname, SEED / fname):
        if c.is_file():
            return c
    return None


def harvest_cards(dirs: list[Path]) -> list[dict[str, str]]:
    """Every markdown bullet `- English | 中文 | "quote" | locator` in a source card becomes a candidate."""
    out = []
    for d in dirs:
        if not d.is_dir():
            continue
        for md in sorted(d.glob("*.md")):
            for ln in md.read_text(encoding="utf-8").splitlines():
                m = CARD_ROW.match(ln)
                if m and m.group("e").strip().lower() not in ("english", "en"):
                    out.append({"en": m.group("e").strip(), "zh": m.group("z").strip(), "quote": m.group("q").strip(),
                                "locator": m.group("l").strip(), "source": md.stem})
    return out


def stage_c01(rows: list[dict[str, Any]], evidence: list[dict[str, Any]], known_sources: set[str]) -> dict[str, Any]:
    linked: dict[str, list[dict[str, Any]]] = {}
    for e in evidence or []:
        linked.setdefault(str(e.get("term_id")), []).append(e)
    clean, hold, problems, ledger = [], [], [], []
    first_en: dict[str, str] = {}
    first_zh: dict[str, str] = {}
    for n, row in enumerate(rows, 1):
        tid = str(row.get("id") or f"T{n:03d}")
        en, zh, src = str(row.get("en", "")).strip(), str(row.get("zh", "")).strip(), str(row.get("source_id", "")).strip()
        has_ev = bool(linked.get(tid)) and (not known_sources or src in known_sources or any(str(e.get("source_id")) in known_sources for e in linked[tid]))
        twin = first_en.get(key(en)) or first_zh.get(key(zh))
        if twin:
            problems.append({"term_id": tid, "problem": "duplicate_form", "merged_into": twin})
            ledger.append({"request_id": f"AUDIT-{tid}", "action": "merge", "term_id": tid, "merged_into": twin, "before": row, "after": {"status": "merged"}, "rationale": "normalized EN/ZH form already present"})
            continue
        if not (en and zh and has_ev):
            held = dict(row, id=tid, status="pending_verification", reason="incomplete pair" if not (en and zh) else "no source-backed evidence")
            hold.append(held)
            problems.append({"term_id": tid, "problem": "unsupported_entry", "detail": held["reason"]})
            continue
        clean.append(dict(row, id=tid, status="confirmed_in_source"))
        first_en[key(en)] = tid
        first_zh[key(zh)] = tid
    return {"library": clean, "pending": hold, "issues": problems, "changes": ledger}


def stage_c02(brief: dict[str, Any], cards: list[dict[str, str]]) -> dict[str, Any]:
    wanted = [str(t.get("en", t) if isinstance(t, dict) else t) for t in (brief.get("topics") or brief.get("concepts") or [])]
    lib, ev, hold = [], [], []
    for w in wanted:
        hit = next((c for c in cards if key(c["en"]) == key(w)), None) or next((c for c in cards if key(w) in key(c["en"])), None)
        if hit:
            tid = f"N{len(lib) + 1:03d}"
            lib.append({"id": tid, "en": hit["en"], "zh": hit["zh"], "source_id": hit["source"], "status": "confirmed_in_source",
                        "usage_boundary": brief.get("scope", "as stated in the source card")})
            ev.append({"term_id": tid, "source_id": hit["source"], "quote": hit["quote"], "locator": hit["locator"]})
        else:
            hold.append({"id": f"P{len(hold) + 1:03d}", "en": w, "zh": "", "status": "pending_verification", "reason": "not found in provided source cards"})
    return {"library": lib, "evidence": ev, "pending": hold}


def stage_c03(rows: list[dict[str, Any]], requests: list[dict[str, Any]], cards: list[dict[str, str]]) -> dict[str, Any]:
    before_snapshot = json.loads(json.dumps(rows))
    table = {str(r["id"]): r for r in rows}
    ledger, hold = [], []
    for n, rq in enumerate(requests, 1):
        rid = str(rq.get("request_id") or rq.get("id") or f"REQ{n:02d}")
        kind = str(rq.get("action", "update")).lower()
        tid = str(rq.get("term_id", ""))
        note = rq.get("rationale") or rq.get("reason") or ""
        if rq.get("missing_fulltext") or kind == "defer":
            hold.append({"id": tid or rid, "en": rq.get("en", table.get(tid, {}).get("en", "")), "zh": rq.get("zh", table.get(tid, {}).get("zh", "")), "status": "pending_verification", "reason": "full text unavailable offline"})
            ledger.append({"request_id": rid, "action": "defer_to_pending", "term_id": tid or rid, "before": table.get(tid), "after": None, "rationale": note or "missing full text"})
        elif kind == "merge" and tid in table and str(rq.get("merged_into")) in table:
            old = dict(table[tid])
            table[tid].update({"status": "merged", "merged_into": str(rq["merged_into"])})
            ledger.append({"request_id": rid, "action": "merge", "term_id": tid, "merged_into": str(rq["merged_into"]), "before": old, "after": dict(table[tid]), "rationale": note})
        elif kind in ("add", "new"):
            hit = next((c for c in cards if key(c["en"]) == key(rq.get("en", ""))), None)
            if hit:
                nid = f"T{len(table) + 1:03d}"
                table[nid] = {"id": nid, "en": hit["en"], "zh": hit["zh"], "source_id": hit["source"], "status": "confirmed_in_source"}
                ledger.append({"request_id": rid, "action": "add", "term_id": nid, "before": None, "after": table[nid], "rationale": note or "backed by source card"})
            else:
                hold.append({"id": rid, "en": rq.get("en", ""), "zh": rq.get("zh", ""), "status": "pending_verification", "reason": "no card evidence for new term"})
                ledger.append({"request_id": rid, "action": "defer_to_pending", "term_id": rid, "before": None, "after": None, "rationale": "unsupported addition"})
        elif tid in table:
            old = dict(table[tid])
            for f in ("en", "zh", "definition", "usage_boundary"):
                if rq.get(f):
                    table[tid][f] = str(rq[f]).strip()
            ledger.append({"request_id": rid, "action": kind, "term_id": tid, "before": old, "after": dict(table[tid]), "rationale": note})
    return {"library": list(table.values()), "pending": hold, "changes": ledger, "stable_ids": all(str(s["id"]) in table for s in before_snapshot)}


def emit(out_dir: Path, bundle: dict[str, Any]) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    names = []
    for fname, k in (("library.json", "library"), ("pending-verification.json", "pending"), ("changes.json", "changes"), ("evidence.json", "evidence"), ("audit_issues.json", "issues")):
        if k in bundle:
            (out_dir / fname).write_text(json.dumps(bundle[k], ensure_ascii=False, indent=2), encoding="utf-8")
            names.append(fname)
    with (out_dir / "termbase.csv").open("w", encoding="utf-8", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["id", "en", "zh", "source_id", "status"])
        wr.writeheader()
        for e in bundle.get("library", []):
            wr.writerow({c: e.get(c, "") for c in ("id", "en", "zh", "source_id", "status")})
    return names + ["termbase.csv"]


def run_analyze(in_dir: Path, out: Path, stage: str | None) -> dict[str, Any]:
    case = read_json(locate(in_dir, "case.json"), {})
    rows = read_json(locate(in_dir, "existing-library.json"), [])
    evidence = read_json(locate(in_dir, "existing-evidence.json"), [])
    sources = read_json(locate(in_dir, "sources.json"), [])
    known = {str(s.get("source_id") or s.get("id")) for s in sources if isinstance(s, dict)}
    cards = harvest_cards([in_dir / "source-cards", in_dir / "cases" / "C02" / "source-cards", in_dir / "cases" / "C03" / "source-cards", SEED / "source-cards"])
    brief_p, req_p = locate(in_dir, "brief.json"), locate(in_dir, "change-requests.json")
    stage = stage or ("c03" if req_p else "c02" if brief_p else "c01")
    if stage == "c02":
        bundle = stage_c02(read_json(brief_p, {}), cards)
    elif stage == "c03":
        bundle = stage_c03(rows, read_json(req_p, []), cards)
    else:
        bundle = stage_c01(rows, evidence, known)
    res = {"case_id": case.get("case_id", "l37-case"), "challenge_id": "challenge-4ca18f1d", "status": "completed", "stage": stage,
           "offline_only": True, "domain": "biostatistics and clinical-trial methodology",
           "entries_count": len(bundle.get("library", [])), "pending_verification_count": len(bundle.get("pending", [])),
           "changes_count": len(bundle.get("changes", []))}
    if "stable_ids" in bundle:
        res["stable_ids"] = bundle["stable_ids"]
    res["files"] = emit(out.parent, bundle)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return res


def run_check(case_json: Path, result_json: Path) -> dict[str, Any]:
    if not result_json.is_file():
        return {"passed": False, "errors": [f"missing {result_json}"]}
    res = json.loads(result_json.read_text(encoding="utf-8"))
    errs = []
    if case_json.is_file():
        c = json.loads(case_json.read_text(encoding="utf-8"))
        errs += [f"missing required field: {k}" for k in (c.get("output_contract") or {}).get("required_fields", []) if k not in res]
        if c.get("case_id") and res.get("case_id") != c["case_id"]:
            errs.append("case_id mismatch")
    if res.get("stage") == "c02" and not res.get("offline_only"):
        errs.append("C02 must state offline_only")
    return {"passed": not errs, "errors": errs}


def main() -> int:
    ap = argparse.ArgumentParser(description="lzy verifier for l37 bilingual terminology (C01/C02/C03)")
    ap.add_argument("--mode", choices=["inspect", "analyze", "check"], required=True)
    ap.add_argument("--stage", choices=["c01", "c02", "c03"], default=None)
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json", default=None)
    ap.add_argument("--result-json", default="/app/output/result.json")
    ap.add_argument("--out", default="/app/output/result.json")
    a = ap.parse_args()
    out = Path(a.out)
    if a.mode == "inspect":
        d = Path(a.input_dir)
        res = {"challenge_id": "challenge-4ca18f1d", "files": sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file())[:120] if d.is_dir() else []}
    elif a.mode == "analyze":
        res = run_analyze(Path(a.input_dir), out, a.stage)
    else:
        cj = Path(a.case_json) if a.case_json else Path(a.input_dir) / "case.json"
        res = run_check(cj, Path(a.result_json))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "mode": a.mode}))
    return 0 if (a.mode != "check" or res.get("passed")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
