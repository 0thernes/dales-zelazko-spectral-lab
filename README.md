# Spectral tests for the Dales–Żelazko exterior tower

This 0thernes research package studies finite-dimensional tests for an infinite-dimensional complex Banach algebra. Its starting point is the exterior-tower counterexample submitted by faddat, OpenAI Astra, Gemini 4 Neon and the Hydrogen collaborators. The follow-up proves results about that tower, its graded word spaces, and a related class of algebras for which the positive Dales–Żelazko implication holds. [Working paper](paper/main.pdf) · [Original submission](https://github.com/lefttosolve2/open-math-agents/pull/227766)

**Two generators and continuum many relations.** The unique maximal ideal of the submitted algebra needs just two generators on either side. The module of relations between them needs as many algebraic generators as there are real numbers. New homogeneous relations occur in unbounded degrees, and a quotient of the completed relation module retains an independent family of continuum size. In every matrix algebra over this example, each maximal left ideal still needs exactly two generators. Every finite choice of generators has a relation module requiring continuum many generators. The same holds on the right. In the original graded tower the proof locates a narrow band containing a new relation at each stage. The numbers of new relations in individual degrees have subexponential upper growth, yet along a subsequence they exceed $2^{n^\alpha}$ for every fixed $0<\alpha<1$. [Working paper](paper/coherence.pdf) · [Proof source](paper/coherence.tex)

**Relations in every homological degree.** The residue field of the submitted Banach algebra has infinite projective dimension on either side. For the graded algebra, the first relations between its defining relations occur in internal degree $4B$, where their dimension is exactly $5^B$. The paper constructs classes that survive completion, with exponentially growing dimension as the homological degree increases. At the same third homological degree, growth as a function of word length is subexponential. [Higher syzygies](paper/higher-syzygies.pdf) · [Exact bar-complex checks](tools/higher_bar.py) · [Zig orbit census](native/third_overlap.zig)

**A disk with nilpotent matrix images.** For the binary lamplighter coefficient algebra, a tensor T has spectrum a closed disk of radius √2 ρ > 1. Every unital complex algebra homomorphism into d × d matrices sends T to a matrix whose dth power vanishes. Continuous finite-dimensional representations separate the entire completed tensor algebra. The paper exhibits periodic coefficient representations whose tensor-valued inverse norms grow at least exponentially with the period at each fixed point of the punctured open disk. For the submitted weight the inverse norms also diverge on the circle and are bounded uniformly in matrix size at each fixed point outside the closed disk. [Spectrum](paper/lamplighter.tex) · [Representations](paper/representations.tex)

**A positive theorem.** Suppose A is infinite-dimensional and B is a closed complex subalgebra with the same identity. Assume right multiplication by each commutator in B is compact on A. If all character fibers A/(A ker χ) have finite complex dimension, some maximal left ideal of A fails finite generation. When r elements generate A as a right B-module the proof produces such an ideal with codimension at most r. Commutative B automatically satisfy the compactness hypothesis. [Character-fiber theorem](paper/nilpotence.tex)

**The first relations.** For first-stage packet width B, the binary words through length 4B−2 are linearly independent. At the first relation degree 4B−1, the relation space has dimension 4·5^(B−1) and consists of tensors symmetric within each site residue class. For B=3, a finite-stage model has rank 1,948 in dimension 2,048. All 1,948 signed basis witnesses can be reconstructed from their packet labels and exterior bits. [Paper proof](paper/radius.tex) · [Integer witnesses](records/first-rank.json)

The codimension bound improves from $r$ to $\lfloor\sqrt r\rfloor$ when the coefficient algebra is central. Both bounds are best possible. The same algebra of continuous matrix-valued functions attains them by taking the diagonal functions or scalar functions as coefficients. The algebraic finite-codimension implication in the positive theorem has also been checked by the Lean kernel over an arbitrary field. [Sharp bounds and examples](paper/bounds.tex) · [Formal theorem](lean/FiniteCodimension.lean) · [Kernel replay](records/finite-codimension-lean.log)

**Ordinary matrices detect the disk.** The same tensor maps to nilpotent Euclidean matrices whose resolvent norms grow faster than every fixed power of their matrix dimension at each nonzero point inside the disk. Their Hilbert direct sum has the entire disk as Fredholm essential spectrum. At tolerances decaying like $e^{-\alpha n}$ with fixed positive $\alpha$, their pseudospectra converge to the disk of radius $R e^{-\alpha}$. For the unweighted truncation through degree 4,094, an exact reduction to a shift chain lets the verifier certify a squared resolvent norm at one to within one unit, between $2^{4096}-8188.5$ and $2^{4096}-8187.5$. [Euclidean representations](paper/representations.tex) · [Limit and free-prefix calculation](paper/matrix-limit.tex) · [Directed-rounding certificate](tools/verify_4094.py)

The real-field extension gives sharp bounds of $2r$ over a commutative coefficient algebra and $2\lfloor\sqrt r\rfloor$ over a central one. Every finite weighted matrix above has an exactly disk-shaped pseudospectrum. A second-moment calculation for the **unweighted** free prefix locates its squared resolvent norm $L$ just below an integer: $0<2^{4096}-8188-L<2^{-4066}$. [Real theorem](paper/real.tex) · [Rounding proof](paper/rounding.tex) · [Lean scope](lean/FreeChainMoment.lean)

The [companion paper](paper/secular-series.pdf) resolves two further corrections at degree 4,094 and proves that rounding recovers them exactly from degrees 13 and 21 onward, respectively. An [integer verifier](tools/secular_certificate.py) brackets the squared norm in an interval of width $2^{-8192}$. The same boundary equation gives the [first finite-size correction to the open Ising gap](docs/ising-gap.md), including the factor of system size in the relative error at fixed transverse field.

**A finite-size ordering of the open Ising gap.** Vary the field with chain length to keep the coordinate $a=(2N+1)(1-g)/(1+g)$ fixed. The normalized gap increases strictly toward the known continuum curve at every admissible size, with equality at every size when $a=1$. All sizes share a tangent there, and their curvatures can be computed exactly. At this threshold a single explicit operator pairs the entire spin spectrum at separation $2/(N+1)$. The finite checks include a Rust calculation in the full spin space and a separate rational matrix calculation. [Crossover and spectral-pairing paper](paper/critical-gap.pdf) · [Finite and continuum curves](docs/critical-gap.png) · [Exact gap checker](tools/critical_gap.py) · [Full spin Hamiltonian](native/spin-gap/src/main.rs)

## Contents

| Read or run | Purpose |
| --- | --- |
| [Two generators and continuum many relations](paper/coherence.pdf) | Failure of finite presentation in the submitted algebra and all its matrix amplifications |
| [Higher syzygies](paper/higher-syzygies.pdf) | The first third Betti number, detected classes in every homological degree, and infinite projective dimension |
| [Paper](paper/main.pdf) · [LaTeX](paper/main.tex) | Lamplighter tensor spectrum, nilpotence tests and precise hypotheses |
| [Referee report on the supplied manuscript](prior/audit/referee.md) | Page-by-page audit, correction to the claim about a free-word lift, and evidence for the submitted disproof |
| [Earlier radius analysis](prior/paper/tower.pdf) · [source](prior/paper/tower.tex) | Previous derivation of the coordinate quotient radii for the same construction |
| [Later same-day antecedent](records/concurrent-tower.tex) | Updated version of the earlier paper including support entropy and positive moments |
| [Positive finite-generation theorem](prior/research/positive.md) | A quantitative additional condition sufficient to force finite dimension |
| [Reading guide](docs/reading-guide.md) | Which norm, ideal, and representation each proof uses |
| [Current check](tools/check.py) · [replication instructions](REPLICATION.md) | Run the exact calculations and verify the reference snapshot |
| [Claims ledger](CLAIMS.md) · [limitations and roles](LIMITATIONS.md) | Evidence levels, falsifiers, research credit, review and priority status |
| [Release review](records/release-review.md) · [Hardening record](records/HARDENING.md) · [file index](records/file-index.tsv) · [source manifest](records/prior.sha256) | Recorded inspections, failures and exact files preserved from the earlier lab |
| [Release provenance](docs/provenance.md) | Software Heritage custody, OpenTimestamps receipt, project ORCID and DOI status |
| [Source notices](NOTICE.md) · [licenses](LICENSE) · [changelog](CHANGELOG.md) | Attribution, reuse terms and draft history |

## Quickstart

Use CPython 3.12.10 and Git from the project root. The snapshot command also works in an unpacked source archive without Git. The first command checks every file in the frozen reference snapshot. The second runs the current exact finite calculations. Both return a nonzero exit status on detection of a mismatch.

```sh
python task.py snapshot
python task.py check
```

For a reader coming from the conjecture, the significant distinction is between algebraic generation of a left ideal and absolute summability of coefficients in a free-word expansion. The latter would require a stronger surjectivity statement. The quantitative correction depends on which norm is used in each homogeneous fiber.

This is a research working paper. The ledger records the status of the paper proofs, upstream formal evidence and exact finite checks. External specialist review of the follow-up results is outstanding.

## Verify the v0.6.0 prerelease

On 20 December 2026, all 5 PDFs from the [GitHub prerelease](https://github.com/0thernes/dales-zelazko-spectral-lab/releases/tag/v0.6.0) matched the corresponding files at [the tagged commit](https://github.com/0thernes/dales-zelazko-spectral-lab/tree/e9c3c38e861718c1fa22f4007ef301a4164e37d5) byte for byte. The published inventory also matched the tagged table. It covers the sizes and SHA-256 digests of 161 files and omits itself.

From a trusted checkout containing the [verification script](tools/verify_v0_6_0.py), use Git, the GitHub CLI and Python 3.12. Choose a new download directory. A full clone normally includes the tag. If it is missing, fetch it with `git fetch origin tag v0.6.0`.

~~~sh
gh release download v0.6.0 --repo 0thernes/dales-zelazko-spectral-lab --dir release-v0.6.0
python -I -B tools/verify_v0_6_0.py release-v0.6.0
~~~

The script checks the tag target and every asset digest before comparing file contents in memory. It reports missing or altered files. The comparison covers this edition only. It does not rebuild papers, check formal proofs or establish independent review.
