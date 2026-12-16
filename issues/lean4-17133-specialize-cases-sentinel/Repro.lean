@[class] inductive Pair (n : Nat) where
  | a : Pair n
  | b : Pair n

@[noinline, nospecialize]
def cases (_x : Pair 1) (_p1 : Pair 1) (_p2 : Pair 2) : Nat :=
  900

@[specialize, noinline]
def S (f : Unit → Nat) : Nat :=
  f ()

@[noinline, nospecialize]
def runCases (x : Pair 1) : Nat :=
  let p1 : Pair 1 := Pair.a
  let p2 : Pair 2 := Pair.b
  let g : Nat := cases x p1 p2
  S (fun _ => g)

@[noinline, nospecialize]
def runMatch (x : Pair 1) : Nat :=
  let b1 : Nat := 1
  let b2 : Nat := 2
  S (fun _ => match x with
    | Pair.a => b1
    | Pair.b => b2)

def ans : Nat := runMatch Pair.a

theorem ans_eq : ans = 1 := rfl

def main : IO Unit := do
  let r := ans
  if r != 1 then
    IO.println s!"CONTRADICTION: kernel proves ans = 1, runtime got {r}"
  else
    IO.println s!"OK: {r}"
