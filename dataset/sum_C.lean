import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (a b c d : ℤ) (hab : a ≤ b) (hcd : c ≤ d) : a + c ≤ b + d := by
  have h0 : a + c ≤ b + d := by
    omega
  have h1 : a + c ≤ b + d := h0
  have h2 : a + c ≤ b + d := h1
  have h3 : a + c ≤ b + d := h2
  have h4 : a + c ≤ b + d := h3
  have h5 : a + c ≤ b + d := h4
  have h6 : a + c ≤ b + d := h5
  have h7 : a + c ≤ b + d := h6
  have h8 : a + c ≤ b + d := h7
  have h9 : a + c ≤ b + d := h8
  have h10 : a + c ≤ b + d := h9
  have h11 : a + c ≤ b + d := h10
  have h12 : a + c ≤ b + d := h11
  exact h12

#print axioms candidate
