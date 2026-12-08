# Lean verification of the finite-phase estimate

The theorem `ExteriorTower.finite_phase_bound` in [PhaseBound.lean](PhaseBound.lean) proves the truncated binomial upper estimate from the three scalar recurrence inequalities. The theorem `ExteriorTower.finite_phase_polynomial_bound` bounds the sum by a degree-`k` polynomial times the geometric factor `q^n`. Both cover arbitrary natural step counts, phase budgets and real costs with `q > 0` and `c ≥ 0`. The geometric derivation of the recurrences, their use for the exterior tower, and the resulting exact radius are given by the paper proof.

Run these commands in this directory with Elan and Git available. Lake resolves the commit pinned in [lakefile.toml](lakefile.toml). The Mathlib cache command supplies the prerequisite compiled libraries.

```sh
lake update
lake exe cache get
lake env lean -DwarningAsError=true PhaseBound.lean
```

The recorded local run used the Windows Lean 4.35.0 release and an existing Mathlib dependency cache at the pinned revision. It elaborated the proof file from source with warnings treated as errors. The package revision hashes matched the existing Mathlib project's lockfile. The Batteries checkout reported a file-type change to `docs/README.md`. The run reused dependency oleans and did not independently rebuild the Lean compiler or Mathlib. The replay instructions above provision a separate checkout. [Local compiler output, source digest and axiom audit](../evidence/phase-lean.txt)
