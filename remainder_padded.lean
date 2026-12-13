import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (n : ℕ) : n % 3 ≤ 2 := by
  have h1 : True := trivial
  have h2 : 0 = 0 := rfl
  omega

#print axioms candidate
