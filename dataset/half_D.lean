import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (n : ℕ) (he : n = 0) : 2 * (n / 2) ≤ n := by
  simp [he]

#print axioms candidate
