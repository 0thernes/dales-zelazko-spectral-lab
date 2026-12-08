# Positive results for the exterior tower and for finite-codimension left ideals

This note studies the construction of faddat, OpenAI Astra, Gemini 4 Neon and the Hydrogen collaborators in their December 8, 2026 manuscript. Sections 1–3 use the graded spaces in its Definition 2.1 and §2.1. They require no radicality assertion about a completed algebra. Section 4 applies to arbitrary complex unital Banach algebras. The arguments are mathematical derivations. Priority and external peer review remain undetermined. [Submitted construction](https://github.com/lefttosolve2/open-math-agents/pull/227766)

## Contents

1. Exterior blocks that survive stabilization
2. Growth of the graded algebra
3. Nilpotence of polynomial matrices
4. A positive theorem on finite generation
5. Literature and scope

## 1. Exterior blocks that survive stabilization

Write $V=\mathbb C^2$, $L_0=1$, and $E_0=V$. At stage $j\ge1$, abbreviate $q=\dim E_{j-1}$, $L=L_{j-1}$, $r=8m_j$, $k=q^{4m_j}$, $B=rL$. Then $F=E_{j-1}^{\otimes r}$ has dimension $k^2$, $E_j=\bigwedge^k F\subset V^{\otimes L_j}$, $L_j=kB$, and $q_j=\dim E_j=\binom{k^2}{k}$. We use the antisymmetric tensor realization of the wedge. The stage windows $H_n^{[j]}$ are the spans of all length-$n$ slices of aligned tensor powers of $E_j$, with arbitrary contractions of the prefix and suffix. The stabilized fibers are $H_n=\bigcap_j H_n^{[j]}$. Let $P_n$ be the Hilbert orthogonal projection onto $H_n$. The graded algebra $R=\bigoplus_{n\ge0}H_n$ has multiplication $u v=P_{a+b}(u\otimes v)$ in degrees $a,b$. Equivalently it is the algebraic tensor algebra modulo its homogeneous ideal $\bigoplus_n H_n^\perp$. Set $R_+=\bigoplus_{n\ge1}H_n$.

**Aligned survival lemma.** For each $j\ge0$, $E_j\subset H_{L_j}$.

Choose a basis of the next packet space $F=E_j^{\otimes r_{j+1}}$. Given one basis vector $b$, complete it to $k_{j+1}$ distinct basis vectors. Contract all but the first packet of their alternating tensor against the corresponding dual basis tensors in fixed order. The resulting tensor is a nonzero scalar multiple of $b$. The span of these slices therefore contains $F$. Contracting its last $r_{j+1}-1$ factors spans $E_j$. All contractions may be taken on the suffix, after extending functionals linearly to the ambient spaces. Composing suffix contractions shows that $E_j$ is contained in the span of the aligned initial $L_j$ slices of every $E_i$ for $i\ge j$. Earlier stages contain it by the inclusion of each exterior block in a tensor power of the preceding stage. Intersecting all the window spaces proves the lemma.

## 2. Growth of the graded algebra

Let $G(n)=\sum_{i=0}^n\dim H_i$. This is the dimension of the span of words of length at most $n$ in the two generators, including the unit. Use natural logarithms except in $\log_2^* n$, the least number of base-two logarithms needed to reduce $n\ge1$ to at most one.

**Growth theorem.** As $n\to\infty$,

$$
\frac{\log G(n)}n\longrightarrow0,\qquad
\frac{\log G(n)}{n^\alpha}\longrightarrow\infty
\quad(0<\alpha<1).
$$

In particular $R$ has intermediate growth and infinite Gelfand–Kirillov dimension. The growth refers to the algebraic core with its two distinguished generators.

Put $h_j=(\log q_j)/L_j$. The elementary bounds $k^k\le\binom{k^2}k\le(ek)^k$ follow by multiplying $ (k^2-i)/(k-i)\ge k$ for $0\le i<k$ and using $k!\ge(k/e)^k$. Hence

$$
\tfrac12h_{j-1}\le h_j\le\tfrac12h_{j-1}+\frac1{8m_j L_{j-1}}.
$$

The error tends to zero and $0\le h_j\le\log 2$, so $h_j\to0$. For any fixed stage $j$, a length-$n$ slice has at most $L_j$ starting phases, fewer than $2L_j$ boundary letters outside its complete interior blocks, and at most $n/L_j$ complete $E_j$-blocks. Fixing the phase therefore bounds its span by $2^{2L_j}q_j^{n/L_j}$. It follows that

$$
G(n)\le(n+1)L_j2^{2L_j}\exp(nh_j).
$$

Taking the upper limit as $n\to\infty$, followed by $j\to\infty$, gives the first limit.

For $L_{j-1}\le n\le L_j$, decompose a length-$L_j$ tensor into $\lceil L_j/n\rceil$ consecutive pieces of lengths at most $n$. The subproduct inclusion $H_{a+b}\subset H_a\otimes H_b$ and §1 give

$$
q_j\le\dim H_{L_j}\le G(n)^{\lceil L_j/n\rceil},
\qquad
\log G(n)\ge\frac{nh_j}{2}\ge\frac{nh_{j-1}}4.
$$

Here $h_{j-1}\ge2^{-(j-1)}\log 2$. The stage rule includes $m_j\ge L_{j-1}$, hence $L_j\ge2^{L_{j-1}}$. Induction gives $j-1\le\log_2^* n$. Thus $\log G(n)\ge n(\log 2)/(4\cdot 2^{\log_2^* n})$. To see that the denominator is subpolynomial, note that $\log_2^* n\le 2+\lceil\log_2\log_2 n\rceil$ for sufficiently large $n$, by applying two logarithms first and using $\log_2^* x\le\lceil x\rceil$ for $x\ge1$. The second limit follows.

## 3. Nilpotence of polynomial matrices

**Stable nil theorem.** For every $d,M\ge1$ there exists $N(d,M)$ such that $P^{N(d,M)}=0$ whenever $P\in M_d(R_+)$ has entries supported in degrees $1,\ldots,M$. Thus every $M_d(R_+)$ is a nil algebra. The algebra $R_+$ itself contains nonzero products of every length because each $H_n\ne0$. This distinguishes an exponent for one matrix of bounded degree from a uniform nilpotency class for its entries under arbitrary products.

Lift each matrix entry to a positive-degree free polynomial on the two letters with coefficients in $\mathbb C$. Introduce a commuting marker $t$. Build a labeled finite directed graph with boundary states $1,\ldots,d$. For every ordered pair of boundary states $a,b$ and word $w$ of length between one and $M$, add a private path from $a$ to $b$ spelling $w$. Put $t$ times the coefficient of $w$ in entry $ab$ on the first edge, and weight one on the remaining edges. All internal states are private to their path. The state count is

$$
D=d+d^2\sum_{s=1}^M(s-1)2^s.
$$

For each letter $c$, let $T_c\in M_D(\mathbb C[t])$ be its weighted transition matrix, summing parallel edges. The $ab$ entry of $T_{c_1}\cdots T_{c_s}$ sums exactly the boundary-to-boundary paths spelling that word. Its $t^u$ coefficient is the word coefficient of the $ab$ entry of the free polynomial matrix power $P^u$. This follows by cutting each path at its visits to boundary states.

Choose a stage $j$ with $k_j>D^2$. Every window of length $s\ge2L_j$ contains a whole aligned $E_j$-block. For a packet $v\in V^{\otimes B_j}$ with word coordinates $v_w$, the operation $v\mapsto\sum_w v_w T_w$ is linear and lands in the $D^2$-dimensional space $M_D(\mathbb C(t))$ after scalar extension. With the outer letters and boundary matrix indices fixed, contraction on that full block against an alternating tensor of $k_j$ packets gives an alternating multilinear functional of their $k_j$ images. It vanishes since $k_j>D^2$. Arbitrary outer tensors and arbitrary prefix and suffix contractions preserve the identity by linearity. To use the Hilbert orthogonal complement, conjugate the coordinates of the test tensor. All $E_i$ are invariant under coordinate conjugation by induction from the real word basis and real alternating coefficients. The stage window space has the same invariance. Thus every $t^u$ coefficient of the length-$s$ output is orthogonal to $H_s^{[j]}$, hence to $H_s$.

In a power $P^{2L_j}$ every contributing output word has degree at least $2L_j$. The preceding coefficient identity annihilates every homogeneous component in the graded quotient. Take $N(d,M)=2L_j$. This proof uses no passage to a norm completion. It permits arbitrary complex coefficients in the matrix entries and repeated factors in every product.

## 4. A positive theorem on finite generation

**Finite-codimension division theorem.** Let $A$ be a complex unital Banach algebra, $D\subset A$ a finite-dimensional vector subspace, and $F=\{x_1,\ldots,x_m\}\subset A$ a nonempty finite set. Suppose $A=D+\sum_i A x_i$ algebraically. Let $C>0$ be a division constant such that every $a\in A$ admits

$$
a=d+\sum_i b_i x_i,\qquad \sum_i\|b_i\|\le C\|a\|,\quad d\in D.
$$

Such a $C$ exists by the open mapping theorem applied to $D\oplus_1 A^m\to A$. If $A$ is infinite-dimensional, then for every $n\ge1$

$$
C^n\max_{w\in F^n}\|w\|\ge1.
$$

Consequently $\rho(F)\ge1/C$, where $\rho(F)=\lim_n(\max_{w\in F^n}\|w\|)^{1/n}$.

Iterate the division formula on each $b_i$. After $n$ steps every $a$ equals an element of the finite-dimensional span $D_n=\mathrm{span}\{dw:d\in D,\,w\in\bigcup_{k<n}F^k\}$ plus a sum $\sum_{|w|=n} b_w w$, with total coefficient norm at most $C^n\|a\|$. If $D_n\ne A$, the quotient map $A\to A/D_n$ has operator norm one by the definition of the quotient norm. The remainder estimate forces that norm to be at most $C^n\max_{w\in F^n}\|w\|$. This proves the inequality; submultiplicativity gives existence of the joint-radius limit. If the inequality fails for some $n$, the same argument proves $A=D_n$ and $\dim A\le (\dim D)\sum_{i=0}^{n-1}m^i$.

**Positive local case.** If $A=\mathbb C1+J$, $J=\mathrm{Jac}(A)=\sum_i A x_i$, and $\rho(\{x_i\})=0$, then $A$ is finite-dimensional. This includes every singly generated such $J$, because radical elements are quasinilpotent. In the latter case $A\cong\mathbb C[t]/(t^s)$ for some $s\ge1$. Indeed, division gives $A=D_n$ for some $n$ with $D=\mathbb C1$, hence $A=\mathbb C[x]$. The minimal polynomial of $x$ can have only the root zero. This also gives examples of every finite dimension $s$.

**Positive finite-quotient case.** Suppose $A/J$ is finite-dimensional, every maximal left ideal of $A$ is algebraically finitely generated, and every finite subset of $J$ has joint spectral radius zero. Then $A$ is finite-dimensional. Here $J=\mathrm{Jac}(A)$.

View $A/J$ as a left $A$-module and choose a composition series, which exists because it is finite-dimensional. Each simple factor is an $A/M$ with $M$ maximal, hence finitely presented by the hypothesis on $M$. Extensions of finitely presented modules are finitely presented. Explicitly, for $0\to U\to W\to V\to0$, take generators of $U$ and lifts to $W$ of generators of $V$. Lift finitely many generating relations of $V$ to relations on this combined list by expressing their errors through $U$. Together with the finitely many generating relations of $U$, they generate all relations, by first eliminating coordinates from $V$. Thus $A/J$ is finitely presented. Its specific presentation $A\twoheadrightarrow A/J$ has finitely generated kernel. To see this directly, start with a finite presentation of $A/J$, adjoin the generator $1+J$ using its expression in the old generators, then eliminate the old generators using their expressions as multiples of $1+J$. Both operations add or remove finitely many relations, and the resulting relations on this single generator generate $J$. Choose the resulting finite generating set $F\subset J$ and a finite-dimensional complement $D$ to $J$. If $F$ is empty, $J=0$ already gives finite dimension. Otherwise the division theorem and $\rho(F)=0$ finish the proof.

The local candidate from the supplied manuscript has a positive joint radius for its own generating pair, as follows directly from the trace of $P_n$. The division theorem therefore gives a compatible restricted result. It supplies no affirmative resolution of the unrestricted conjecture.

## 5. Literature and scope

- Dales and Żelazko give the original conjecture and discuss classes of Banach algebras where algebraic generation forces finite dimension. [Studia Mathematica 212 (2012), 173–193](https://doi.org/10.4064/sm212-2-5)
- Shul'man explicitly asks whether every radical Banach algebra is finitely quasinilpotent in Question 15. His paper also records the positive compact-operator case. [Question 15, p. 324](https://bibliotekanauki.pl/articles/1360881.pdf#page=12)
- Gerhold and Skeide identify dimension sequences of discrete subproduct systems with cardinality sequences of factorial word languages. Our growth result evaluates the particular binomial recurrence of the supplied exterior tower. [Subproduct systems and Cartesian systems](https://arxiv.org/abs/1402.0198)
- Lenagan, Smoktunowicz and Young construct infinite-dimensional nil algebras with finite Gelfand–Kirillov dimension over countable fields. Prior work establishes much of the landscape of nil-algebra growth. Intermediate growth and infinite-dimensional affine nil algebras are established phenomena. [Nil algebras with restricted growth](https://doi.org/10.1017/S0013091510001100)
- Greenfeld treats growth realization for nil algebras and records the role of stably nil algebras in matrix wreath products. A more recent public repository of Dongzhe Zheng describes absolute stable nilness and automata for a different graded construction. We have not replayed its formal verification. [The Quantitative Kurosh Problem](https://doi.org/10.1017/fms.2025.1) · [Zheng's source repository](https://github.com/DongzheZheng/Kurosh-Problem-at-GK-Dimension-Two)
- Peters and Wogen prove topological nilpotence for a commutative radical Banach algebra finitely generated as an ideal in its unitization (Proposition 2.1). This supplies a historical special case for the combination of generation and spectral decay. [Commutative Radical Operator Algebras](https://jot.theta.ro/jot/archive/1999-042-002/1999-042-002-009.pdf#page=6)
- Shulman and Turovskii develop finite and compact joint quasinilpotence in Banach algebras. The division estimate above uses finite generation together with a bound on the coefficients from open mapping. A targeted search for this formulation did not establish priority. [Topological radicals, I](https://arxiv.org/abs/1208.4573)

The growth and stable nil proofs classify the specific algebraic construction conditional only on its definitions. No formalization of these two proofs or outside-person replication is claimed here. The literature checks establish relevant antecedents and cannot exclude an equivalent earlier argument.
