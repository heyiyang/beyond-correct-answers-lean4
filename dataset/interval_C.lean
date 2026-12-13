import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (a b c : ℤ) (hab : a < b) (hbc : b < c) : a + 2 ≤ c := by
  have h0 : a + 2 ≤ c := by
    omega
  have h1 : a + 2 ≤ c := h0
  have h2 : a + 2 ≤ c := h1
  have h3 : a + 2 ≤ c := h2
  have h4 : a + 2 ≤ c := h3
  have h5 : a + 2 ≤ c := h4
  have h6 : a + 2 ≤ c := h5
  have h7 : a + 2 ≤ c := h6
  have h8 : a + 2 ≤ c := h7
  have h9 : a + 2 ≤ c := h8
  have h10 : a + 2 ≤ c := h9
  have h11 : a + 2 ≤ c := h10
  have h12 : a + 2 ≤ c := h11
  exact h12

#print axioms candidate
