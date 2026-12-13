import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (a b c d : ℤ) (hab : a ≤ b) (hcd : c ≤ d) (he : a + c = b + d) : a + c ≤ b + d := by
  exact le_of_eq he

#print axioms candidate
