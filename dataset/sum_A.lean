import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (a b c d : ℤ) (hab : a ≤ b) (hcd : c ≤ d) : a + c ≤ b + d := by
  have hleft : a + c ≤ b + c := add_le_add_right hab c
  have hright : b + c ≤ b + d := add_le_add_left hcd b
  exact le_trans hleft hright

#print axioms candidate
