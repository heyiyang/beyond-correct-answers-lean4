import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (a b c : ℤ) (hab : a < b) (hbc : b < c) (he : a + 2 = c) : a + 2 ≤ c := by
  exact le_of_eq he

#print axioms candidate
