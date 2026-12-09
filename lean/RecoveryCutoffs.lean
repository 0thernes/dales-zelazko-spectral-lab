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
private def endpoint (n : Nat) (second upper : Bool) : Int × Int :=
  let P : Int := 2^(n+2)
  let D : Int := 2*(n : Int)+4
  let K := P-2*(n : Int)
  let twiceA := D*(D-5)
  let threeB := (D-1)*(2*D^2-13*D+12)
  if second then
    let q := 6*P^2
    let center := q*K-3*P*twiceA-2*threeB
    (if upper then center+3 else center-3, q)
  else
    let q := 2*P
    let center := q*K-twiceA
    (if upper then center+1 else center-1, q)

/-- Independent rational statement of the half-unit rounding windows, in
the chain-length convention m=n+1. -/
private def intended (n : Nat) (second upper : Bool) : Int × Int :=
  let add (x y : Int × Int) := (x.1*y.2+y.1*x.2, x.2*y.2)
  let m : Int := (n : Int)+1
  let P : Int := 2^(n+2)
  let K := P-2*(n : Int)
  let A := (m+1)*(2*m-3)
  let threeB := (4*m+2)*(4*m^2-5*m-3)
  let sign : Int := if upper then 1 else -1
  let first := add (K,1) (-A,P)
  if second then
    add (add first (-threeB,3*P^2)) (sign,2*P^2)
  else
    add first (sign,2*P)

private def meansThreshold (n : Nat) (second upper : Bool) : Bool :=
  let (p,q) := endpoint n second upper
  let (a,b) := intended n second upper
  decide (0 < q) && decide (0 < b) && decide (p*b = a*q)



private def fourSigns (n : Nat) : Bool :=
  let side (second upper positive : Bool) :=
    let (p,q) := endpoint n second upper
    checkSide n p q positive
  side false false (decide (n < 13)) && side false true true &&
    side true false (decide (n < 21)) && side true true true

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
/-- The fractions actually tested are the paper's half-unit endpoints. -/
theorem initial_threshold_meanings : ∀ i : Fin 63,
    let n := i.val+1
    (meansThreshold n false false && meansThreshold n false true &&
     meansThreshold n true false && meansThreshold n true true) = true := by
  decide



set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
/-- Every leading minor is positive, and the four terminal signs give the
cutoffs in the finite range 1 ≤ n ≤ 63. The proof uses kernel reduction. -/
theorem initial_recovery_signs : ∀ i : Fin 63, fourSigns (i.val+1) = true := by
  decide

end ExteriorTower.RecoveryCutoffs

#print axioms ExteriorTower.RecoveryCutoffs.initial_threshold_meanings
#print axioms ExteriorTower.RecoveryCutoffs.initial_recovery_signs
