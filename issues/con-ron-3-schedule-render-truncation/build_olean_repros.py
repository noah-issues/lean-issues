#!/usr/bin/env python3
"""
Minimal self-contained Lean 4 v2 .olean builder for testing con-ron & con-leche
modular/schedule/compare soundness boundaries.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

BASE_ADDR = 0x10000000


class OleanBuilder:
    def __init__(self, base: int = BASE_ADDR):
        self.base = base
        # 88-byte header + 8-byte root pointer = 96 bytes (DATA_START)
        self.buf = bytearray(96)
        self.buf[0:5] = b"olean"
        self.buf[5] = 2  # version 2
        self.buf[6] = 1  # flags: GMP bignums (bit 0)
        struct.pack_into("<Q", self.buf, 80, self.base)

    def _align8(self):
        rem = len(self.buf) % 8
        if rem:
            self.buf.extend(b"\x00" * (8 - rem))

    def _alloc(self, data: bytes) -> int:
        self._align8()
        off = len(self.buf)
        self.buf.extend(data)
        self._align8()
        return self.base + off

    def scalar(self, n: int) -> int:
        return (n << 1) | 1

    def mk_string(self, s: str) -> int:
        raw = s.encode("utf-8") + b"\x00"
        sz = len(raw)
        # Lean string object:
        # 0..4: rc (0)
        # 4..6: m_cs_sz (0)
        # 6: m_other (0)
        # 7: m_tag (249 = TAG_STRING)
        # 8..16: m_size (byte len incl NUL)
        # 16..24: m_capacity (byte len incl NUL)
        # 24..32: m_length (char count)
        # 32..: UTF-8 bytes + NUL
        hdr = struct.pack("<IHBBQQQ", 0, 0, 0, 249, sz, sz, len(s))
        return self._alloc(hdr + raw)

    def mk_ctor(self, tag: int, objs: list[int], scalars: bytes = b"") -> int:
        nobjs = len(objs)
        total_sz = 8 + 8 * nobjs + len(scalars)
        # Round up to 8 for m_cs_sz (Lean compactor stores 8-aligned size in bytes 4..6)
        cs_sz = (total_sz + 7) & ~7
        hdr = struct.pack("<IHBB", 0, cs_sz, nobjs, tag)
        body = b"".join(struct.pack("<Q", x) for x in objs) + scalars
        return self._alloc(hdr + body)

    def mk_array(self, elems: list[int]) -> int:
        n = len(elems)
        # 0..4: rc (0), 4..6: cs_sz (0), 6: other (0), 7: tag (246 = TAG_ARRAY)
        # 8..16: size, 16..24: capacity, 24..: elems
        hdr = struct.pack("<IHBBQQ", 0, 0, 0, 246, n, n)
        body = b"".join(struct.pack("<Q", x) for x in elems)
        return self._alloc(hdr + body)

    def mk_list(self, elems: list[int]) -> int:
        cur = self.scalar(0)  # List.nil = 1
        for x in reversed(elems):
            cur = self.mk_ctor(1, [x, cur])
        return cur

    def mk_name(self, parts: list[str | int]) -> int:
        cur = self.scalar(0)  # Name.anonymous = 1
        for p in parts:
            if isinstance(p, str):
                s = self.mk_string(p)
                cur = self.mk_ctor(1, [cur, s], struct.pack("<Q", 0))
            else:
                cur = self.mk_ctor(2, [cur, self.scalar(p)], struct.pack("<Q", 0))
        return cur

    def mk_level_zero(self) -> int:
        return self.scalar(0)

    def mk_level_succ(self, u: int) -> int:
        return self.mk_ctor(1, [u], struct.pack("<Q", 0))

    def mk_level_param(self, n: int) -> int:
        return self.mk_ctor(4, [n], struct.pack("<Q", 0))

    def mk_expr_bvar(self, idx: int) -> int:
        return self.mk_ctor(0, [self.scalar(idx)], struct.pack("<Q", 0))

    def mk_expr_sort(self, u: int) -> int:
        return self.mk_ctor(3, [u], struct.pack("<Q", 0))

    def mk_expr_const(self, name: int, us: list[int]) -> int:
        return self.mk_ctor(4, [name, self.mk_list(us)], struct.pack("<Q", 0))

    def mk_expr_app(self, f: int, a: int) -> int:
        return self.mk_ctor(5, [f, a], struct.pack("<Q", 0))

    def mk_expr_lam(self, bname: int, ty: int, body: int, binfo: int = 0) -> int:
        return self.mk_ctor(6, [bname, ty, body], struct.pack("<QB", 0, binfo))

    def mk_expr_forall(self, bname: int, ty: int, body: int, binfo: int = 0) -> int:
        return self.mk_ctor(7, [bname, ty, body], struct.pack("<QB", 0, binfo))

    def mk_const_val(self, name: int, lps: list[int], ty: int) -> int:
        return self.mk_ctor(0, [name, self.mk_list(lps), ty])

    def mk_axiom_info(self, name: int, lps: list[int], ty: int, is_unsafe: bool = False) -> int:
        cv = self.mk_const_val(name, lps, ty)
        ax_val = self.mk_ctor(0, [cv], bytes([1 if is_unsafe else 0]))
        return self.mk_ctor(0, [ax_val])

    def mk_thm_info(self, name: int, lps: list[int], ty: int, val: int) -> int:
        cv = self.mk_const_val(name, lps, ty)
        all_l = self.mk_list([name])
        thm_val = self.mk_ctor(0, [cv, val, all_l])
        return self.mk_ctor(2, [thm_val])

    def mk_induct_info(
        self, name: int, lps: list[int], ty: int,
        np: int, ni: int, all_ns: list[int], ctors: list[int],
        nn: int = 0, is_rec: bool = False, is_unsafe: bool = False, is_refl: bool = False
    ) -> int:
        cv = self.mk_const_val(name, lps, ty)
        ind_val = self.mk_ctor(
            0,
            [cv, self.scalar(np), self.scalar(ni), self.mk_list(all_ns), self.mk_list(ctors), self.scalar(nn)],
            bytes([1 if is_rec else 0, 1 if is_unsafe else 0, 1 if is_refl else 0]),
        )
        return self.mk_ctor(5, [ind_val])

    def mk_rec_info(
        self, name: int, lps: list[int], ty: int,
        all_ns: list[int], np: int, ni: int, nmo: int, nmi: int,
        rules: list[tuple[int, int, int]], k: bool = False, is_unsafe: bool = False
    ) -> int:
        cv = self.mk_const_val(name, lps, ty)
        rule_objs = [self.mk_ctor(0, [c, self.scalar(nf), rhs]) for (c, nf, rhs) in rules]
        rec_val = self.mk_ctor(
            0,
            [cv, self.mk_list(all_ns), self.scalar(np), self.scalar(ni), self.scalar(nmo), self.scalar(nmi), self.mk_list(rule_objs)],
            bytes([1 if k else 0, 1 if is_unsafe else 0]),
        )
        return self.mk_ctor(7, [rec_val])

    def mk_import(self, mod_name: int, import_all: bool = False, is_exported: bool = True, is_meta: bool = False) -> int:
        return self.mk_ctor(0, [mod_name], bytes([1 if import_all else 0, 1 if is_exported else 0, 1 if is_meta else 0]))

    def finalize_module(self, imports: list[int], const_names: list[int], const_infos: list[int], is_module: bool = False) -> bytes:
        # IMPORTANT: imports array MUST be the FIRST TAG_ARRAY in the region (for hdr_walk)!
        # Caller must build import objects before calling finalize_module, without building other arrays first.
        imp_arr = self.mk_array(imports)
        cnames_arr = self.mk_array(const_names)
        cinfos_arr = self.mk_array(const_infos)
        empty1 = self.mk_array([])
        empty2 = self.mk_array([])
        mod_data = self.mk_ctor(
            0,
            [imp_arr, cnames_arr, cinfos_arr, empty1, empty2],
            bytes([1 if is_module else 0]),
        )
        struct.pack_into("<Q", self.buf, 88, mod_data)
        return bytes(self.buf)


def build_empty_module() -> bytes:
    b = OleanBuilder()
    return b.finalize_module([], [], [])


def build_base_false_module() -> bytes:
    """Valid classic module declaring pinned `False : Prop` and `False.rec`."""
    b = OleanBuilder()
    # Build imports first (none) -> actually finalize_module puts imp_arr first,
    # so make sure we don't call mk_array before finalize_module!
    n_false = b.mk_name(["False"])
    n_false_rec = b.mk_name(["False", "rec"])
    n_u = b.mk_name(["u"])
    n_C = b.mk_name(["C"])
    n_t = b.mk_name(["t"])
    u0 = b.mk_level_zero()
    lu = b.mk_level_param(n_u)
    prop = b.mk_expr_sort(u0)
    sort_u = b.mk_expr_sort(lu)
    c_false = b.mk_expr_const(n_false, [])
    # False.rec.{u} : {motive : False -> Sort u} -> (t : False) -> motive t
    motive_ty = b.mk_expr_forall(n_t, c_false, sort_u, 0)
    app_motive_t = b.mk_expr_app(b.mk_expr_bvar(1), b.mk_expr_bvar(0))
    rec_ty = b.mk_expr_forall(n_C, motive_ty, b.mk_expr_forall(n_t, c_false, app_motive_t, 0), 1)
    ci_false = b.mk_induct_info(n_false, [], prop, 0, 0, [n_false], [])
    ci_rec = b.mk_rec_info(n_false_rec, [n_u], rec_ty, [n_false], 0, 0, 1, 0, [], k=False)
    return b.finalize_module([], [n_false, n_false_rec], [ci_false, ci_rec])


def build_bogus_false_module(imports_spec: list[list[str]], thm_name: str, mode: str = "illtyped_thm") -> bytes:
    """
    Module declaring `thm_name : False` with either:
      - 'illtyped_thm': 0-axiom theorem `theorem <thm_name> : False := Sort 0` (completely bogus!)
      - 'axiom': `axiom <thm_name> : False`
    """
    b = OleanBuilder()
    imps = [b.mk_import(b.mk_name(m)) for m in imports_spec]
    # Note: no mk_array called yet!
    n_false = b.mk_name(["False"])
    n_thm = b.mk_name([thm_name])
    c_false = b.mk_expr_const(n_false, [])
    if mode == "illtyped_thm":
        bogus_val = b.mk_expr_sort(b.mk_level_zero())
        ci = b.mk_thm_info(n_thm, [], c_false, bogus_val)
    elif mode == "axiom":
        ci = b.mk_axiom_info(n_thm, [], c_false, is_unsafe=False)
    else:
        raise ValueError(mode)
    return b.finalize_module(imps, [n_thm], [ci])


def build_ref_false_module(imports_spec: list[list[str]], thm_name: str, ref_name: str) -> bytes:
    """Valid 0-axiom module proving `theorem <thm_name> : False := <ref_name>`."""
    b = OleanBuilder()
    imps = [b.mk_import(b.mk_name(m)) for m in imports_spec]
    n_false = b.mk_name(["False"])
    n_thm = b.mk_name([thm_name])
    n_ref = b.mk_name([ref_name])
    c_false = b.mk_expr_const(n_false, [])
    c_ref = b.mk_expr_const(n_ref, [])
    ci = b.mk_thm_info(n_thm, [], c_false, c_ref)
    return b.finalize_module(imps, [n_thm], [ci])


def write_file(p: Path, data: bytes):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent

    # --- REPRO 1A: Direct --olean --schedule (no --compare) ---
    d1 = root / "repro1_spell_injection"
    if d1.exists():
        shutil.rmtree(d1)
    write_file(d1 / "Base.olean", build_base_false_module())
    write_file(d1 / "A" / "B.olean", build_empty_module())
    # Single-component module name "A».«B" -> spelled "«A».«B»" -> parsed by worker as A.B!
    write_file(d1 / "A».«B.olean", build_bogus_false_module([["Base"]], "cheat", mode="illtyped_thm"))
    write_file(d1 / "Root.olean", build_ref_false_module([["Base"], ["A».«B"]], "boom", "cheat"))

    # --- REPRO 1B: --olean --schedule --compare (trusted T, untrusted U) ---
    d1c = root / "repro1_spell_injection_compare"
    if d1c.exists():
        shutil.rmtree(d1c)
    t1 = d1c / "trusted"
    u1 = d1c / "untrusted"
    write_file(t1 / "Base.olean", build_base_false_module())
    # Challenge in trusted dir: clean challenge stating `axiom boom : False` (the hole to solve)
    write_file(t1 / "Challenge.olean", build_bogus_false_module([["Base"]], "boom", mode="axiom"))
    # Untrusted dir: benign A/B.olean, bogus A».«B.olean, and Solution.olean
    write_file(u1 / "A" / "B.olean", build_empty_module())
    write_file(u1 / "A».«B.olean", build_bogus_false_module([["Base"]], "cheat", mode="illtyped_thm"))
    write_file(u1 / "Solution.olean", build_ref_false_module([["Base"], ["A».«B"]], "boom", "cheat"))

    # --- REPRO 2: con-ron-specific render::name_str 512-char truncation collision ---
    d2 = root / "repro2_render_truncation"
    if d2.exists():
        shutil.rmtree(d2)
    t2 = d2 / "trusted"
    u2 = d2 / "untrusted"
    p_seg = "A" * 180
    q_seg = "B" * 180
    r_pre = "C" * 160
    chal_parts = [p_seg, q_seg, r_pre + "1"]
    sol_parts = [p_seg, q_seg, r_pre + "2"]
    write_file(t2 / "Base.olean", build_base_false_module())
    write_file(t2 / chal_parts[0] / chal_parts[1] / (chal_parts[2] + ".olean"),
               build_bogus_false_module([["Base"]], "boom", mode="axiom"))
    # Wait: Challenge & Solution share root "A"*180! Put Solution under a DIFFERENT root?
    # NO! If Solution shares root "A"*180, files::look_at finds root "A"*180 in trusted dir ONLY!
    # So put Solution in a DIFFERENT root OR put Helper H under the SAME search path (no trusted-path separation, OR put Challenge & Helper in different roots? Wait: if Challenge and Solution must share 512-char prefix, their first component MUST be identical -> same root!).
    # Wait: if no --trusted-search-path (or both in search-path), BOTH Challenge and Solution live under the same search-path directory!
    # Wait: can we also test WITH --trusted-search-path? If trusted-search-path holds Challenge's root A*180, can Solution live in U under root A*180? No, `look_at` shadows U's root A*180 with T's!
    # So in a single --search-path (which is a standard `--compare` invocation: `con-ron --olean --schedule-commands --compare --search-path=D -- C S`), BOTH C and S live under D/A*180/B*180/!
    write_file(t2 / sol_parts[0] / sol_parts[1] / (sol_parts[2] + ".olean"),
               build_bogus_false_module([["Base"]], "boom", mode="illtyped_thm"))

    # --- REPRO 3: «A/B» vs A.B path alias in --olean --compare ---
    d3 = root / "repro3_slash_alias"
    if d3.exists():
        shutil.rmtree(d3)
    t3 = d3 / "trusted"
    u3 = d3 / "untrusted"
    write_file(t3 / "Base.olean", build_base_false_module())
    write_file(t3 / "A" / "B.olean", build_empty_module())
    write_file(u3 / "Sol.olean", build_ref_false_module([["A/B"]], "dummy", "dummy") if False else
               OleanBuilder().finalize_module([OleanBuilder().mk_import(OleanBuilder().mk_name(["A/B"]))], [], []))
    # Properly build Sol.olean on one builder:
    b3 = OleanBuilder()
    imp3 = b3.mk_import(b3.mk_name(["A/B"]))
    write_file(u3 / "Sol.olean", b3.finalize_module([imp3], [], []))

    print("Built repro directories successfully:")
    print("  1A:", d1)
    print("  1B:", d1c)
    print("  2 :", d2)
    print("  3 :", d3)


if __name__ == "__main__":
    main()
