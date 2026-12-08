# Research and build standards audit

**Review date:** December 8, 2026. **Scope:** the Dales–Żelazko research repository and its supplied sources. The item dispositions describe a local working draft. The [full owner-authored standard](../docs/build-standard.md) defines the checks for all 90 identifiers.

## Contents

1. [Source identity and credit](#source-identity-and-credit)
2. [Research evidence](#research-evidence)
3. [Checks performed](#checks-performed)
4. [Repository items A01–A45](#repository-items-a01a45)
5. [Verification items B01–B45](#verification-items-b01b45)
6. [Findings](#findings)

## Source identity and credit

The two canonical folders on the SSD are `I:\White Papers` and `I:\All GH Repos\Repo Checklist`. The four named standards on that drive have byte-identical SHA-256 values to the copies supplied from Downloads. The two conversation notes were read as methodological suggestions. In particular, a counterexample must meet every hypothesis, and provenance should distinguish the original authors' work from work performed here.

| Source | SHA-256 of supplied bytes |
|---|---|
| dales-zelazko-disproof.pdf | `df817faf1a5d0d5c7c85630084d50f70d33199c4868fbf994416f5d5816e0c7d` |
| Listen.txt | `2ecd7a3e3056f52cecef02bba8cdd8d6e96adac4824dd97f28541ddc8c68eda8` |
| This too.....different angle but importa.txt | `91ec83c2e2717354292502fd2f47dad56b865542d0cdb2519e77e05d873aaa2e` |
| DEFENSIBLE_INDEPENDENT_AI_RESEARCH_PLAYBOOK.md | `3249b8873f17c4ee06be09040ace6f17e029ec074438945ed954c0f6a9b00254` |
| GEMINI_INDEPENDENT_SCIENTIST_VERIFICATION_PLAYBOOK.txt | `71566e6b2a8a529cb927671b8b085f326eefbe0732cf06922d0e903011d13dac` |
| build-standard.txt | `602a9556484342df1c5543492521cb3912277bf09b9d4fbf70a152bc0ee5b752` |
| build-standard-prompt.md | `751b5db7da9570f56d0159466b92e7fa09f1a69c8e86093748188266eb79745a` |

`docs/build-standard.md` reproduces Alex Donahue's *Build Standard for LLMs*, v1.2.0, November 24, 2026, from the SSD, SHA-256 `0596a0cdb31f9c33f84604ab48828a2a22d881188cdbfc6de36965747940f6df`. It carries the owner's existing CC BY 4.0 licence. The same text appears as the second part of the generated context. [Licence terms](https://creativecommons.org/licenses/by/4.0/)

A read-only GitHub search found this target in two 0thernes catalog mirrors. The entries record problem metadata. The proof pull request belongs to the Left to Solve project. [Catalog snapshot](https://github.com/0thernes/unsolved-mathematics/blob/83fb1493aa44848240788b2f2eeeebca9857a328/docs/external/programs/community-proposals.md) · [Proof pull request](https://github.com/lefttosolve2/open-math-agents/pull/227766)

## Research evidence

| Research requirement | Application here |
|---|---|
| Statement fidelity | Compare complex scalars, completeness, the unit, all algebraically maximal proper left ideals, finite generation with left coefficients and algebraic finite dimension. A topological generating set or a proof for a subclass changes the claim. |
| Adversarial reading | Test intermediate estimates and their quantifiers independently. A false intermediate sentence can coexist with a valid main theorem if a corrected proof supplies what is needed. |
| Formal verification | Record exact source hashes, Lean target and provenance. The public independent checker report from gwr0-0 states that the exact PR file compiled against the tracked statement. The report covers the principal Lean theorem. Additional numerical bounds and prose corollaries need their own justification. [Public replay](https://github.com/lefttosolve2/open-math-agents/pull/227766#issuecomment-7530004260) |
| Credit and novelty | Credit the disproof team, identify published predecessors of positive subclass results and label new derivations by scope. A date, hash or fresh implementation gives no priority guarantee. |
| Evidence level | Distinguish finite calculations, paper proofs, kernel replays, semantic review and independent peer review. The research playbook calls for a separate human sign-off on statement fidelity before a release. |
| Research transparency | Describe AI's role and the human review actually performed. A model is a tool. The new draft cannot assert an author's personal approval, conflict-of-interest declaration or a publication decision for them. |
| Publication | A release needs a frozen paper, code and provenance record. DOI, SWHID, public peer review, human approval and journal status each require separate evidence. |
| Empirics | The claims are mathematical. Significance tests, confidence intervals for effect size, random seeds for purported observations, ML evaluation and statistical preregistration do not establish these claims. |

## Checks performed

* Compared SHA-256 values using PowerShell `Get-FileHash` on all named inputs and both sets of standards. The value for the manuscript identifies the private input used by the auditors.
* Checked the two action identities in the workflow against their GitHub release commits. The workflow specifies read-only repository access, an exact Python version and three operating systems. Hosted execution requires a push to a configured remote. [Checkout v7.0.1](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1) · [setup-python v7.1.0](https://github.com/actions/setup-python/commit/6d4fd22b20465ccc0f7354476588e8df7c9ca0e0)
* Parsed the actual YAML and inspected the operating-system matrix. Checked `tools/agent_context.py` with Ruff 0.17.6, corrected its reported spacing issue and reran Ruff successfully.
* On Windows AMD64, CPython 3.12.10, reproduced the context in an empty temporary tree with brackets in its name and a working directory outside the tree. An absent output, an extra byte in the output and a change to the source each made `--check` exit 1. That mode preserved the modified output byte-for-byte. Regeneration restored exit 0 and reproduced SHA-256 `165ed5ab9fc3537ff222e5029dea0b8b75858ee98751f36855b40c394ef650f7` for the unmodified inputs. Replay the positive case with `python tools/agent_context.py --check`.
* Independently ran `py -3.12 tools/verify.py --rust --output <temporary-file>` with CPython 3.12.10 and rustc 1.94.1 on Windows AMD64. The output reproduced the archived [finite-model report](../evidence/finite-models.json) byte for byte, SHA-256 `39bf08cc548fede759c0163607b06411980177e7654f754cf8bcade8a3497d62`. Python and Rust agreed on all 8,190 binary word coordinates of lengths 1 through 12. These are finite-model cases. Ruff's E9, F63, F7 and F82 checks passed on the Python tools.
* On the same physical machine, Ubuntu under WSL2 (Linux 6.6.87.2, x86_64, Python 3.12.3) passed the context check and reproduced all fields of the Python-only report. Compared the parsed JSON to the Windows report with its Rust-only field removed. On Windows, built the Rust oracle with overflow checks enabled at both optimization levels 0 and 3. Both runs emitted 8,190 identical rows, SHA-256 `0836da241e8dd8d38a968544faed03093e773ad7a29c93049873b4be1cf6c361`. This tests the full fixed input domain against arithmetic overflow in the current code.
* Rebuilt six deliberate faults in separate temporary copies and executed the verifier after each change. The files under review had SHA-256 `452d28a427eff1c9f9d10c61f7f9f3210767ec7e1a2e695f4bc9149bc5b99e10` (Python) and `67c649233a6adc542544d5252fa0084a0b21465e9c4d9c280f964cef871f0478` (Rust). In each copy the process exited 1 and its diagnostic identified the faulty invariant. Restore the source bytes before introducing the next change.

| Isolated change | Rejection diagnostic |
|---|---|
| Make every packet permutation sign positive | `antisymmetry` |
| Require the two-stage expansion to have only positive coefficients | `two-level wedge` |
| Halve every diagonal contribution in the rational window projector | `projector trace` |
| Remove the failed-measurement transition to the next phase | `phase elimination` |
| Return the complementary projector diagonal from Rust | `Rust minor` |
| Shorten the Rust window loop to lengths 1 through 11 | `missing Rust coordinates` |

The last two changes were tested with `--rust`. The six selected faults assess those six checks. They do not define an overall mutation-coverage percentage.

## Repository items A01–A45

“Open” means the complete standard acceptance criterion has yet to be evidenced. “Outside scope” gives the condition that is absent from this working draft. A file or a workflow alone supplies only part of the evidence for items requiring actual execution.

| ID | Disposition and evidence |
|---|---|
| A01 | Open pending a clean-clone test of the README commands, navigation and stated licence. |
| A02 | Outside scope while the new repository is local and carries no service badges. |
| A03 | Open pending clean-environment execution of the complete README quickstart. |
| A04 | Open pending concordance between every documented example, a documented rejection example and actual output. |
| A05 | Open. The verifier has visible output. The acceptance test calls for reproducible demo media. |
| A06 | Open. The supplied standard has its own licence. A project-wide licence must have a documented grant and appropriate scope. |
| A07 | Open pending a changelog, version and matching release tag. |
| A08 | Open pending tag and version consistency across the release artifacts. |
| A09 | Open pending a recorded clean-clone run and count of the finite checks. |
| A10 | Open. The push workflow exists in `.github/workflows/ci.yml`; latest-commit success and remote settings require remote evidence. |
| A11 | Open for a downloadable release with checksums and notes. |
| A12 | Open pending post-build Git status of a fresh checkout. |
| A13 | `.gitattributes` and `.editorconfig` specify LF and UTF-8 text. Index-wide line-ending check is required after the first commit. |
| A14 | Outside scope until public contribution is enabled. |
| A15 | Outside scope at the local-draft stage without an outside interaction channel. |
| A16 | Outside scope at the local-draft stage. A public repository requires an actual private security contact. |
| A17 | Outside scope at the local-draft stage without a public support channel. |
| A18 | Outside scope until the project uses a hosted issue tracker. |
| A19 | Outside scope until hosted repository metadata exists. |
| A20 | Open. The project has a docs directory. The full standard additionally asks for architecture and navigation checks. |
| A21 | Open for documenting any design decisions that materially affect the mathematical checks. |
| A22 | Open pending validation of versioned citation metadata. |
| A23 | Open pending verification of the project's commits and branch identity. |
| A24 | Open pending full-history and tracked-file inspection. A release PDF and generated agent context are intentional artifacts worth identifying explicitly. |
| A25 | Open. Three hosted operating systems are configured. No hosted matrix result is claimed in this review. |
| A26 | Outside scope until a public repository uses a social preview. |
| A27 | Outside scope for this local paper and executable draft without a deployed site. |
| A28 | Outside scope for scripts run directly from a checkout. |
| A29 | Open for the ongoing research program if a release roadmap is maintained. |
| A30 | Outside scope before a hosted issue tracker is in use. |
| A31 | Open. A direct command for each check is documented. The standard additionally asks for listing setup, test and reproduction recipes. |
| A32 | Agent pointers, generated context, source and generator are present. Reproduction and corruption checks are recorded above. |
| A33 | Open pending verification that every configurable option and required input is documented. |
| A34 | Outside scope for batch scripts without a service or persistent job. |
| A35 | Open for the offsite mirror. The project has no persistent application database. |
| A36 | Outside scope because the draft deploys no running service. |
| A37 | Outside scope because the project makes no software performance claim. |
| A38 | Open for the language support statement. The draft uses English; interactive UI testing concerns any later interface. |
| A39 | The supplied standard is attributed above. Open for a complete release-time third-party inventory. |
| A40 | Outside scope. Running the verifier does not call an AI model. |
| A41 | Outside scope at the first draft, with no released interface being removed. |
| A42 | Outside scope until the new project has a public maintenance status. |
| A43 | Open for the CLI's runnable examples and evidence of their execution. |
| A44 | Open for a domain glossary with evidence for the reader's questions. |
| A45 | Outside scope for a verifier without telemetry, user profiles or personal-data collection. Bibliographic attribution is the purpose of the public author names cited. |

## Verification items B01–B45

| ID | Disposition and evidence |
|---|---|
| B01 | Open pending complete clean-environment reproduction tied to a specific revision. |
| B02 | Open. Python, Rust and the CI actions are pinned. The hosted runner images can change. |
| B03 | Outside scope for deterministic finite arithmetic. A repeated-output test can still detect drift in archive files. |
| B04 | Open pending reconciliation of every headline assertion with a status, method and evidence path in the claims ledger. |
| B05 | Open pending per-claim mutation or falsification checks. A finite witness exercises a stated finite calculation only. |
| B06 | Missing, changed and corrupted context inputs were tested. Open for the other documented input boundaries. |
| B07 | Open for the per-fix mapping in a release changelog. |
| B08 | Golden finite report reproduced locally; the workflow recomputes it and reports any Git diff. Hosted execution and release history remain open. |
| B09 | Open if machine-readable evidence is distributed. Its parser and acceptance/rejection conditions need review. |
| B10 | Open pending property coverage per module. Case counts belong to the individual property and its input domain. |
| B11 | The rational orthogonalization and fraction-free determinant implementations agree exhaustively on all 8,190 specified window words. The audit uses exhaustive enumeration on this bounded domain. |
| B12 | The Python orthogonal-projection computation and separate Rust Gram-minor oracle cross-check the window calculation. Separate algebraic proofs cover the outside-domain claims. |
| B13 | Six targeted mutations were rejected as recorded above. A full program-generated mutation population has not been evaluated. |
| B14 | Open for any computations needing metamorphic oracles. |
| B15 | Open for the application's file inputs under the build standard's fuzzing criterion. |
| B16 | Safe Rust was run under checked arithmetic in debug and optimized builds on the full fixed domain. ASan and UBSan were not run. |
| B17 | Local Ruff check for the context generator passed. Open for the full-project lint command, CI and report. |
| B18 | Open for strict checking of the project Python code. |
| B19 | Outside scope for single-process, sequential local verification logic. Running CI jobs on different machines does not share mutable state. |
| B20 | The replay compared exact rationals from two algorithms, tested lengths 1 and 12 and reproduced all shared fields under Windows and Linux. Two Rust optimization levels produced identical rows with overflow checks enabled. |
| B21 | The context generator's missing or stale output path was tested. Open for coverage of other external dependencies. |
| B22 | Upstream formal replay and new paper proofs have separate evidence levels. Open until every local formal claim has a checked statement and trust record. |
| B23 | Outside scope because the project defines no software coordination protocol. |
| B24 | Open for the connection between formalized critical components and the actual components being delivered. |
| B25 | Open for bounded model checking of the native Rust program. The Python/Rust value comparison verifies its bounded outputs only. |
| B26 | Outside scope because there is no speed or resource superiority claim. |
| B27 | Outside scope without a performance trend claim. |
| B28 | Outside scope for mathematical deductions and deterministic witnesses. |
| B29 | Outside scope without inferential comparisons on sampled data. |
| B30 | Outside scope without statistical effect-size claims. |
| B31 | Outside scope without a family of statistical hypothesis tests. |
| B32 | Outside scope for analytical derivations and exact finite checks. |
| B33 | Outside scope because no model is trained, selected or evaluated on a data split. |
| B34 | Outside scope because the delivered code does not call a generative model. |
| B35 | Open pending a dated project-level scan and finding disposition for a release. |
| B36 | Open for any verifier or replay that imports, compiles or interprets a downloaded proof. Pinning bytes and recording the trust boundary matter in that case. |
| B37 | Open pending freeze and verification of every distributed artifact. |
| B38 | Outside scope for an unpublished working draft. A published attestation requires a real release. |
| B39 | Input digests appear above. Open pending checks of all computational evidence files. |
| B40 | Open until the final evidence is bound to a particular repository revision and reproduction command. |
| B41 | Open until README limitations and changelog agree on the established and unresolved claims. |
| B42 | Open for explicit falsifiers and inspection instructions for every headline result. |
| B43 | Open until the *new lab's* documented reproduction has been completed by a second machine. |
| B44 | The report linked above supplies outside reproduction for the upstream target. The new lab needs its own outside reproduction. |
| B45 | Open. Internal adversarial review and an independent outside expert's review of the new manuscript carry different evidence. |

## Findings

| Class | Finding | Disposition |
|---|---|---|
| Conflict | One conversation note recommends signing commits. The later, authored build standard explicitly prohibits signing requirements. | The workflow uses read-only permissions and informational checks without a signing requirement. |
| Error | The source-note discussion of contrapositive disproof reverses the witness. | For an implication, a falsifying witness satisfies its hypothesis and falsifies its conclusion. The note supplies no evidence on the Banach-algebra conjecture. |
| Concern | A receipt can be taken as proving the working paper's entire prose or a global novelty claim. | Attach a scope and a source to each declaration, conditional proof, computation and priority statement. |
| Issue | The initial context-generator import block triggered Ruff I001. | Corrected in the working tree and retested. |
| Gap | This audit has no independent human review or reproduction of the new project. | Keep the local research draft's status explicit. |
| Gap | Three cycles of 1,000 full-repository hardening reviews require evidence for 3,000 separate comprehensive passes. | This report counts the specific reviews and executions it describes. It assigns no full-review credit for rerunning a finite case, checking a hash or listing an item. |
