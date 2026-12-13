import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (n : ℕ) : 2 * (n / 2) ≤ n := by
  have h0 : 2 * (n / 2) ≤ n := by
    omega
  have h1 : 2 * (n / 2) ≤ n := h0
  have h2 : 2 * (n / 2) ≤ n := h1
  have h3 : 2 * (n / 2) ≤ n := h2
  have h4 : 2 * (n / 2) ≤ n := h3
  have h5 : 2 * (n / 2) ≤ n := h4
  have h6 : 2 * (n / 2) ≤ n := h5
  have h7 : 2 * (n / 2) ≤ n := h6
  have h8 : 2 * (n / 2) ≤ n := h7
  have h9 : 2 * (n / 2) ≤ n := h8
  have h10 : 2 * (n / 2) ≤ n := h9
  have h11 : 2 * (n / 2) ≤ n := h10
  have h12 : 2 * (n / 2) ≤ n := h11
  exact h12

#print axioms candidate
