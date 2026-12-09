# Research identity and release provenance

The project is published by the GitHub account 0thernes. Alexander Donahue supplied his ORCID as the project contact. The papers state the roles of the project director, the AI assistants and the authors of the original counterexample. A citation to an outside researcher or the use of their software does not confer a review credit. [Project contact](https://orcid.org/0009-0006-8168-9648) · [Contribution record](../LIMITATIONS.md)

## Archived v0.5.0

Software Heritage completed a full visit of the public Git origin on December 9, 2026 UTC. We followed the archived tag to its release object, its revision and the revision's directory. The tagged commit and tree match the Git checkout. The full set of identifiers and the Save Code Now request are in the release record. [Archive visit](https://archive.softwareheritage.org/api/1/origin/save/2743082/) · [Archived tag](https://archive.softwareheritage.org/swh:1:rel:f101b488f2366f024a1174c0e160fb1975a27281/) · [Machine-readable identifiers](../records/provenance-v0.5.0.json)

| Object | Identifier |
| --- | --- |
| Snapshot | `swh:1:snp:ed8ca87e17f62458bb282b224a496bd88667020b` |
| Revision | `swh:1:rev:258fe0491aa3a14389a3875763f17332bb1e88b8` |
| Directory | `swh:1:dir:8315888ef2ed807cae78e26ad25b0b88a2b7bddf` |
| SHA-256 of the tagged file inventory | `5ab9524d9f890a356a231aa09bebe34d84945b613b14e4c2fcf70720ffc500cf` |

The inventory identifies all other files in the tag by their byte lengths and SHA-256 digests. The four paper downloads match their tagged PDFs byte for byte. All four OpenTimestamps calendars returned pending attestations bound to that inventory. To check for later Bitcoin attestations, download both files into one directory and run the commands below with the official OpenTimestamps client. Preserve the original receipt before upgrading its copy. Each release has its own inventory. [Inventory](https://github.com/0thernes/dales-zelazko-spectral-lab/releases/download/v0.5.0/dales-zelazko-spectral-lab-v0.5.0-inventory.tsv) · [Detached receipt](https://github.com/0thernes/dales-zelazko-spectral-lab/releases/download/v0.5.0/dales-zelazko-spectral-lab-v0.5.0-inventory.tsv.ots) · [OpenTimestamps client](https://github.com/opentimestamps/opentimestamps-client)

~~~sh
ots info dales-zelazko-spectral-lab-v0.5.0-inventory.tsv.ots
ots upgrade dales-zelazko-spectral-lab-v0.5.0-inventory.tsv.ots
ots verify dales-zelazko-spectral-lab-v0.5.0-inventory.tsv.ots
~~~

## Formal statements and publication identifiers

As of December 8, 2026, Lean and Mathlib list v4.36.0 as their latest stable release. The historical literal disproof was checked in its original 4.33.1 environment. The replication guide lists the separately tested toolchain for each follow-up. HumanLean records and Palomar challenge contracts concern individual formal declarations. The published paper proofs have wider scope. Kim Morrison's public tooling and the ownership of the project forks are documented separately from the mathematical contribution roles. [Lean 4.36.0](https://github.com/leanprover/lean4/releases/tag/v4.36.0) · [Mathlib 4.36.0](https://github.com/leanprover-community/mathlib4/releases/tag/v4.36.0) · [Kim Morrison](https://kim-em.github.io/) · [0thernes HumanLean notices](https://github.com/0thernes/HumanLean/blob/9242c138ebd718d26f001d09cdc73a0bf00a4747/NOTICE) · [Palomar registration process](https://palomar-registry.org/how-to-submit)

Exact-repository queries to DataCite and Zenodo returned no record for v0.5.0 at review time. The package has no verified deposit DOI or Palomar registry entry as of that check. GitHub release publication, Palomar local contract checks, DOI registration and third-party review have separate records. [Zenodo software archiving](https://help.zenodo.org/docs/vcs/archive-software/vcs-upload/) · [Deposit scope](https://support.zenodo.org/help/en-gb/2-content/141-what-content-is-not-suitable-for-zenodo)
