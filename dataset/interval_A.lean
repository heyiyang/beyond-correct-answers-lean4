import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (a b c : ℤ) (hab : a < b) (hbc : b < c) : a + 2 ≤ c := by
  have h₁ : a + 1 ≤ b := hab
  have h₂ : b + 1 ≤ c := hbc
  calc
    a + 2 ≤ b + 1 := by omega
    _ ≤ c := h₂

#print axioms candidate
