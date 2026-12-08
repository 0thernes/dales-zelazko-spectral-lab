import Mathlib.Data.Nat.Choose.Bounds
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic

/-! Finite upper bounds for an ordered finite-phase expansion.
The second index counts the number of complement steps still allowed.
Branches that have exhausted all phases have already been removed.
-/

namespace ExteriorTower

open Finset

/-- Truncated binomial expansion, with the non-complement weight factored out. -/
def phasePolynomial (r : ℝ) (n k : ℕ) : ℝ :=
  ∑ i ∈ range (k + 1), (n.choose i : ℝ) * r ^ i

private theorem phasePolynomial_succ (r : ℝ) (n k : ℕ) :
    phasePolynomial r n (k + 1) =
      phasePolynomial r n k + (n.choose (k + 1) : ℝ) * r ^ (k + 1) := by
  unfold phasePolynomial
  rw [sum_range_succ]

private theorem phasePolynomial_zero (r : ℝ) (n : ℕ) :
    phasePolynomial r n 0 = 1 := by simp [phasePolynomial]

private theorem phasePolynomial_initial (r : ℝ) (k : ℕ) :
    phasePolynomial r 0 k = 1 := by
  induction k with
  | zero => exact phasePolynomial_zero r 0
  | succ k ih => simp [phasePolynomial_succ, ih]

/-- A newly allowed complement chooses one of the available positions. -/
theorem phasePolynomial_pascal (r : ℝ) (n k : ℕ) :
    phasePolynomial r (n + 1) (k + 1) =
      phasePolynomial r n (k + 1) + r * phasePolynomial r n k := by
  induction k with
  | zero =>
    simp [phasePolynomial_succ, phasePolynomial_zero, Nat.cast_add]
    ring
  | succ k ih =>
    rw [phasePolynomial_succ r (n + 1) (k + 1), ih,
      phasePolynomial_succ r n (k + 1), Nat.choose_succ_succ', Nat.cast_add,
      phasePolynomial_succ r n k]
    ring

/-- The contribution of all still surviving branches, after n steps.
The inequality applies to arbitrary real majorants under the three listed
recurrences and uses no independence or orthogonality assumption. -/
theorem finite_phase_bound (u : ℕ → ℕ → ℝ) (q c : ℝ) (hq : 0 < q) (hc : 0 ≤ c)
    (initial : ∀ k, u 0 k ≤ 1)
    (last : ∀ n, u (n + 1) 0 ≤ q * u n 0)
    (step : ∀ n k, u (n + 1) (k + 1) ≤ q * u n (k + 1) + c * u n k)
    (n k : ℕ) :
    u n k ≤ q ^ n * phasePolynomial (c / q) n k := by
  induction n generalizing k with
  | zero => simpa [phasePolynomial_initial] using initial k
  | succ n ih =>
    cases k with
    | zero =>
      calc
        u (n + 1) 0 ≤ q * u n 0 := last n
        _ ≤ q * (q ^ n * phasePolynomial (c / q) n 0) :=
          mul_le_mul_of_nonneg_left (ih 0) hq.le
        _ = _ := by simp [phasePolynomial_zero, pow_succ, mul_comm]
    | succ k =>
      calc
        u (n + 1) (k + 1) ≤ q * u n (k + 1) + c * u n k := step n k
        _ ≤ q * (q ^ n * phasePolynomial (c / q) n (k + 1)) +
            c * (q ^ n * phasePolynomial (c / q) n k) :=
          add_le_add (mul_le_mul_of_nonneg_left (ih (k + 1)) hq.le)
            (mul_le_mul_of_nonneg_left (ih k) hc)
        _ = _ := by
          rw [phasePolynomial_pascal, pow_succ]
          field_simp

/-- With a fixed phase budget the loss over the exponential rate is polynomial. -/
theorem phasePolynomial_le (r : ℝ) (hr : 0 ≤ r) (n k : ℕ) :
    phasePolynomial r n k ≤ (k + 1 : ℝ) * (1 + (n : ℝ) * r) ^ k := by
  have hnr : 0 ≤ (n : ℝ) * r := mul_nonneg (Nat.cast_nonneg n) hr
  unfold phasePolynomial
  calc
    _ ≤ ∑ _i ∈ range (k + 1), (1 + (n : ℝ) * r) ^ k := by
      apply sum_le_sum
      intro i hi
      have hi' : i ≤ k := Nat.lt_succ_iff.mp (mem_range.mp hi)
      have hc : (n.choose i : ℝ) ≤ (n : ℝ) ^ i := by exact_mod_cast Nat.choose_le_pow n i
      calc
        _ ≤ (n : ℝ) ^ i * r ^ i := mul_le_mul_of_nonneg_right hc (pow_nonneg hr i)
        _ = ((n : ℝ) * r) ^ i := (mul_pow _ _ _).symm
        _ ≤ (1 + (n : ℝ) * r) ^ i := pow_le_pow_left₀ hnr (by linarith) i
        _ ≤ (1 + (n : ℝ) * r) ^ k := pow_le_pow_right₀ (by linarith) hi'
    _ = _ := by simp

/-- A direct finite-n certificate for the scalar step in phase elimination. -/
theorem finite_phase_polynomial_bound (u : ℕ → ℕ → ℝ) (q c : ℝ)
    (hq : 0 < q) (hc : 0 ≤ c) (initial : ∀ k, u 0 k ≤ 1)
    (last : ∀ n, u (n + 1) 0 ≤ q * u n 0)
    (step : ∀ n k, u (n + 1) (k + 1) ≤ q * u n (k + 1) + c * u n k)
    (n k : ℕ) :
    u n k ≤ q ^ n * ((k + 1 : ℝ) * (1 + (n : ℝ) * (c / q)) ^ k) :=
  (finite_phase_bound u q c hq hc initial last step n k).trans
    (mul_le_mul_of_nonneg_left (phasePolynomial_le _ (div_nonneg hc hq.le) n k)
      (pow_nonneg hq.le n))

#print axioms finite_phase_bound
#print axioms finite_phase_polynomial_bound

end ExteriorTower
