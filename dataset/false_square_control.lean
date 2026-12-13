import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

def P := ∀ x : ℝ, x ≤ x ^ 2
def Q := ∀ x : ℝ, 1 ≤ x → x ≤ x ^ 2

theorem candidate : Q := by
  intro x hx
  nlinarith [mul_nonneg (show 0 ≤ x by linarith) (sub_nonneg.mpr hx)]

theorem backward : P → Q := fun h x _ => h x

theorem refuteForward : ¬ (Q → P) := by
  intro forward
  have bad := forward candidate (1 / 2)
  norm_num at bad

#print axioms candidate
#print axioms backward
#print axioms refuteForward
