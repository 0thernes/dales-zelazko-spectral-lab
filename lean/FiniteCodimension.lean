import Mathlib.Algebra.Module.FinitePresentation
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.RingTheory.SimpleModule.Basic

/-! The finite-codimension transfer used in the character-fiber theorem.
Ideals of a possibly noncommutative ring in Mathlib are left ideals. -/

namespace ExteriorTower

universe u v
variable {k : Type u} [Field k] {A : Type v} [Ring A] [Algebra k A]

private theorem presentation_of_small_simples (r : ℕ)
    (h : ∀ M : Ideal A, M.IsMaximal → Module.Finite k (A ⧸ M) →
      Module.finrank k (A ⧸ M) ≤ r → M.FG) (n : ℕ) (hr : n ≤ r)
    (V : Type v) [AddCommGroup V] [Module k V] [Module A V] [IsScalarTower k A V]
    [Module.Finite k V] (hn : Module.finrank k V = n) : Module.FinitePresentation A V := by
  classical
  induction n using Nat.strong_induction_on generalizing V with
  | h n ih =>
    cases subsingleton_or_nontrivial V with
    | inl hV => exact inferInstance
    | inr hV =>
      have : Module.Finite A V := Module.Finite.of_restrictScalars_finite k A V
      obtain ⟨S, hS⟩ := IsCoatomic.exists_coatom (α := Submodule A V)
      have hsimp : IsSimpleModule A (V ⧸ S) := isSimpleModule_iff_isCoatom.mpr hS
      obtain ⟨M, hm, ⟨e⟩⟩ := isSimpleModule_iff_quot_maximal.mp hsimp
      let f := (e.toLinearMap.comp S.mkQ).restrictScalars k
      have hf : Function.Surjective f := e.surjective.comp S.mkQ_surjective
      have : Module.Finite k (A ⧸ M) := Module.Finite.of_surjective f hf
      have hdim : Module.finrank k (A ⧸ M) ≤ Module.finrank k V :=
        LinearMap.finrank_le_finrank_of_surjective hf
      have hfg := h M hm inferInstance (hdim.trans (hn.le.trans hr))
      have : Module.FinitePresentation A (A ⧸ M) :=
        (Module.FinitePresentation.fg_ker_iff M.mkQ M.mkQ_surjective).mp
          (by simpa only [Submodule.ker_mkQ] using (show Submodule.FG M from hfg))
      have : Module.FinitePresentation A (V ⧸ S) := Module.FinitePresentation.of_equiv e.symm
      have hlt : Module.finrank k S < n := by
        rw [← hn]
        exact Submodule.finrank_lt (show S.restrictScalars k ≠ ⊤ from
          fun he => hS.ne_top (by simpa using he))
      have : Module.Finite k S := inferInstanceAs (Module.Finite k (S.restrictScalars k))
      have : Module.FinitePresentation A S := ih _ hlt (hlt.le.trans hr) S rfl
      have : Module.FinitePresentation A (LinearMap.ker S.mkQ) := by
        rw [Submodule.ker_mkQ]
        infer_instance
      exact Module.finitePresentation_of_ker S.mkQ S.mkQ_surjective

/-- A left ideal of finite codimension which fails finite generation forces a maximal
left ideal with the same failure and with no greater codimension. -/
theorem exists_maximal_not_fg_of_finite_codimension
    (K : Ideal A) [Module.Finite k (A ⧸ K)] (hK : ¬ K.FG) :
    ∃ M : Ideal A, M.IsMaximal ∧ ¬ M.FG ∧ Module.Finite k (A ⧸ M) ∧
      Module.finrank k (A ⧸ M) ≤ Module.finrank k (A ⧸ K) := by
  classical
  by_contra hex
  have h (M : Ideal A) (hm : M.IsMaximal) (hfin : Module.Finite k (A ⧸ M))
      (hdim : Module.finrank k (A ⧸ M) ≤ Module.finrank k (A ⧸ K)) : M.FG := by
    by_contra hfg
    exact hex ⟨M, hm, hfg, hfin, hdim⟩
  have : Module.FinitePresentation A (A ⧸ K) :=
    presentation_of_small_simples (k := k) _ h _ le_rfl (A ⧸ K) rfl
  apply hK
  change Submodule.FG K
  simpa only [Submodule.ker_mkQ] using
    Module.FinitePresentation.fg_ker K.mkQ K.mkQ_surjective

end ExteriorTower

#print axioms ExteriorTower.exists_maximal_not_fg_of_finite_codimension
