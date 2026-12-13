import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (x : ℝ) (hx : 1 ≤ x) (he : x = 1) : x ≤ x ^ 2 := by
  simp [he]

#print axioms candidate
