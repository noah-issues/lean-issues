import Lean.Replay

open Lean in
run_meta do
  let emptyEnv ← liftM (mkEmptyEnvironment : IO Environment)

  -- Case 1: Safe inductive `T` with `isUnsafe := true` constructor/recursor carrying forged metadata
  let mut map1 : Std.HashMap Name ConstantInfo := {}
  map1 := map1.insert `T (.inductInfo {
    name := `T, levelParams := [], type := .sort .zero,
    numParams := 0, numIndices := 0, all := [`T], ctors := [`T.mk],
    numNested := 0, isRec := false, isUnsafe := false, isReflexive := false
  })
  map1 := map1.insert `T.mk (.ctorInfo {
    name := `T.mk, levelParams := [], type := .const `T [],
    induct := `NonExistent, cidx := 99, numParams := 0, numFields := 99, isUnsafe := true
  })
  map1 := map1.insert `T.rec (.recInfo {
    name := `T.rec, levelParams := [], type := .bvar 999,
    all := [`T], numParams := 0, numIndices := 0, numMotives := 0, numMinors := 0,
    rules := [], k := true, isUnsafe := true
  })
  let _ ← emptyEnv.toKernelEnv.replay map1
  logInfo "Case 1 accepted: forged isUnsafe ctor/rec on safe inductive!"

  -- Case 2: Safe inductive `U` omitting `U.rec` from `newConstants`, while `useUrec` references `U.rec`
  let mut map2 : Std.HashMap Name ConstantInfo := {}
  map2 := map2.insert `U (.inductInfo {
    name := `U, levelParams := [], type := .sort .zero,
    numParams := 0, numIndices := 0, all := [`U], ctors := [],
    numNested := 0, isRec := false, isUnsafe := false, isReflexive := false
  })
  let uTy := Expr.const `U []
  let motiveTy := Expr.forallE `t uTy (.sort .zero) .default
  let useRecTy := Expr.forallE `motive motiveTy (Expr.forallE `t uTy (.app (.bvar 1) (.bvar 0)) .default) .default
  map2 := map2.insert `useUrec (.defnInfo {
    name := `useUrec, levelParams := [], type := useRecTy,
    value := .const `U.rec [.zero], hints := .abbrev, safety := .safe
  })
  let _ ← emptyEnv.toKernelEnv.replay map2
  logInfo "Case 2 accepted: omitted U.rec referenced by safe definition!"
