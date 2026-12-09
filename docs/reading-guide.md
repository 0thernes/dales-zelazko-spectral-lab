# Reading the construction

| Term | Meaning here |
| --- | --- |
| Algebraic generation of a left ideal | Every member is an actual finite sum of left multiples of the listed generators. |
| Hilbert-fiber projection | Orthogonal projection from the finite binary word space onto its stabilized subspace in one fixed degree. |
| Joint spectral radius | Limit of the largest norm of a length-`n` generator product raised to the power `1/n`. Submultiplicativity gives the limit. |
| Banach projective tensor norm | Infimum of the sums of products of factor norms over decompositions of a tensor into simple tensors. Completion uses this norm. |
| Nilpotence index | Least positive power which is zero. Exactness requires proof that the preceding power survives. |
| Representation of the coefficient algebra | A unital *-homomorphism into complex matrices. Applying it on the first factor sends the pencil to an element of the matrix algebra tensored with the original Banach algebra. |
| Representation of the completed tensor algebra | A unital complex algebra homomorphism into matrices. Its dimension bounds the nilpotence index of the image of T. The continuous finite-dimensional representations separate the algebra. |
| Quasinilpotence | An element has spectral radius zero. It can have nonzero powers in every degree. |

The manuscript supplies the graded tower and its completion. The follow-up paper first uses survival and exclusion of finite words to bound or compute spectral and algebraic quantities. Its representation-theoretic argument evaluates a tensor built from the generators in the lamplighter coefficient algebra. The finite program checks boundary cases at computationally accessible sizes. The unrestricted degree argument belongs in the paper.

## Archived navigation

The research-index link in the frozen `prior/llms.txt` refers to the earlier checkout's README. Use the current [research index](../README.md) or the archived [manuscript audit](../prior/audit/referee.md) in this package.

## Relations between generators

Read the relation-module paper for the distinction between two generators of the maximal ideal and the relations needed to present that ideal. At the algebraic graded level, a new relation in degree $n$ survives after quotienting by the left and right letter multiples of earlier relations. In the Banach module, infinite summable coefficient sequences give rise to continuum many linearly independent vectors in the relation quotient over the complex numbers. The algebraic Tor calculation uses $K/JK$. The weighted sequence space is identified with $K/\overline{JK}$. [Relation-module paper](../paper/coherence.pdf) · [Worked finite model](../tools/coarse_windows.py)

## Relations between relations

Read the higher-syzygies paper for the next layer. The first syzygies between the defining relations occur in internal degree $4B$ and form a space of dimension $5^B$, where $B$ is the first packet width. Detected bar cycles give classes in every homological degree. The exact checker compares globally periodic tensors with those that match only at block boundaries. The Zig program counts the orbits of the overlapping relation windows. These are paper proofs with finite controls. [Higher-syzygies paper](../paper/higher-syzygies.pdf) · [Bar checks](../tools/higher_bar.py)
