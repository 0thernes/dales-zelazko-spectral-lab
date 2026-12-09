# Verification and hardening record

## Contents

1. [Scope and counting](#scope-and-counting)
2. [Recorded checks](#recorded-checks)
3. [Findings](#findings)
4. [File, line and checksum index](file-index.tsv)
5. [Coverage of the owner’s standard](standard-index.tsv)
6. [Numbered whole-package reviews and fixes](reviews/README.md)

## Scope and counting

Request received December 8, 2026. The requested threshold is three cycles of 1,000 full-project hardening reviews. This package records individual investigations and executed tests by scope. A check of a source digest, one degree in an exhaustive enumeration, and one row in a checklist each answer different questions. A claim of completion for a full review requires its own revision, index, lens, findings, and evidence. The records here do not establish 3,000 comprehensive reviews. The review protocol in the supplied research playbook uses separate sessions and distinguishes outside reproduction from in-team work.

## Recorded checks

| ID | Material and method | Outcome |
| --- | --- | --- |
| R01 | Compared four canonical SSD guides to the four referenced copies under Downloads with SHA-256. Inspected both conversation notes. | All four hashes matched. The source audit lists each digest. [Source audit](../prior/audit/standards.md) |
| R02 | Queried repositories visible under the 0thernes GitHub account by name and searched for `dales-zelazko user:0thernes`. Inspected the existing Z-drive lab and SSD replay directory. | Name searches returned no matching repository. The local lab contained a previously derived exact radius, proof code, tests, and a prior manuscript audit. The SSD replay folder contained the upstream proof and statement. A name search cannot exclude results under unrelated titles. |
| R03 | Copied 30 files into the frozen reference directory. Read each source twice on capture, hashed its bytes, then checked every copied path and digest against the resulting manifest. | All 30 matched. The evolving top-level replay log was excluded. [Manifest](prior.sha256) |
| R04 | Ran the snapshot command from outside a temporary project directory containing brackets in its path. Introduced exactly one changed file, one missing file and one extra file in separate trials. Restored the reference bytes. | Baseline and restoration returned 0. All three changed states returned 1, naming the offending path. |
| R05 | CPython 3.12.10, Windows AMD64. Ran the three frozen `unittest` tests, `prior/tools/tensor_check.py` and the radius certificate. | Three tests passed. The exact rotated-basis check tested 5,460 complex coefficient pairs, with ranks 2, 3, 5, 8, 13, 21. With first multiplier 128, the scaled residual interval numerators were 12297829382473034410 and 12297829382473034411 over 2^64. |
| R06 | Executed `prior/tools/verify.py --rust` into a temp file under CPython 3.12.10 and rustc 1.94.1 (Windows). | The window tests agreed on all 8,190 binary words in lengths 1–12. The output matched the frozen report byte for byte. SHA-256 `39bf08cc548fede759c0163607b06411980177e7654f754cf8bcade8a3497d62`. [Output](../prior/evidence/finite-models.json) |
| R07 | Validated the new CITATION.cff against the upstream CFF v1.2.0 JSON Schema and parsed the workflow as YAML. | Schema passed. The workflow specifies read-only repository access, push/manual triggers and 40-character action references. The workflow has not been executed by GitHub in this local package. |
| R08 | Ran Ruff on the new task runner and exercised the corrected script against the frozen data. | The initial run found two style issues. After sorting imports and making subprocess failure handling explicit, Ruff and the source snapshot check passed. |
| R09 | Inspected all 90 applicability statements in the owner's build standard against this project's purpose and evidence. | The table distinguishes recorded checks, pending conditions and irrelevant features. It constitutes a standards review, not 90 full-project reviews. [Dispositions](standard-index.tsv) |
| R10 | Ran the current task-runner verification in CPython 3.12.10, checked its parsed JSON against the saved evidence, and executed cffconvert 2.0.0 from an isolated environment. Compared CITATION.cff and VERSION. | The exact report reproduced. The 2,046 Walsh sign words span lengths 1–10; the cutoff checks used five finite exterior models. cffconvert validation passed and both version values are 0.1.0. [Finite results](finite-checks.json) |
| R11 | Inspected the typeset document with independent PDF parsers for page count, embedded fonts and glyph extents. Queried Git remotes for the workflow action tag identities. | On the 10-page PDF with SHA-256 d7b3ff8d94157b25dc0a1aaca1a5adfae592fa67f822359edf97ea31e4d23a1d, all nondegenerate glyph boxes lay within the page and all 24 fonts were embedded. The action SHAs matched their declared releases. Subsequent PDF revisions require a new inspection. |
| R12 | Compared the earlier frozen paper against the digest credited in the new radius derivation. | They are successive versions of the earlier lab. Preserved the credited later source separately and recorded both SHA-256 values in the source notice. [Source notice](../NOTICE.md) |
| R13 | Ran both README commands and regenerated the agent context from a separate temporary copy with brackets in its path, with its parent as the current directory. Resolved all relative file links in the top-level, records and docs Markdown. | Both commands succeeded, parsed finite JSON matched, context was byte-identical, and 58 relative file references resolved at this revision. This is a same-machine reproduction. |
| R14 | Built every single-stage binary wedge of 4 distinct 3-bit packets, contracted against every coordinate context at each of 12 phases, and retained signed basis rows. Independently reconstructed every selected basis row from its recorded labels and context. | At n=10 all 1,024 coordinate rows occur. At n=11 the 8,740 spanning rows obey 100 disjoint integer weight-class sum constraints. The checker selected 1,948 two-term rows forming one tree per class. Telescoping and leaf deletion establish the integral lattice and rank over every field. Two hash seeds reproduced both certificates; a corrupted support was rejected. [Exact report](first-rank.json) · [Checker](../tools/first_rank.py) |
| R15 | Reviewed the 74 working files present at the publication-content check, including text and metadata from both PDFs; excluded Git internals and caches. Checked for common provider tokens, private keys, authorization headers, credential-bearing URLs, personal email patterns, owner home paths, private conversation links and credential filenames. Inspected source bylines and license scope. | No listed pattern matched. The PDFs had creation date, creator and producer metadata. The private manuscript and conversation transcripts are outside the publication files. The source manuscript, prior 0thernes work and later follow-up have distinct notices. This is a targeted scan with the stated coverage. |

## Inventory coverage

Run `python task.py inventory` after all working files and evidence logs are final. The table records relative path, bytes, logical text lines (Unicode splitlines), and SHA-256. Binary entries are labeled. For a reproducible self-reference boundary it excludes the table itself and the optional release manifest MANIFEST.sha256. It also excludes Git internals and transient dependency/interpreter caches. A row identifies bytes inspected by this index. A complete semantic review of a file requires separate evidence.

## Findings

| Class | Finding | Disposition |
| --- | --- | --- |
| Error | The supplied Corollary 1.2's Hilbert-fiber reading identifies the wrong unit radius and would require an unsupported free-word lifting statement. | The earlier lab computed the norm-dependent answer. The present analysis credits its result. [Referee report](../prior/audit/referee.md) |
| Conflict | The provenance conversation recommends commit signing, while the later authored standard specifies unsigned direct-main operation with informational CI. | The local draft follows the authored repository standard. |
| Issue | Two style findings in the task runner made import order and subprocess failure handling less explicit. | Fixed, linted and replayed. |
| Hole | A single checksum over existing manifest lines would miss an additional unlisted file. | The snapshot checker compares both path sets. A temporary extra-file test exercised this case. |
| Concern | Readers might count a failed inherited module replay, a successful scalar Lean result, or the upstream disproof toward formal verification of a follow-up spectral theorem. | The claims ledger records the scope of each. [Claims](../CLAIMS.md) |
| Gap | Independent human review of the new spectral and nilpotence theorems, full-project 3,000-pass evidence, and a deposit carrying a DOI remain open. | Preserve the working-draft status and the replayable evidence already obtained. |
| Error | The v0.6.0 working tree named a second Lean receipt that had not been recorded and kept two receipt lookups from the earlier table layout, so the documented entry point failed. | The receipt was recorded from a Lean 4.36.0 kernel replay of the same source, the two lookups were updated, and a test rejects either version's receipt in place of the other's. [Receipts](recovery-cutoffs-4.36.0-lean.log) |

The final cross-domain reviews, corrected publication issues and native Eshkol check are recorded in the [release review](release-review.md). The staging check found that a nested Git attributes file would normalize two archived inputs. Archiving that instructions file under an inert name preserved its bytes and prevented the normalization.
