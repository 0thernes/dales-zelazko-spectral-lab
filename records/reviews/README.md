# Cycle 1 review index

Each numbered report below records an in-team inspection of the entire pinned repository with a different technical question and falsification attempt. The first three reviews examined de2f5f0. The next three examined 70bfb7d after its 21 additions to the tracked file set. Reviews 0007–0009 examined the public v0.2.0 tag at 8971c3c. Reviews 0010–0012 examined the 112 tracked files at public v0.3.0 (e214114), with additional checks on the companion draft. Reviews 0013–0015 examined all 123 files at v0.4.0 (e676aea). Reviews 0016–0018 examined all 140 files at 3c08fb2. Reviews 0019–0021 examined all 146 files at 0392ca1. The targeted follow-up work and the number of mathematical test cases carry separate counts.

| Review | Baseline | Material and outcome |
| --- | --- | --- |
| [0001 · Proofs and published pages](c1-0001.md) | de2f5f0 | Checked 79 tracked files, rebuilt and compared both PDFs, tested 84 primitive periodic-word cases at both endpoint degrees. Demonstrated the baseline CI could accept a new abstract with the old PDF. Located a dangling archival index link. |
| [0002 · Implications and primary sources](c1-0002.md) | de2f5f0 | Checked 79 files and the analytic argument for nonseparable Banach spaces. Constructed witnesses for every noncompact operator. Clarified which source establishes the algebraic and completed crossed products. |
| [0003 · Evidence and reproducibility](c1-0003.md) | de2f5f0 | Checked 79 files and the 90 standard items. Independently traversed 177,147 ternary words, recovered all 2,250 orbits, and distinguished the 300 additional four-letter relations. Demonstrated the JSON type-confusion bug and the inventory's inclusion of untracked files. |
| [0004 · Formal scope and spectral growth](c1-0004.md) | 70bfb7d | Examined all 100 files. Distinguished exponential growth in period from subexponential growth in Euclidean matrix size, checked an actual one-sided noncontainment example and its printed norm, and tested whether the field hypotheses could be weakened. |
| [0005 · Independent spectral calculation](c1-0005.md) | 70bfb7d | Reviewed all 100 files and both PDFs. A separate 2,650-digit interval computation narrowed the full-degree squared resolvent norm to an interval of width one. Found two defects in the helper's accepted types and paper metadata. |
| [0006 · Release fidelity and isolated Git tests](c1-0006.md) | 70bfb7d | Reviewed a public checkout of all 100 paths and rebuilt the PDF. Found an inherited Git index could redirect writes by a unit test; reproduced on a disposable sentinel. Reconciled stale version and platform entries. |
| [0007 · Real and complex scalars](c1-0007.md) | 8971c3c | Checked the full 104-path tag and both PDFs, derived the sharp real-field extension, and tested scalar descent on exact vectors with noncommuting coefficient actions. |
| [0008 · Finite disk geometry](c1-0008.md) | 8971c3c | Checked all 104 paths and both PDFs. Reproduced the full-degree interval with binary integer enclosures, challenged radiality with a nonradial nilpotent control, and exposed an incorrect complex norm helper. |
| [0009 · Public evidence and independent integer certificate](c1-0009.md) | 8971c3c | Compared all tagged public files and the distributed PDF, varied precision, rounding context and locale, and independently determined both full-degree endpoint signs via integer symmetric functions. |
| [0010 · Source and artifact correspondence](c1-0010.md) | e214114 | Audited the 112-file tree, extracted both PDFs and tested stale-document and stale-Lean-receipt mutations. |
| [0011 · Independent scalar boundary equation](c1-0011.md) | e214114 | Reviewed the pinned package and challenged the two correction terms through a scalar root enclosure and four deliberately wrong intervals. |
| [0012 · Attribution and the open Ising gap](c1-0012.md) | e214114 | Checked the provenance chain, classical edge equation, fixed-field remainder and four independent rational-field determinant brackets. |
| [0013 · Uniformity and changing parameters](c1-0013.md) | e676aea | Read all 123 paths and 33 PDF pages. Constructed moving spectral points and moving fields that falsify stronger uniformity claims. |
| [0014 · Signed eigenvalue comparisons](c1-0014.md) | e676aea | Audited the finite verifiers and discriminated the least Gram eigenvalue from higher roots, including threshold and normalization mutations. |
| [0015 · Finite-chain antecedents and crossover](c1-0015.md) | e676aea | Traced the smooth crossover and field coordinate to prior work. Derived the exact moving-threshold gap and compared it with the fixed-field expansion. |
| [0016 · Threshold spectral partners](c1-0016.md) | 3c08fb2 | Checked interleaved energy pairs and the distinction between pairing and adjacency. |
| [0017 · Formal endpoints](c1-0017.md) | 3c08fb2 | Independently computed the minor signs and challenged the theorem with altered endpoints and index ranges. |
| [0018 · Absolute spin energies](c1-0018.md) | 3c08fb2 | Found that incorrect absolute energies could pass the comparison. Added exact spin-parity inertia and malformed-report controls. |
| [0019 · Tor and the matrix corner](c1-0019.md) | 0392ca1 | Checked 36 finite left- and right-module cases and exhibited a Banach syzygy with nonclosed radical product. |
| [0020 · Which compiler replayed the proof?](c1-0020.md) | 0392ca1 | Replayed against a conflicting toolchain and stale objects, detected a relative-path failure and retested the fix. |
| [0021 · Growth of new relations](c1-0021.md) | 0392ca1 | Checked the tower multipliers and the new stage interval against a separate rational nullspace calculation. |

## Disposition

The revised package compares a canonical PDF build in CI, gives readers a replacement for the frozen archive's absent index, cites the completed crossed-product model, and records the exact norm of the induced adjoint. The task runner compares typed JSON and inventories only tracked file paths. Regression tests cover duplicate JSON keys, a missing tracked file, malformed native census rows and inconsistent output dimensions. Linux ASan and UBSan execution of the C++ census covered all fourteen supported parameter pairs. The standards table corrects the earlier native-code and licensing dispositions.

The second group led to an explicit subexponential upper bound in Euclidean matrix dimension, a correction on one-sided containment, strict integer degree handling, PDF title and byline metadata, and isolation tests that preserve the caller's Git index. The independent width-one enclosure is now checked by a standard-library program in hosted CI.

The third group led to a Hermitian norm regression, explicit decimal-context settings, a real form of the positive theorem, and proofs of the geometry and rounding results. The ledger gives each result its proof scope.

The fourth group exposed missing bindings between derived artifacts and their sources. CI now rebuilds both papers and checks all three historical Lean source digests. A second arithmetic route to the degree-4,094 interval uses the scalar boundary equation. [Root checker](../../tools/secular_root_check.py) · [Receipt checks](../../tests/test_lean_receipts.py)

One [scoped mathematical review](sharpness.md) separately challenged the sharp bounds and examples. Additional kernel replays, finite cases and file hashes supply their own evidence. Twenty-one indexed whole-package passes have been recorded in cycle 1 (target 1,000). Cycles 2 and 3 have yet to begin. The paper remains open to independent specialist review.
