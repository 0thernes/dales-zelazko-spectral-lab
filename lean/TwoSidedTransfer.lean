import Mathlib.Algebra.Module.FinitePresentation
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.RingTheory.FiniteLength
import Mathlib.RingTheory.Ideal.Colon

/-! Containment in the finite-codimension transfer (Dales--Żelazko, Lemma 2.9).
The first theorem works over any unital ring with a quotient of finite left-module length.
Its filtration argument also follows from Reyes, *A one-sided Prime Ideal Principle for
noncommutative rings*, Corollary 4.9, applied to the opposite ring and the family of
finitely generated right ideals. All finite-generation assertions here refer to left ideals. -/

namespace ExteriorTower

universe u v
variable {A : Type v} [Ring A]

private theorem presentation_of_finite_length_over_ideal (K : Ideal A)
    (h : ∀ M : Ideal A, M.IsMaximal → K ≤ M → M.FG)
    {V : Type v} [AddCommGroup V] [Module A V] (hV : IsFiniteLength A V)
    (hann : K ≤ Module.annihilator A V) : Module.FinitePresentation A V := by
  induction hV with
  | of_subsingleton => infer_instance
  | @of_simple_quotient V _ _ S hs _ ih =>
    obtain ⟨M, hm, ⟨e⟩⟩ := isSimpleModule_iff_quot_maximal.mp hs
    let f := e.toLinearMap.comp S.mkQ
    have hf : Function.Surjective f := e.surjective.comp S.mkQ_surjective
    have hannM := hann.trans (f.annihilator_le_of_surjective hf)
    have hKM : K ≤ M := by
      intro x hx
      have hx1 := Module.mem_annihilator.mp (hannM hx) (M.mkQ 1)
      have hzero : M.mkQ x = 0 := by
        simpa only [← map_smul, smul_eq_mul, mul_one] using hx1
      simpa only [Submodule.ker_mkQ] using
        (show x ∈ LinearMap.ker M.mkQ from hzero)
    have : Module.FinitePresentation A (A ⧸ M) :=
      (Module.FinitePresentation.fg_ker_iff M.mkQ M.mkQ_surjective).mp
        (by simpa only [Submodule.ker_mkQ] using (show Submodule.FG M from h M hm hKM))
    have : Module.FinitePresentation A (V ⧸ S) := Module.FinitePresentation.of_equiv e.symm
    have : Module.FinitePresentation A S :=
      ih (hann.trans (S.subtype.annihilator_le_of_injective S.injective_subtype))
    have : Module.FinitePresentation A (LinearMap.ker S.mkQ) := by
      rw [Submodule.ker_mkQ]
      infer_instance
    exact Module.finitePresentation_of_ker S.mkQ S.mkQ_surjective

/-- A non-finitely-generated two-sided ideal with finite-length quotient lies in
a maximal left ideal that also fails finite generation. -/
theorem exists_maximal_ge_not_fg_of_finite_length
    (K : Ideal A) [K.IsTwoSided] (hlen : IsFiniteLength A (A ⧸ K)) (hn : ¬ K.FG) :
    ∃ M : Ideal A, M.IsMaximal ∧ K ≤ M ∧ ¬ M.FG := by
  classical
  by_contra h
  have hh (M : Ideal A) (hm : M.IsMaximal) (hKM : K ≤ M) : M.FG := by
    by_contra hnM
    exact h ⟨M, hm, hKM, hnM⟩
  have : Module.FinitePresentation A (A ⧸ K) :=
    presentation_of_finite_length_over_ideal K hh hlen (le_of_eq Ideal.annihilator_quotient.symm)
  apply hn
  change Submodule.FG K
  simpa only [Submodule.ker_mkQ] using
    Module.FinitePresentation.fg_ker K.mkQ K.mkQ_surjective

/-- Over any field the containing maximal left ideal can be chosen with codimension
at most that of the given two-sided ideal. -/
theorem exists_maximal_ge_not_fg_of_finite_codimension
    {k : Type u} [Field k] [Algebra k A] (K : Ideal A) [K.IsTwoSided]
    [Module.Finite k (A ⧸ K)] (hn : ¬ K.FG) :
    ∃ M : Ideal A, M.IsMaximal ∧ K ≤ M ∧ ¬ M.FG ∧ Module.Finite k (A ⧸ M) ∧
      Module.finrank k (A ⧸ M) ≤ Module.finrank k (A ⧸ K) := by
  have hlen : IsFiniteLength A (A ⧸ K) :=
    isFiniteLength_iff_isNoetherian_isArtinian.mpr
      ⟨isNoetherian_of_tower k inferInstance, isArtinian_of_tower k inferInstance⟩
  obtain ⟨M, hm, hKM, hnM⟩ := exists_maximal_ge_not_fg_of_finite_length K hlen hn
  let f := K.liftQ M.mkQ (by simpa only [Submodule.ker_mkQ] using hKM)
  have hf : Function.Surjective (f.restrictScalars k) := by
    intro y
    obtain ⟨a, rfl⟩ := M.mkQ_surjective y
    exact ⟨K.mkQ a, rfl⟩
  exact ⟨M, hm, hKM, hnM, Module.Finite.of_surjective (f.restrictScalars k) hf,
    LinearMap.finrank_le_finrank_of_surjective hf⟩

end ExteriorTower

#print axioms ExteriorTower.exists_maximal_ge_not_fg_of_finite_length
#print axioms ExteriorTower.exists_maximal_ge_not_fg_of_finite_codimension
