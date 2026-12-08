import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Data.Real.Basic

/-! Weighted counts of one or two ordered, disjoint nonempty intervals.
At each appended site an ending interval can be extended (weight two)
or a singleton started (weight one). In the two-interval case a singleton
second interval can follow any earlier first interval. -/
namespace ExteriorTower.FreeChain

structure Counts where
  lastOne : ℤ
  allOne : ℤ
  lastPair : ℤ
  allPair : ℤ

def counts : ℕ → Counts
  | 0 => ⟨0, 0, 0, 0⟩
  | m + 1 =>
    let prev := counts m
    let one := 1 + 2 * prev.lastOne
    let two := prev.allOne + 2 * prev.lastPair
    ⟨one, prev.allOne + one, two, prev.allPair + two⟩

/-- The first total is the trace of the inverse Gram matrix in the paper's
chain calculation. The second total counts its squared two-by-two minors.
The matrix identifications are proved in the paper. -/
theorem counts_closed (m : ℕ) :
    (counts m).lastOne = 2^m - 1 ∧
    (counts m).allOne = 2 * 2^m - m - 2 ∧
    (counts m).lastPair = (m - 3 : ℤ) * 2^m + m + 3 ∧
    2 * (counts m).allPair = (4 * (m : ℤ) - 16) * 2^m + (m : ℤ)^2 + 7*m + 16 := by
  induction m with
  | zero => decide
  | succ m ih =>
    obtain ⟨h1, h2, h3, h4⟩ := ih
    simp only [counts, Nat.cast_succ, pow_succ]
    refine ⟨?_, ?_, ?_, ?_⟩
    · rw [h1]; ring
    · rw [h1, h2]; ring
    · rw [h2, h3]; ring
    · rw [mul_add, h4, h2, h3]; ring

/-- Algebraic error bound from the trace, sum of squared minors, and interlacing
bound on the residual eigenvalues. The hypotheses correspond to the displayed
moment and eigenvalue identities in the paper. -/
theorem rounding_gap {n P L s q : ℝ} (hn : 0 ≤ n) (hs : 0 ≤ s) (hbound : s ≤ 6*n)
    (hq : 0 ≤ q) (hqs : q ≤ s^2) (hF : L+s = P-n-3) (hpos : 0 < P-n-3)
    (hC : 2*(L*s+q) = 2*(n-3)*P + n^2+9*n+24) :
    0 < P-2*n-L ∧
    P-2*n-L ≤ (3*(n+1)*(n+2)/2 + 36*n^2)/(P-n-3) := by
  have ident : (P-2*n-L)*(P-n-3) = 3*(n+1)*(n+2)/2 + s^2-q := by
    rw [show L = P-n-3-s by linarith] at hC ⊢
    nlinarith only [hC]
  have hp : 0 < 3*(n+1)*(n+2)/2 := by nlinarith [sq_nonneg n]
  have hprod : 0 < (P-2*n-L)*(P-n-3) := by linarith
  refine ⟨(mul_pos_iff_of_pos_right hpos).mp hprod, (le_div_iff₀ hpos).mpr ?_⟩
  rw [ident]
  nlinarith [mul_nonneg (sub_nonneg.mpr hbound) (show 0 ≤ 6*n+s by linarith)]

/-- Consecutive scaled leading determinants before the final diagonal entry. -/
private def leading (q b : ℤ) : ℕ → ℤ × ℤ
  | 0 => (0, 1)
  | m + 1 =>
    let t := leading q b m
    (t.2, (3*q-b)*t.2 - 2*q^2*t.1)

private def side (n : ℕ) (q b : ℤ) (positive : Bool) : Bool :=
  let t := leading q b n
  let finalDet := (q-b)*t.2 - 2*q^2*t.1
  (List.range (n+1)).all (fun j => decide (0 < (leading q b j).2)) &&
    (if positive then decide (0 < finalDet) else decide (finalDet < 0))

/-- The three sign columns at K, K-1 and K-1/2 for the eleven initial degrees. -/
theorem initial_minor_signs : ∀ i : Fin 11,
    let n := i.val+1
    let K : ℤ := 2^(n+2) - 2*(n : ℤ)
    (side n K 1 true && side n (K-1) 1 (decide (n ≤ 3)) &&
      side n (2*K-1) 2 (decide (n ≤ 5))) = true := by decide

end ExteriorTower.FreeChain

#print axioms ExteriorTower.FreeChain.counts_closed
#print axioms ExteriorTower.FreeChain.rounding_gap
#print axioms ExteriorTower.FreeChain.initial_minor_signs
