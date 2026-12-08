# Referee report on *A Counterexample to the Dales–Żelazko Conjecture*

**Manuscript.** Eight-page PDF dated December 8, 2026, by faddat, OpenAI Astra, Gemini 4 Neon and Hydrogen Collaborators. The supplied bytes have SHA-256 `df817faf1a5d0d5c7c85630084d50f70d33199c4868fbf994416f5d5816e0c7d`.

**Conclusion.** The evidence supports the counterexample to the general conjecture. A separate assertion about the generators' joint spectral radius on p. 2 fails in the Hilbert quotient norm defined on p. 4. The claimed surjection in the same paragraph actually has proper dense range. Replacing that argument with the trace calculation below preserves the positive joint spectral radius and the resulting negative answer to finite quasinilpotence. The original tower, radicality argument and formal disproof belong to the credited collaboration. The norm correction and tensor-spectrum calculation below are deductions in this review. Their historical priority has not been established.

## Contents

1. [Evidence for the main theorem](#evidence-for-the-main-theorem)
2. [Page-by-page review](#page-by-page-review)
3. [Correction to Corollary 1.2](#correction-to-corollary-12)
4. [Tensor spectral consequence](#tensor-spectral-consequence)
5. [Attribution and bibliographic repairs](#attribution-and-bibliographic-repairs)

## Evidence for the main theorem

The conjecture quantifies over unital complex Banach algebras and **all algebraic maximal proper left ideals**. The Lean target uses a possibly noncommutative normed ring, an algebra over the complex numbers, completeness, left ideals and algebraic finite generation. One particular infinite-dimensional algebra with the specified property suffices to refute it. [Original conjecture](https://doi.org/10.4064/sm212-2-5) · [catalogued Lean statement](https://lefttosolve.com/p/dales-zelazko-conjecture)

The submitted Lean file at commit `a358092faa634f786353a2ae8cd056f1d0bd0394` was independently downloaded for source inspection. Its 408,470 bytes give SHA-256 `9a4834d84035cb00e18e35f12781f89c625d6307db653dfd985d4901d33c99dd`. The last declaration at line 8182 negates the imported target and applies the reduction at line 3312 to the constructed algebra and line 8102's power estimate. Inspection confirms that its word spaces are Euclidean and its positive-degree norm is a weighted sum of Hilbert norms. [Pinned proof](https://github.com/faddat/open-math-agents/blob/a358092faa634f786353a2ae8cd056f1d0bd0394/proofs/dales-zelazko-conjecture.lean)

At the status check on December 8, the receipt identified the same bytes and displayed `queued`, the parent submission displayed `live` and one accepted file, and the pull request was open. These are distinct service fields. Maintainers had not merged the PR at that check. Contributor gwr0-0 publicly reports independently running the checker against the upstream statement, reproducing its accepted disproof verdict and the axiom set `propext, Classical.choice, Quot.sound`. Other replay reports on the PR were posted under the submitter's handle. The source inspection in this report is separate from those kernel runs. The theorem checked by those runs is the negation of the general conjecture. It has no numerical joint-radius clause. [Receipt](https://lefttosolve.com/r/65731) · [submission](https://lefttosolve.com/api/submissions/04f1cdb91aa7dff0e284cf96) · [independent replay report](https://github.com/lefttosolve2/open-math-agents/pull/227766#issuecomment-7530004260)

## Page-by-page review

| Pages | Claim and dependency | Assessment |
|---|---|---|
| 1–2 | Abstract, Theorem 1.1 and choice of conjecture | The infinite-dimensional local algebra genuinely addresses algebraic maximal left ideals. The prose also asserts right generation and the spectral corollary. The final Lean declaration alone does not assert those extra conclusions. |
| 2 | Corollary 1.2 and exact-radius parenthesis | Error in the proof of surjectivity and in the value one for the unweighted Hilbert-fiber norm. The trace estimate below proves the corollary's positive lower bound. |
| 3 | Definition 2.1 and Lemma 2.2 | Windows contract all exterior coordinates. Write \(q=\dim E_{j-1}\), \(m=m_j\), \(k=q^{4m}\). The packet dimension is \(k^2\). Hence the exterior dimension is \(\binom{k^2}{k}\ge2\). The polynomial factor in the bound for \(D_j^2\) is absorbed using \(m\ge L^6 2^{4L}(j+1)^3\) and \((m+1)^4\le2^m\) for integers \(m\ge17\). The last inequality holds at 17 and the ratio \(((m+2)/(m+1))^4\) stays below 2 thereafter. |
| 4 | Lemma 2.3 | A nonzero aligned tensor gives a nonzero coordinate slice at each window length. Each fixed-degree descending chain stabilizes by finite dimension. To justify the tensor inclusion, every left and right partial contraction of the full window belongs to the shorter window spaces. Intersecting \(H_m^{[j]}\otimes V_n\) and \(V_m\otimes H_n^{[j]}\) gives \(H_m^{[j]}\otimes H_n^{[j]}\). Stabilizing the degrees proves the claim. |
| 4 | Lemma 2.4 and quotient multiplication | Each phase contributes at most two cropped edge blocks and \(\lfloor l/L\rfloor\) intact blocks. The tensor inclusion makes the orthogonal complements a homogeneous two-sided ideal. Consequently repeated products project a concatenation exactly once in its final degree. |
| 4–5 | Lemma 3.1 and Proposition 3.2 | Positive decreasing slopes give monotonicity and subadditivity, with vanishing Cesàro average. Splitting a homogeneous vector at its last letter gives two coefficients in \(H_{l-1}\) whose individual norms are at most its norm. The monotone weight makes both coefficient sequences summable. This proves algebraic left generation in the completed algebra. Splitting at the first letter proves right generation. Nonzero fibers at distinct degrees are linearly independent. |
| 5 | Lemma 3.3 | If \(a\) has positive degree and \(\|a^n\|<1\) for some \(n\), the Neumann series converges by grouping powers in blocks of length \(n\). For any \(\lambda\ne0\) apply the premise to \(\lambda^{-1}a\) to invert \(\lambda1+a\). Thus each element outside the augmentation ideal is invertible. The quotient is \(\mathbb C\), giving uniqueness of the maximal left and right ideal. |
| 5 | Definition 4.1 and Lemma 4.2 | Left coordinate contraction preserves each truncated state space. Each insertion of the rank-one reset operator corresponds to one cut in a parsing of a gap. The initial degree-zero component of the input is zero, excluding an initial empty piece. An empty gap contributes the scalar 1 separately. Nonempty packet substrings inside a gap factor through the same finite-dimensional endomorphism space. |
| 5–6 | Lemma 4.3 | After freezing the long placement, all good slots factor through a common linear map to \(\mathrm{End}(S_j)\), including slots in the same gap. Multilinearity with alternating symmetrization in more than \((\dim S_j)^2\) good slots forces zero. A window inside a longer test tensor requires contracting the exterior prefix and suffix as in Definition 2.1. Extend the complex-linear test functional to the coefficient field after fixing its conjugated test coefficients. |
| 6 | Proposition 4.4 | A contaminated packet **containing a short letter** also contains an endpoint of a long factor. A packet completely inside a long factor need not contain an endpoint. The first formulation is sufficient for the counting inequality. Across complete blocks meeting a short letter, one long factor contributes at most its length and at most \(2L_j\). The disjoint partial end blocks cost at most \(2L_j\) altogether. |
| 6 | Theorem 4.5 | At fixed output length there are finitely many additive statistic vectors, so a single integer base avoids carries in every relevant component. Upon freezing long positions and lengths, their exponent shift is constant. Insert their weights too, or subtract this constant before coefficient extraction. The cancellation applies to the **sum in a bucket**. It does not assert that each projected word in that bucket vanishes. |
| 6–7 | Lemmas 5.1–5.2 and conclusion | \(D_j^2 S_j/k_j\le n/6\) and \(2L_j\le n/6\) force at least \(n/(5B_j)\) long factors if the necessary inequality holds. Each costs at least \(B_j/(16j)\) on the disjoint slope interval for that scale. The resulting harmonic sum exceeds \(Cn\) with the printed choice of band. Clipping each length decreases the concavity-loss functional coordinatewise. With the band fixed before \(n\to\infty\), \(g(nT)/n\to0\). Absolute summability bounds the remaining terms, giving zero spectral radius for every positive-degree series. |
| 7–8 | Formal correspondence and references | The monolithic file formalizes the main negative result. For instance line 6300 uses the harmonic-band constant 192 and its own shifted indices, while the PDF uses 90. Both suffice by divergence. Finite left generation is explicit at line 3177 using an orthonormal basis of \(H_1\). Neither this declaration nor the final target asserts both-sided generation with two named elements, a numerical joint radius, or a statement of publication priority. |

## Correction to Corollary 1.2

Let \(V=\mathbb C^2\) with orthonormal binary letter basis, \(P_n\) the Hilbert orthogonal projection onto the stabilized fiber \(H_n\), and \(d_n=\dim H_n\ge1\). A length-\(n\) product of the two generators is \(P_ne_w\) in its fiber. Put \(b_n=\max_{|w|=n}\|P_ne_w\|_2\). Contractive multiplication gives \(b_{n+m}\le b_n b_m\). The weighted maximum is \(e^{g(n)}b_n\), so the weighted and unweighted Hilbert norms have the same joint radius \(\rho=\lim b_n^{1/n}\).

**Lower bound.** Projection and trace give

\[
\sum_{|w|=n}\|P_ne_w\|_2^2=\operatorname{tr}P_n=d_n.
\]

There are \(2^n\) terms, so \(b_n\ge\sqrt{d_n/2^n}\) and \(\rho\ge2^{-1/2}>0\).

**Strict upper bound.** Let \(L=L_1=kB\) be the length of the first exterior block, where \(k\ge2\), and \(N=2L-1\). Every window of length \(N\) in any aligned power contains a complete block. Set \(u=e_0+e_1\). On a complete block the tensor \(u^{\otimes L}=(u^{\otimes B})^{\otimes k}\) is symmetric under exchange of two packets. Every first-stage block tensor is antisymmetric under that exchange. Pairing any window slice with \(u^{\otimes N}\) therefore gives zero, regardless of the prefix and suffix used to take the slice. In particular \(u^{\otimes N}\perp H_N\).

Every coordinate word \(e_w\) has inner product 1 with \(u^{\otimes N}\), whose squared norm is \(2^N\). Orthogonal projection then gives \(b_N^2\le1-2^{-N}\). By submultiplicativity,

\[
\boxed{\quad 2^{-1/2}\le\rho\le(1-2^{-N})^{1/(2N)}<1.\quad}
\]

One can sharpen the one-degree bound. The argument applies to every \(v^{\otimes N}\) and these tensors span the symmetric subspace by polarization. Projection of \(e_w\) onto that subspace has squared norm \(1/\binom{N}{h}\), where \(h\) is its number of ones. This replaces \(2^{-N}\) in the uniform bound by \(1/\binom{N}{\lfloor N/2\rfloor}\). All inequalities are symbolic for the actual stage parameters.

**The evaluation map.** Fix \(\rho<c<1\). For large degrees all weighted word norms are bounded by \(c^n\). Therefore evaluation of absolutely summable coefficients of nonempty free words defines a bounded map \(\ell^1(\text{nonempty binary words})\to J_g\), approximable in operator norm by its finite-rank degree truncations. Its image contains all finite graded polynomials, which are dense. It is compact and \(J_g\) is infinite-dimensional, so it cannot be surjective by the open mapping theorem. Algebraic *ideal* generation established in Proposition 3.2 allows coefficients in \(A_g\) and does not supply an \(\ell^1\) word lift.

An alternate reading of the parenthesis uses the quotient of the free **coefficient \(\ell^1\)** norm separately on each word space. For this genuinely different norm the nonzero degree quotient map has operator norm one. A linear map out of finite-dimensional \(\ell^1\) attains its norm on a coordinate word, so the maximum quotient word norm is one in every degree. This proves joint radius one for that other norm. The weighted norm of Theorem 1.1 uses the Hilbert-fiber quotient.

## Tensor spectral consequence

This section gives a consequence of the *manuscript's* exterior tower. The rank and norm calculations below use only the fiber construction. Identifying the closed embedded subalgebra as radical additionally uses the manuscript's radicality theorem. Shul'man asked about a sum of two products with commuting coefficient and radical families, about which tensor factors preserve radicality, and about finite quasinilpotence. These appear as Questions 13, 14 and 15 on p. 324. The classic free-word method relating tensor radicality to joint radii appears in Shulman and Turovskii, Corollary 3.8. [Original questions](https://doi.org/10.4064/-30-1-313-325) · [tensor radical method](https://doi.org/10.4064/bc67-0-25)

**Fiber growth.** Fix a stage \(j\). The phase count in Lemma 2.4, applied at arbitrary length \(n\), gives

\[
1\le d_n\le L_j\,2^{2L_j}\,q_j^{\lfloor n/L_j\rfloor},
\qquad q_j=\dim E_j .
\]

Write \(h_j=(\log q_j)/L_j\). Since \(q_j=\binom{k_j^2}{k_j}\le(e k_j)^{k_j}\) and \(k_j=q_{j-1}^{4m_j}\), \(L_j=k_j B_j\), \(B_j=8m_j L_{j-1}\), it follows that

\[
0\le h_j\le \tfrac12h_{j-1}+1/B_j.
\]

The block lengths increase at least geometrically, so \(B_j\to\infty\), while \(h_j\le\log 2\) by the ambient dimension. Taking the upper limit in the recurrence gives \(h_j\to0\). Taking \(n\)-th roots in the fixed-stage bound and then taking \(j\to\infty\) gives \(\lim_n d_n^{1/n}=1\).

**Power norm identity.** Use the canonical isometries \(S_0,S_1\) of the unital Cuntz algebra \(\mathcal O_2\) in a faithful Hilbert-space representation. They satisfy \(S_i^*S_j=\delta_{ij}1\). The norm below is the **Banach projective tensor norm** \(\pi\). In \(\mathcal B=\mathcal O_2\widehat\otimes_\pi A_g\) define

\[
T=S_0\otimes x_0+S_1\otimes x_1,\qquad
T^n=\sum_{|w|=n}S_w\otimes P_n e_w ,
\]

where the two manuscript generators are indexed by binary letters here. Then

\[
\boxed{\quad \|T^n\|_\pi=e^{g(n)}d_n,\qquad
\sigma_{\mathcal B}(T)=\{z\in\mathbb C:|z|\le1\}.\quad}
\]

For the lower norm bound, fix a unit vector \(\xi\). The vectors \(S_w\xi\) of fixed length form an orthonormal system, so the coefficient map \(S\mapsto(\langle S_w\xi,S\xi\rangle)_{|w|=n}\), using the inner product linear in its second argument, has norm at most one and sends \(S_w\) to \(e_w\). The map \(a\mapsto e^{g(n)}a_n\) into the ambient Hilbert word space is also contractive. Pair the images by the **bilinear** coordinate form \((v,z)\mapsto\sum_w v_w z_w\), of norm one. Its value on \(T^n\) is \(e^{g(n)}\sum_w(P_ne_w)_w=e^{g(n)}d_n\).

For the upper bound let \(h_1,\ldots,h_{d_n}\) be an orthonormal basis of \(H_n\). Expanding the projection gives a decomposition of \(T^n\) into the \(d_n\) simple tensors

\[
\left(\sum_{|w|=n}\overline{h_a(w)}S_w\right)\otimes h_a,
\qquad 1\le a\le d_n.
\]

The first factor has norm one by orthogonality of word ranges, and the homogeneous second factor has weighted norm \(e^{g(n)}\). This attains the lower bound. Since \(d_n^{1/n}\to1\) and \(g(n)/n\to0\), the spectral radius formula gives \(r_{\mathcal B}(T)=1\).

Finally let \(\pi_n\) denote the norm-one degree projection on \(A_g\), extended contractively as \(1\otimes\pi_n\) on \(\mathcal B\). If \(0<|\lambda|<1\) and \((\lambda1-T)Y=1\), the degree-zero coefficient and recursion in successive degrees give \((1\otimes\pi_n)Y=\lambda^{-n-1}T^n\). The right side is unbounded in norm, which contradicts \(\|(1\otimes\pi_n)Y\|\le\|Y\|\). At zero the degree-zero equation excludes invertibility. Closedness of the spectrum gives the unit circle, and radius one excludes all larger moduli.

**Meaning for the three questions.** The subalgebra \(1\otimes J_g\) is closed and isometric to \(J_g\), hence radical. Take coefficient elements \(S_i\otimes1\) and radical elements \(1\otimes x_i\). All cross commutators vanish, yet the sum of their products has the unit disk as its spectrum. This is a negative instance of Question 13. The ideal \(\mathcal O_2\widehat\otimes_\pi J_g\) embeds isometrically because the projection \(A_g\to J_g\) dropping degree zero is contractive. It contains the same \(T\) with radius one, so this specific tensor factor fails to preserve radicality, an instance of Question 14. A classification of factors is a larger question. The positive joint radius established above gives the negative instance of Question 15 already claimed by the manuscript. The disk computation and these identifications are paper proofs, with no formalization or publication-priority claim here.

## Attribution and bibliographic repairs

| Page and item | Finding and correction |
|---|---|
| 1, abstract | Two generators as a closed algebra, or two algebraic generators as a one-sided ideal in the unitization, are valid interpretations. Algebraic finite generation of the complete infinite-dimensional algebra itself would imply that it is the countable union of its finite-dimensional polynomial spans. Baire's theorem excludes this. |
| 1, [FT78], [DZ12], [ST74] | Ferreira–Tomassini proved the stronger commutative statement with maximal ideals in the Šilov boundary. Dales–Żelazko distinguish this from Sinclair–Tullo's noncommutative closed-left-ideal theorem. [Dales–Żelazko](https://arxiv.org/pdf/1209.3530) |
| 1, [DKKKL13] | The 2013 article treats operator algebras and acknowledges the C*-algebra argument. Blecher–Kania give the general C*-algebra result. [Operator-algebra paper](https://arxiv.org/abs/1208.4762) · [Blecher–Kania](https://arxiv.org/abs/1402.4411) |
| 2, 8, [ST98] | The listed journal article appeared in 2000 and its title names W. Wojtyński. The finite-quasinilpotence question already appeared as Shul'man’s Question 15, and in Müller’s paper in the same 1994 volume. Attributing the question's origin to 1998 overlooks these primary sources. [Journal article](https://doi.org/10.1006/jfan.2000.3640) · [Shul'man](https://doi.org/10.4064/-30-1-313-325) · [Müller](https://doi.org/10.4064/-30-1-259-265) |
| 1, 8, [Z90], [Z05] | [Z90] is a real 1994 paper on topologization of countably generated algebras. The reference supplies no page for an antecedent maximal-ideal question. [Z05]'s alleged pp. 375–379 belong to Camillo Trapani's pp. 369–384 paper. The volume lists Żelazko on pp. 405–411 with another title. Remove or replace the claimed [Z05] citation with a verifiable source. [1994 paper](https://doi.org/10.4064/sm-112-1-83-88) · [publisher's 2005 volume contents](https://www.impan.pl/en/publishing-house/banach-center-publications/all/67) |
