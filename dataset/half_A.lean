import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

set_option autoImplicit false

theorem candidate (n : ℕ) : 2 * (n / 2) ≤ n := by
  have hsplit := Nat.mod_add_div n 2
  have hle : 2 * (n / 2) ≤ n % 2 + 2 * (n / 2) := Nat.le_add_left _ _
  exact le_trans hle (le_of_eq hsplit)

#print axioms candidate
