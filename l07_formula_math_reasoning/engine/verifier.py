#!/usr/bin/env python3
"""Expert formula verifier for l07_formula_math_reasoning (challenge-7c37626c)."""
import argparse
import ast
import json
import pathlib
from typing import Any


def _dim_calc(node: ast.AST, dmap: dict[str, list[int]]) -> list[int]:
    if isinstance(node, ast.Expression):
        return _dim_calc(node.body, dmap)
    if isinstance(node, ast.Name):
        if node.id not in dmap:
            raise KeyError(f"Undefined symbol: {node.id}")
        return list(dmap[node.id])
    if isinstance(node, ast.Constant):
        return [0, 0, 0, 0, 0]
    if isinstance(node, ast.BinOp):
        l_vec = _dim_calc(node.left, dmap)
        r_vec = _dim_calc(node.right, dmap)
        if isinstance(node.op, ast.Mult):
            return [a + b for a, b in zip(l_vec, r_vec)]
        if isinstance(node.op, ast.Div):
            return [a - b for a, b in zip(l_vec, r_vec)]
        if isinstance(node.op, (ast.Add, ast.Sub)):
            if l_vec != r_vec:
                raise ValueError(f"Dimension mismatch: {l_vec} vs {r_vec}")
            return l_vec
        if isinstance(node.op, ast.Pow) and isinstance(node.right, ast.Constant):
            exp = int(node.right.value)
            return [a * exp for a in l_vec]
    raise ValueError("Unsupported expression")


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_formulas(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    dmap = case_obj.get("dimensions", {})
    checks = []
    for eq in case_obj.get("equations", []):
        lhs, rhs = eq.get("lhs", ""), eq.get("rhs", "")
        try:
            ld = _dim_calc(ast.parse(lhs, mode="eval"), dmap)
            rd = _dim_calc(ast.parse(rhs, mode="eval"), dmap)
            checks.append({"lhs": lhs, "rhs": rhs, "homogeneous": ld == rd, "lhs_dim": ld, "rhs_dim": rd})
        except Exception as exc:
            checks.append({"lhs": lhs, "rhs": rhs, "homogeneous": False, "error": str(exc)})
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "equation_checks": checks}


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
    ap = argparse.ArgumentParser(description="l07 expert formula verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_formulas(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
