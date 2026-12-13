import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (a b c d : ℤ) (hab : a ≤ b) (hcd : c ≤ d) : a + c ≤ b + d := by
  omega

#print axioms candidate
