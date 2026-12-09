import Init

/-! Exact determinant signs for the two scaled recovery thresholds of the
finite chain. The link between inertia and the squared resolvent norm, and
the infinite tail from degree 64 onward, are proved in secular-series.tex. -/

namespace ExteriorTower.RecoveryCutoffs

/-- Consecutive leading determinants and strict positivity through this site. -/
private def leading (diagonal couplingSq : Int) : Nat → Int × Int × Bool
  | 0 => (0, 1, true)
  | j + 1 =>
    let (previous, current, positive) := leading diagonal couplingSq j
    let next := diagonal * current - couplingSq * previous
    (current, next, positive && decide (0 < next))

/-- The test matrix is p S*S - q I for a positive squared-norm threshold p/q. -/
private def checkSide (n : Nat) (p q : Int) (expectPositive : Bool) : Bool :=
  let couplingSq := 2*p^2
  let (previous, current, positive) := leading (3*p-q) couplingSq n
  let finalDet := (p-q)*current - couplingSq*previous
  decide (0 < p) && decide (0 < q) && positive &&
    (if expectPositive then decide (0 < finalDet) else decide (finalDet < 0))

/-- Both endpoints of both intervals, with denominators cleared exactly. -/
private def fourSigns (n : Nat) : Bool :=
  let P : Int := 2^(n+2)
  let D : Int := 2*(n : Int)+4
  let K := P-2*(n : Int)
  let twiceA := D*(D-5)
  let threeB := (D-1)*(2*D^2-13*D+12)
  let q₁ := 2*P
  let p₁ := q₁*K-twiceA
  let q₂ := 6*P^2
  let p₂ := q₂*K-3*P*twiceA-2*threeB
  checkSide n (p₁-1) q₁ (decide (n < 13)) &&
    checkSide n (p₁+1) q₁ true &&
    checkSide n (p₂-3) q₂ (decide (n < 21)) &&
    checkSide n (p₂+3) q₂ true

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
/-- Every leading minor is positive, and the four terminal signs give the
cutoffs in the finite range 1 ≤ n ≤ 63. The proof uses kernel reduction. -/
theorem initial_recovery_signs : ∀ i : Fin 63, fourSigns (i.val+1) = true := by
  decide

end ExteriorTower.RecoveryCutoffs

#print axioms ExteriorTower.RecoveryCutoffs.initial_recovery_signs
