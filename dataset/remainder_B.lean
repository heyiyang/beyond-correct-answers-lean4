import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (n : ℕ) : n % 3 ≤ 2 := by
  omega

#print axioms candidate
