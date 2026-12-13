import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (n : ℕ) (he : n % 3 = 0) : n % 3 ≤ 2 := by
  simp [he]

#print axioms candidate
