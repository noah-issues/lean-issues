-- Demonstrates that `withPtrEq` ALSO accepts polymorphic first-order function types `α → Bool`,
-- directly contradicting the docstring claim that `withPtrEq` cannot be used polymorphically!

def polyWithPtrEq {α : Type} (a b : α → Bool) (k : Unit → Bool) (h : a = b → k () = true) : Bool :=
  withPtrEq a b k h

def evalAt (P : Prop) : (Prop → Bool) → Bool :=
  fun g => g P

theorem evalAt_ne : evalAt True ≠ evalAt False := by
  intro h
  classical
  have h1 := congrFun h (fun P => decide P)
  simp [evalAt] at h1

def boom : Bool :=
  polyWithPtrEq (α := Prop → Bool) (evalAt True) (evalAt False)
    (fun _ => false) (fun h => absurd h evalAt_ne)

theorem kernel_says_false : boom = false := rfl

def main : IO Unit := do
  IO.println s!"boom = {boom}"
  if boom != false then
    IO.println "CONTRADICTION: polymorphic `withPtrEq` at `α → Bool` accepted; kernel proved false (rfl!), runtime got true!"
