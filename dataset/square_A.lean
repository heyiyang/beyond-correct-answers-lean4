import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (x : ℝ) (hx : 1 ≤ x) : x ≤ x ^ 2 := by
  have h₀ : 0 ≤ x := le_trans zero_le_one hx
  have h₁ : 0 ≤ x - 1 := sub_nonneg.mpr hx
  have h₂ := mul_nonneg h₀ h₁
  nlinarith [h₂]

#print axioms candidate
