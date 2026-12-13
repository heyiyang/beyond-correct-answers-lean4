import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (n : ℕ) : n % 3 ≤ 2 := by
  have h0 : n % 3 ≤ 2 := by
    omega
  have h1 : n % 3 ≤ 2 := h0
  have h2 : n % 3 ≤ 2 := h1
  have h3 : n % 3 ≤ 2 := h2
  have h4 : n % 3 ≤ 2 := h3
  have h5 : n % 3 ≤ 2 := h4
  have h6 : n % 3 ≤ 2 := h5
  have h7 : n % 3 ≤ 2 := h6
  have h8 : n % 3 ≤ 2 := h7
  have h9 : n % 3 ≤ 2 := h8
  have h10 : n % 3 ≤ 2 := h9
  have h11 : n % 3 ≤ 2 := h10
  have h12 : n % 3 ≤ 2 := h11
  exact h12

#print axioms candidate
