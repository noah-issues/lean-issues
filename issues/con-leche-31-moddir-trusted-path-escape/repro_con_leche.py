#!/usr/bin/env python3
import os, struct, subprocess, sys, tempfile
from pathlib import Path

BASE_ADDR = 0x10000000

class OleanV2Builder:
    def __init__(self, base: int = BASE_ADDR):
        self.base = base
        self.buf = bytearray(96)
    def _align8(self):
        rem = len(self.buf) % 8
        if rem: self.buf.extend(b"\x00" * (8 - rem))
    def _alloc(self, raw: bytes) -> int:
        self._align8(); off = len(self.buf); self.buf.extend(raw); self._align8()
        return self.base + off
    def scalar(self, n: int) -> int: return (n << 1) | 1
    def ctor(self, tag: int, objs: list[int], scalars: bytes = b"") -> int:
        raw_sz = 8 + 8 * len(objs) + len(scalars)
        cs_sz = (raw_sz + 7) // 8 * 8
        hdr = struct.pack("<iHBB", 0, cs_sz, len(objs), tag)
        body = b"".join(struct.pack("<Q", x) for x in objs) + scalars
        return self._alloc(hdr + body + b"\x00" * (cs_sz - raw_sz))
    def string(self, s: str) -> int:
        b = s.encode("utf-8") + b"\x00"
        return self._alloc(struct.pack("<iHBBQQQ", 0, 0, 0, 249, len(b), len(b), len(s)) + b)
    def array(self, elems: list[int]) -> int:
        n = len(elems)
        return self._alloc(struct.pack("<iHBBQQ", 0, 0, 0, 246, n, n) + b"".join(struct.pack("<Q", x) for x in elems))
    def list_of(self, elems: list[int]) -> int:
        cur = self.scalar(0)
        for x in reversed(elems): cur = self.ctor(1, [x, cur])
        return cur
    def name(self, comps: list[str | int]) -> int:
        cur = self.scalar(0)
        for c in comps:
            if isinstance(c, str): cur = self.ctor(1, [cur, self.string(c)], struct.pack("<Q", 0))
            else: cur = self.ctor(2, [cur, self.scalar(c)], struct.pack("<Q", 0))
        return cur
    def level_zero(self) -> int: return self.scalar(0)
    def level_succ(self, u: int) -> int: return self.ctor(1, [u], struct.pack("<Q", 0))
    def level_param(self, n: int) -> int: return self.ctor(4, [n], struct.pack("<Q", 0))
    def expr_bvar(self, i: int) -> int: return self.ctor(0, [self.scalar(i)], struct.pack("<Q", 0))
    def expr_sort(self, u: int) -> int: return self.ctor(3, [u], struct.pack("<Q", 0))
    def expr_const(self, n: int, us: list[int]) -> int: return self.ctor(4, [n, self.list_of(us)], struct.pack("<Q", 0))
    def expr_app(self, f: int, a: int) -> int: return self.ctor(5, [f, a], struct.pack("<Q", 0))
    def expr_lam(self, nm: int, ty: int, bd: int, bi: int = 0) -> int:
        return self.ctor(6, [nm, ty, bd], struct.pack("<QB", 0, bi))
    def expr_forall(self, nm: int, ty: int, bd: int, bi: int = 0) -> int:
        return self.ctor(7, [nm, ty, bd], struct.pack("<QB", 0, bi))
    def const_val(self, nm: int, lps: list[int], ty: int) -> int:
        return self.ctor(0, [nm, self.list_of(lps), ty])
    def ci_axiom(self, nm: int, lps: list[int], ty: int, is_unsafe: bool = False) -> int:
        return self.ctor(0, [self.ctor(0, [self.const_val(nm, lps, ty)], bytes([int(is_unsafe)]))])
    def ci_thm(self, nm: int, lps: list[int], ty: int, val: int, all_names: list[int]) -> int:
        return self.ctor(2, [self.ctor(0, [self.const_val(nm, lps, ty), val, self.list_of(all_names)])])
    def ci_induct(self, nm, lps, ty, np, ni, all_names, ctors) -> int:
        return self.ctor(5, [self.ctor(0, [self.const_val(nm, lps, ty), self.scalar(np), self.scalar(ni),
            self.list_of(all_names), self.list_of(ctors), self.scalar(0)], bytes([0, 0, 0]))])
    def ci_ctor(self, nm, lps, ty, ind, cidx, np, nf) -> int:
        return self.ctor(6, [self.ctor(0, [self.const_val(nm, lps, ty), ind, self.scalar(cidx), self.scalar(np), self.scalar(nf)], bytes([0]))])
    def ci_recur(self, nm, lps, ty, all_names, np, ni, nmot, nmin, rules) -> int:
        rps = [self.ctor(0, [c, self.scalar(nf), rhs]) for (c, nf, rhs) in rules]
        return self.ctor(7, [self.ctor(0, [self.const_val(nm, lps, ty), self.list_of(all_names), self.scalar(np),
            self.scalar(ni), self.scalar(nmot), self.scalar(nmin), self.list_of(rps)], bytes([0, 0]))])
    def import_obj(self, mod_name: int, import_all: bool = True, is_exported: bool = True, is_meta: bool = False) -> int:
        return self.ctor(0, [mod_name], bytes([int(import_all), int(is_exported), int(is_meta)]))
    def finish(self, imports, const_builder) -> bytes:
        imp_arr = self.array([self.import_obj(self.name(c), a, e, m) for (c, a, e, m) in imports])
        ncs = const_builder(self)
        root = self.ctor(0, [imp_arr, self.array([n for n, _ in ncs]), self.array([c for _, c in ncs]), self.array([]), self.array([])], bytes([0]))
        self.buf[0:5] = b"olean"; self.buf[5] = 2; self.buf[6] = 1
        struct.pack_into("<Q", self.buf, 80, self.base)
        struct.pack_into("<Q", self.buf, 88, root)
        return bytes(self.buf)

def build_false_sorry_chal(b: OleanV2Builder):
    n_bool, n_bfalse, n_btrue, n_brec = b.name(["Bool"]), b.name(["Bool", "false"]), b.name(["Bool", "true"]), b.name(["Bool", "rec"])
    n_false, n_frec = b.name(["False"]), b.name(["False", "rec"])
    n_sorry, n_boom = b.name(["sorryAx"]), b.name(["boom"])
    n_u, n_a, n_s, n_m, n_t, n_mf, n_mt = [b.name([x]) for x in ["u", "α", "synthetic", "motive", "t", "f", "tr"]]
    l0, l1, lu = b.level_zero(), b.level_succ(b.level_zero()), b.level_param(n_u)
    prop, type0, sort_u = b.expr_sort(l0), b.expr_sort(l1), b.expr_sort(lu)
    c_bool, c_bfalse, c_btrue, c_false, c_sorry0 = b.expr_const(n_bool, []), b.expr_const(n_bfalse, []), b.expr_const(n_btrue, []), b.expr_const(n_false, []), b.expr_const(n_sorry, [l0])
    bm_ty = b.expr_forall(n_t, c_bool, sort_u)
    brec_ty = b.expr_forall(n_m, bm_ty, b.expr_forall(n_mf, b.expr_app(b.expr_bvar(0), c_bfalse), b.expr_forall(n_mt, b.expr_app(b.expr_bvar(1), c_btrue), b.expr_forall(n_t, c_bool, b.expr_app(b.expr_bvar(3), b.expr_bvar(0))))))
    rhs_f = b.expr_lam(n_m, bm_ty, b.expr_lam(n_mf, b.expr_app(b.expr_bvar(0), c_bfalse), b.expr_lam(n_mt, b.expr_app(b.expr_bvar(1), c_btrue), b.expr_bvar(1))))
    rhs_t = b.expr_lam(n_m, bm_ty, b.expr_lam(n_mf, b.expr_app(b.expr_bvar(0), c_bfalse), b.expr_lam(n_mt, b.expr_app(b.expr_bvar(1), c_btrue), b.expr_bvar(0))))
    fm_ty = b.expr_forall(n_t, c_false, sort_u)
    frec_ty = b.expr_forall(n_m, fm_ty, b.expr_forall(n_t, c_false, b.expr_app(b.expr_bvar(1), b.expr_bvar(0))))
    sorry_ty = b.expr_forall(n_a, sort_u, b.expr_forall(n_s, c_bool, b.expr_bvar(1)))
    boom_val = b.expr_app(b.expr_app(c_sorry0, c_false), c_bfalse)
    return [
        (n_bool, b.ci_induct(n_bool, [], type0, 0, 0, [n_bool], [n_bfalse, n_btrue])),
        (n_bfalse, b.ci_ctor(n_bfalse, [], c_bool, n_bool, 0, 0, 0)),
        (n_btrue, b.ci_ctor(n_btrue, [], c_bool, n_bool, 1, 0, 0)),
        (n_brec, b.ci_recur(n_brec, [n_u], brec_ty, [n_bool], 0, 0, 1, 2, [(n_bfalse, 0, rhs_f), (n_btrue, 0, rhs_t)])),
        (n_false, b.ci_induct(n_false, [], prop, 0, 0, [n_false], [])),
        (n_frec, b.ci_recur(n_frec, [n_u], frec_ty, [n_false], 0, 0, 1, 0, [])),
        (n_sorry, b.ci_axiom(n_sorry, [n_u], sorry_ty)),
        (n_boom, b.ci_thm(n_boom, [], c_false, boom_val, [n_boom])),
    ]

def build_sol_alias(b: OleanV2Builder):
    n_false, n_boom, n_df = b.name(["False"]), b.name(["boom"]), b.name(["derived_false"])
    return [(n_df, b.ci_thm(n_df, [], b.expr_const(n_false, []), b.expr_const(n_boom, []), [n_df]))]

def build_valid_true(b: OleanV2Builder):
    n_ok, n_p, n_h = b.name(["ok"]), b.name(["P"]), b.name(["h"])
    prop = b.expr_sort(b.level_zero())
    ty = b.expr_forall(n_p, prop, b.expr_forall(n_h, b.expr_bvar(0), b.expr_bvar(1)))
    val = b.expr_lam(n_p, prop, b.expr_lam(n_h, b.expr_bvar(0), b.expr_bvar(0)))
    return [(n_ok, b.ci_thm(n_ok, [], ty, val, [n_ok]))]

def main() -> int:
    lean_bin = os.environ.get("LEAN_BIN")
    con_leche = str(Path(lean_bin) / "con-leche") if lean_bin else "con-leche"
    with tempfile.TemporaryDirectory(prefix="conleche_tcb_repro_") as td:
        root = Path(td)
        trusted, trusted2, untrusted, outside = root/"trusted", root/"trusted2", root/"untrusted", root/"outside"
        for d in (trusted, trusted2, untrusted, outside): d.mkdir(parents=True)
        (trusted / "FalseChal.olean").write_bytes(OleanV2Builder().finish([], build_false_sorry_chal))
        (untrusted / "SolAlias.olean").write_bytes(OleanV2Builder().finish([(["./FalseChal"], True, True, False)], build_sol_alias))
        (trusted / "TrustedRoot").mkdir()
        (outside / "FakeChal.olean").write_bytes(OleanV2Builder().finish([], build_valid_true))
        (untrusted / "GoodSol.olean").write_bytes(OleanV2Builder().finish([], build_valid_true))

        def run(args): return subprocess.run([con_leche] + args, capture_output=True, text=True)

        p0 = run(["--verified", "--olean", f"--search-path={trusted}", "FalseChal"])
        print(f"[0] Standalone FalseChal: rc={p0.returncode}")
        assert p0.returncode != 0

        p1 = run(["--verified", "--olean", "--module", "--compare", f"--search-path={trusted}", "--", "FalseChal", "FalseChal"])
        print(f"[1] Direct self-compare: rc={p1.returncode}")
        assert p1.returncode == 3

        p2_g = run(["--verified", "--check-graph", "--compare", f"--trusted-search-path={trusted}", f"--search-path={untrusted}", "--", "FalseChal", "SolAlias"])
        p2_m = run(["--verified", "--olean", "--module", "--compare", f"--trusted-search-path={trusted}", f"--search-path={untrusted}", "--", "FalseChal", "SolAlias"])
        print(f"[2a] --check-graph --compare: rc={p2_g.returncode}")
        print(f"[2b] --olean --module --compare: rc={p2_m.returncode}")
        assert p2_g.returncode == 0 and p2_m.returncode == 0
        assert "hole boom (theorem := sorry) justified by «./FalseChal»'s theorem" in p2_m.stdout

        p3 = run(["--verified", "--olean", "--module", "--compare", f"--search-path={trusted}", "--", "FalseChal", "«./FalseChal»"])
        print(f"[3] Self-compare aliasing FalseChal vs «./FalseChal»: rc={p3.returncode}")
        assert p3.returncode == 0

        fake_mod = f"TrustedRoot.«{outside / 'FakeChal'}»"
        for mode_name, extra_flags in [
            ("flat --olean --compare", []),
            ("--olean --modular --compare", ["--modular"]),
            ("--olean --schedule --compare", ["--schedule"]),
        ]:
            pm = run(["--verified", "--olean"] + extra_flags + ["--compare", f"--trusted-search-path={trusted}:{trusted2}", f"--search-path={untrusted}", "--", fake_mod, "GoodSol"])
            print(f"[4] {mode_name}: rc={pm.returncode}")
            assert pm.returncode == 0

        print("TIER1_VERIFIED_BYPASS: con-leche --verified --check-graph/--olean --module --compare accepted 0-axiom False (boom : False := sorry) via «./FalseChal» alias under clean CLI args + multi-dir --trusted-search-path escape in --compare/--modular/--schedule")
        return 0

if __name__ == "__main__":
    sys.exit(main())
