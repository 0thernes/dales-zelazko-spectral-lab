# Working-paper release review

## Mathematical review

The source PDF and submitted Lean proof describe one infinite-dimensional example. The challenge's exact left-ideal target, its literal negative, and the numerical claim on page 2 were inspected separately. The external submission belongs to its credited collaboration. The new working paper uses that example throughout. The two final hostile readings tested the bounded-codimension theorem against the compactness assumption, the common character on a quotient of weak-star-null nets, and the direction of adjoint multiplication. They also checked the root-of-unity and residue-class arguments, degree conventions, boundary weights, finite matrix homomorphisms, and the distinction between spectra in a bounded product and spectra in its coordinates. These were AI-assisted readings. No independent human sign-off is recorded.

## Computational review

- The literal-target Lean file imported only Mathlib. Elaboration and module replay both passed under Lean 4.33.1. Retrieval of the proof, statement and manifest from the public URLs in the replication guide matched the three pinned SHA-256 digests. The receipt shows the new module's axiom dependencies and separate end times. An earlier attempt was interrupted while the WSL environment was under memory pressure. A single-thread replay completed under an 8 GiB memory scope. [Receipt](literal-replay.log)
- The two first-window computations use different wedge degrees. At packet width three both found rank 1,948 at degree eleven. The degree-four checker obtained an integral witness for every independent direction and tested an upper bound on all phases. [Degree-three model](relations.json) · [Degree-four model](first-rank.json)
- The bounded Walsh, matrix and nilpotence computations reproduced their saved receipts. Changing the sign of the alternating pair invalidated the projected Walsh norm identity, as expected. An independent Rust determinant census reproduced the earlier exact window report. [Finite models](finite-checks.json) · [Earlier Rust census](../prior/evidence/finite-models.json)
- For two widths and seven alphabet sizes, the C++ site group, the Python dimension formula and the native Eshkol parity calculation gave identical dimensions. The four-letter case at width three has 24,800 first relations. Of those, 300 lie outside the all-symmetric component. The comparison driver now requires a successful native build, preventing an interpreter fallback from masquerading as a native run. [Table](language-comparison.txt)

## Publication review

The final hostile readings caught a character-encoding error in the surname Żelazko, a reading-guide entry that conflated two kinds of representation, a stale source inventory, and omission of the successful local Lean replay from the reader instructions. The fixes were applied in the TeX source, guide and reproduction commands. The paper was rebuilt with Tectonic 0.17.0+20260731. All 16 pages were rendered for layout inspection. Unicode-normalized PDF extraction verified the surname. The LaTeX log contained no unresolved references or overfull boxes. The inventory is regenerated after edits and excludes transient compiler logs. The owner authorized public release under 0thernes.

The repository records mathematical reviews, bounded computations, source inspections and replay evidence at their actual scopes. Three thousand distinct comprehensive, whole-repository hardening passes have not been performed. The finite-case counts above measure the objects their programs actually tested.
