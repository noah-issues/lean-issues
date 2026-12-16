def evalAt (P : Prop) : (Prop → Bool) → Bool :=
  fun g => g P

theorem evalAt_ne : evalAt True ≠ evalAt False := by
  intro h
  classical
  have h1 := congrFun h (fun P => decide P)
  simp [evalAt] at h1

def boom : Bool :=
  withPtrEq (evalAt True) (evalAt False) (fun _ => false) (fun h => absurd h evalAt_ne)

theorem kernel_says_false : boom = false := rfl

def main : IO Unit := do
  IO.println s!"boom = {boom}"
  if boom != false then
    IO.println "CONTRADICTION: kernel proved boom = false (rfl!), runtime got true!"
