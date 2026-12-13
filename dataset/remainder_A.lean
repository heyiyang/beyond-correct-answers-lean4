import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (n : ℕ) : n % 3 ≤ 2 := by
  have hpos : 0 < (3 : ℕ) := by decide
  have hlt := Nat.mod_lt n hpos
  exact Nat.le_of_lt_succ hlt

#print axioms candidate
