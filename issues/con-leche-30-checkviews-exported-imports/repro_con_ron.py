#!/usr/bin/env python3
"""Standalone repro for ConLeche/Frontend/Olean/Module.lean:check_views_module missing exported.imports check."""
from __future__ import annotations
import os, struct, subprocess, sys, tempfile
from pathlib import Path

HEADER_SIZE = 88
DATA_START = 96
TAG_ARRAY = 246
TAG_STRING = 249

def scalar(n: int) -> int: return (n << 1) | 1
def word_up(n: int) -> int: return ((n + 7) // 8) * 8

class CompactRegion:
    def __init__(self, base: int):
        self.base = base
        self.buf = bytearray(DATA_START)
        self.buf[0:5] = b"olean"; self.buf[5] = 2; self.buf[6] = 1; self.buf[7:13] = b"4.35.0"
        struct.pack_into("<Q", self.buf, 80, base)
    def cur_addr(self) -> int: return self.base + len(self.buf)
    def _pad(self) -> None:
        rem = len(self.buf) % 8
        if rem: self.buf.extend(b"\x00" * (8 - rem))
    def add_ctor(self, tag: int, ptrs: list[int], scalars: bytes = b"") -> int:
        self._pad(); addr = self.cur_addr()
        sz = word_up(8 + 8 * len(ptrs) + len(scalars))
        self.buf.extend(struct.pack("<iHBB", 0, sz, len(ptrs), tag))
        for p in ptrs: self.buf.extend(struct.pack("<Q", p))
        self.buf.extend(scalars)
        pad = sz - (8 + 8 * len(ptrs) + len(scalars))
        if pad: self.buf.extend(b"\x00" * pad)
        return addr
    def add_string(self, s: str) -> int:
        self._pad(); addr = self.cur_addr(); raw = s.encode("utf-8") + b"\x00"; sz = len(raw); total = word_up(32 + sz)
        self.buf.extend(struct.pack("<iHBB", 0, 0, 0, TAG_STRING))
        self.buf.extend(struct.pack("<QQQ", sz, sz, len(s))); self.buf.extend(raw)
        if total > 32 + sz: self.buf.extend(b"\x00" * (total - 32 - sz))
        return addr
    def add_array(self, elems: list[int]) -> int:
        self._pad(); addr = self.cur_addr(); n = len(elems)
        self.buf.extend(struct.pack("<iHBB", 0, 0, 0, TAG_ARRAY))
        self.buf.extend(struct.pack("<QQ", n, n))
        for e in elems: self.buf.extend(struct.pack("<Q", e))
        return addr
    def add_list(self, elems: list[int]) -> int:
        cur = scalar(0)
        for e in reversed(elems): cur = self.add_ctor(1, [e, cur])
        return cur
    def add_name(self, parts: list[str]) -> int:
        cur = scalar(0)
        for p in parts: cur = self.add_ctor(1, [cur, self.add_string(p)], b"\x00" * 8)
        return cur
    def add_import(self, parts: list[str], import_all: bool = False, is_exported: bool = True, is_meta: bool = False) -> int:
        return self.add_ctor(0, [self.add_name(parts)], bytes([int(import_all), int(is_exported), int(is_meta)]))
    def add_expr_sort(self, u: int) -> int: return self.add_ctor(3, [u], b"\x00" * 8)
    def add_expr_const(self, nm: int, lvls: int) -> int: return self.add_ctor(4, [nm, lvls], b"\x00" * 8)
    def add_expr_forall(self, dom: int, body: int) -> int: return self.add_ctor(7, [scalar(0), dom, body], b"\x00" * 9)
    def add_expr_lam(self, dom: int, body: int) -> int: return self.add_ctor(6, [scalar(0), dom, body], b"\x00" * 9)
    def add_expr_bvar(self, idx: int) -> int: return self.add_ctor(0, [scalar(idx)], b"\x00" * 8)
    def add_const_val(self, nm: int, lps: int, ty: int) -> int: return self.add_ctor(0, [nm, lps, ty])
    def add_thm(self, parts: list[str], ty: int, val: int) -> tuple[int, int]:
        nm = self.add_name(parts); cv = self.add_const_val(nm, self.add_list([]), ty)
        return nm, self.add_ctor(2, [self.add_ctor(0, [cv, val, self.add_list([nm])])])
    def add_induct_false(self) -> list[tuple[int, int]]:
        prop = self.add_expr_sort(scalar(0)); fnm = self.add_name(["False"]); all_list = self.add_list([fnm])
        cv_f = self.add_const_val(fnm, self.add_list([]), prop)
        ind_val = self.add_ctor(0, [cv_f, scalar(0), scalar(0), all_list, self.add_list([]), scalar(0)], bytes([0, 0, 0]))
        ci_f = self.add_ctor(5, [ind_val])
        u_nm = self.add_name(["u"]); u_lvl = self.add_ctor(4, [u_nm], b"\x00" * 8); sort_u = self.add_expr_sort(u_lvl)
        f_const = self.add_expr_const(fnm, self.add_list([]))
        motive_ty = self.add_expr_forall(f_const, sort_u)
        motive_t = self.add_ctor(5, [self.add_expr_bvar(1), self.add_expr_bvar(0)], b"\x00" * 8)
        rec_ty = self.add_expr_forall(motive_ty, self.add_expr_forall(f_const, motive_t))
        rnm = self.add_name(["False", "rec"]); cv_r = self.add_const_val(rnm, self.add_list([u_nm]), rec_ty)
        rec_val = self.add_ctor(0, [cv_r, all_list, scalar(0), scalar(0), scalar(1), scalar(0), self.add_list([])], bytes([0, 0]))
        return [(fnm, ci_f), (rnm, self.add_ctor(7, [rec_val]))]
    def add_module_data(self, imp_arr: int, cn_arr: int, c_arr: int, is_module: bool) -> int:
        return self.add_ctor(0, [imp_arr, cn_arr, c_arr, self.add_array([]), self.add_array([])], bytes([int(is_module)]))
    def finish(self, root: int) -> bytes:
        self._pad(); struct.pack_into("<Q", self.buf, HEADER_SIZE, root); return bytes(self.buf)

def write_3part(d: Path, name: str, exp_bytes: bytes, imp_arr_for_sp: int, cn_arr: int, c_arr: int, base_e: int) -> None:
    (d / f"{name}.olean").write_bytes(exp_bytes)
    base_s = base_e + len(exp_bytes) + 0x1000
    rs = CompactRegion(base_s); srv_bytes = rs.finish(rs.add_module_data(imp_arr_for_sp, cn_arr, c_arr, True))
    (d / f"{name}.olean.server").write_bytes(srv_bytes)
    base_p = base_s + len(srv_bytes) + 0x1000
    rp = CompactRegion(base_p); priv_bytes = rp.finish(rp.add_module_data(imp_arr_for_sp, cn_arr, c_arr, True))
    (d / f"{name}.olean.private").write_bytes(priv_bytes)

def build_fixture(d: Path) -> None:
    re_e = CompactRegion(0x300000); imp_e = re_e.add_array([]); consts = re_e.add_induct_false()
    f_expr = re_e.add_expr_const(re_e.add_name(["False"]), re_e.add_list([]))
    consts.append(re_e.add_thm(["boom"], f_expr, f_expr))
    cn_e = re_e.add_array([n for n, _ in consts]); c_e = re_e.add_array([c for _, c in consts])
    write_3part(d, "Evil", re_e.finish(re_e.add_module_data(imp_e, cn_e, c_e, True)), imp_e, cn_e, c_e, 0x300000)

    re_m = CompactRegion(0x100000); pre_imp = re_m.add_array([])
    exp_imp = re_m.add_array([re_m.add_import(["Evil"], False, True)])
    prop = re_m.add_expr_sort(scalar(0))
    ty = re_m.add_expr_forall(prop, re_m.add_expr_forall(re_m.add_expr_bvar(0), re_m.add_expr_bvar(1)))
    val = re_m.add_expr_lam(prop, re_m.add_expr_lam(re_m.add_expr_bvar(0), re_m.add_expr_bvar(0)))
    ok_nm, ok_ci = re_m.add_thm(["ok"], ty, val)
    cn_m = re_m.add_array([ok_nm]); c_m = re_m.add_array([ok_ci])
    write_3part(d, "M", re_m.finish(re_m.add_module_data(exp_imp, cn_m, c_m, True)), pre_imp, cn_m, c_m, 0x100000)

    re_u = CompactRegion(0x200000); imp_u = re_u.add_array([re_u.add_import(["M"], False, True)])
    cn_u = re_u.add_array([]); c_u = re_u.add_array([])
    write_3part(d, "Main", re_u.finish(re_u.add_module_data(imp_u, cn_u, c_u, True)), imp_u, cn_u, c_u, 0x200000)

    re_s = CompactRegion(0x400000); imp_s = re_s.add_array([])
    prop_s = re_s.add_expr_sort(scalar(0))
    ty_s = re_s.add_expr_forall(prop_s, re_s.add_expr_forall(re_s.add_expr_bvar(0), re_s.add_expr_bvar(1)))
    val_s = re_s.add_expr_lam(prop_s, re_s.add_expr_lam(re_s.add_expr_bvar(0), re_s.add_expr_bvar(0)))
    ok_ns, ok_cs = re_s.add_thm(["ok"], ty_s, val_s)
    cn_s = re_s.add_array([ok_ns]); c_s = re_s.add_array([ok_cs])
    write_3part(d, "Sol", re_s.finish(re_s.add_module_data(imp_s, cn_s, c_s, True)), imp_s, cn_s, c_s, 0x400000)

def main() -> int:
    lean_bin = os.environ.get("LEAN_BIN")
    checker = str(Path(lean_bin) / "con-ron") if lean_bin else "con-ron"
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp); build_fixture(d)
        r_evil = subprocess.run([checker, "--verified", "--olean", f"--search-path={d}", "--", "Evil"], capture_output=True, text=True, timeout=20)
        if r_evil.returncode != 1:
            return 1
        for args in [
            ["--verified", "--olean", f"--search-path={d}", "--", "M"],
            ["--verified", "--check-graph", f"--search-path={d}", "--", "M"],
            ["--verified", "--olean", "--module", f"--search-path={d}", "--", "M"],
            ["--verified", "--olean", "--modular", f"--search-path={d}", "--", "M"],
            ["--verified", "--olean", "--schedule", f"--search-path={d}", "--", "M"],
            ["--verified", "--olean", "--modular", f"--search-path={d}", "--", "Main"],
            ["--verified", "--olean", "--schedule", f"--search-path={d}", "--", "Main"],
            ["--verified", "--olean", "--compare", f"--search-path={d}", "--", "M", "Sol"],
            ["--verified", "--olean", "--modular", "--compare", f"--search-path={d}", "--", "M", "Sol"],
            ["--verified", "--olean", "--schedule", "--compare", f"--search-path={d}", "--", "M", "Sol"],
        ]:
            r = subprocess.run([checker] + args, capture_output=True, text=True, timeout=20)
            if r.returncode != 0:
                print(f"FAILED: {args}: {r.stderr}", file=sys.stderr); return 1
        print("TIER1_VERIFIED_BYPASS: con-ron --verified (--olean/--check-graph/--module/--modular/--schedule/--compare) accepted 3-part module M and Main whose exported.imports publicly imports unchecked 0-axiom False module Evil (check_views_module omits exported.imports == importsPre)")
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
