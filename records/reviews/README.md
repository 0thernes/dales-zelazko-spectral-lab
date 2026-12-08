# Cycle 1 review index

Each numbered report below records an in-team inspection of the entire pinned repository with a different technical question and falsification attempt. The three reviews examined the same baseline, which makes their coverage comparable. The targeted follow-up work and the number of mathematical test cases carry separate counts.

| Review | Baseline | Material and outcome |
| --- | --- | --- |
| [0001 · Proofs and published pages](c1-0001.md) | de2f5f0 | Checked 79 tracked files, rebuilt and compared both PDFs, tested 84 primitive periodic-word cases at both endpoint degrees. Demonstrated the baseline CI could accept a new abstract with the old PDF. Located a dangling archival index link. |
| [0002 · Implications and primary sources](c1-0002.md) | de2f5f0 | Checked 79 files and the analytic argument for nonseparable Banach spaces. Constructed witnesses for every noncompact operator. Clarified which source establishes the algebraic and completed crossed products. |
| [0003 · Evidence and reproducibility](c1-0003.md) | de2f5f0 | Checked 79 files and the 90 standard items. Independently traversed 177,147 ternary words, recovered all 2,250 orbits, and distinguished the 300 additional four-letter relations. Demonstrated the JSON type-confusion bug and the inventory's inclusion of untracked files. |

## Disposition

The revised package compares a canonical PDF build in CI, gives readers a replacement for the frozen archive's absent index, cites the completed crossed-product model, and records the exact norm of the induced adjoint. The task runner compares typed JSON and inventories only tracked file paths. Regression tests cover duplicate JSON keys, a missing tracked file, malformed native census rows and inconsistent output dimensions. Linux ASan and UBSan execution of the C++ census covered all fourteen supported parameter pairs. The standards table corrects the earlier native-code and licensing dispositions.

One [scoped mathematical review](sharpness.md) separately challenged the sharp bounds and examples. Additional kernel replays, finite cases and file hashes supply their own evidence. Three indexed whole-package passes have been recorded in cycle 1 (target 1,000). Cycles 2 and 3 have yet to begin. The paper remains open to independent specialist review.
