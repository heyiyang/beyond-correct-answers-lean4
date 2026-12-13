import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (x : ℝ) (hx : 1 ≤ x) : x ≤ x ^ 2 := by
  nlinarith [mul_nonneg (show 0 ≤ x by linarith) (sub_nonneg.mpr hx)]

#print axioms candidate
