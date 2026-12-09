# The first finite-size correction to the open Ising gap

Fix a transverse field $0<g<1$, take zero longitudinal field, and use the normalization $\Delta_N=2\sigma_{\min}(gI-J_N)$ for the open chain on $N$ sites. Here $J_N$ is the lower shift with ones on its subdiagonal. As $N\to\infty$,

$$
\frac{\Delta_N}{2(1-g^2)g^N}
=1+\bigl[N(1-g^2)-g^2\bigr]g^{2N}
+O_g(N^2g^{4N}).
$$

In particular, the relative error divided by $Ng^{2N}$ tends to $1-g^2$. The subscript on the remainder allows its constant to depend on the fixed field. The proof does not give a bound uniform up to the critical point $g=1$. A separate theorem orders the finite normalized gaps across that transition at fixed scaled field and bounds the deficit uniformly on compact scaled-field intervals. [Crossover paper](../paper/critical-gap.pdf)

## Proof

Put $\epsilon=g^{2N}$ and write $z=g(1+s)$. The equation for the decaying mode is $z-g=z^{2N+1}(1-gz)$, or

$$
s=\epsilon(1+s)^{2N+1}(1-g^2-g^2s).
$$

For all sufficiently large $N$, the right side exceeds the left side at zero and is smaller than the left side at $s=2\epsilon$, since $N\epsilon\to0$. Pick a root in between. Then $g<z<1$. To identify the root, set $v_j=z^{-j}-z^j$ for $1\le j\le N$, with $v_0=0$. The displayed equation gives $g v_{N+1}=v_N$. The tridiagonal Gram matrix of $gI-J_N$ has off-diagonal $-g$, diagonal $1+g^2$ through site $N-1$, and last diagonal $g^2$. Its action on $v$ yields the eigenvalue $1+g^2-g(z+z^{-1})$. Every entry of $v$ is positive. Subtracting the Gram matrix from $(1+g^2)I$ gives an irreducible nonnegative matrix, so Perron's theorem identifies this eigenvalue as the least one. Factoring it and using the boundary equation gives exactly

$$
\Delta_N/2=(1-gz)z^N.
$$

Since $0<s<2\epsilon$, Taylor's formula gives $(1+s)^{2N+1}=1+O(N\epsilon)$ uniformly on this interval. Thus $s=(1-g^2)\epsilon+O_g(N\epsilon^2)$. Expand $(1+s)^N=1+Ns+O(N^2s^2)$ and multiply by $1-gz=1-g^2-g^2s$. Division by $1-g^2$ proves the stated correction. In both expansions the usual Taylor remainder is uniform on the interval because $(1+2\epsilon)^{2N+1}\to1$.

For a finite check using $g=1/2$, exact leading-minor signs bracketed the coefficient $(\Delta_N/[2(1-g^2)g^N]-1)/g^{2N}$ between 11.75000008204369 and 11.75000008204370 at $N=16$. The first correction predicts 11.75. At $N=24$ the corresponding interval is (17.75000000000283, 17.75000000000284) and the prediction is 17.75. These brackets use the reversed-site leading minors of the shifted Gram matrix, with first diagonal $g^2-x$ and remaining diagonals $1+g^2-x$. All signs were evaluated after clearing positive denominators. [Exact regression cases](../tests/test_ising_gap.py)

## Comparison with the literature

Pfeuty gives the open-chain spectral equation. Delplace, Ullmo and Montambaux give the corresponding dimer-chain boundary equation and edge energy in Eqs. (21)–(23). The symmetric block matrix with the bidiagonal matrix and its transpose in the off-diagonal blocks has eigenvalues equal to the signed singular values. This identifies the same finite-chain calculation in the two conventions. [Pfeuty, pp. 88–89](https://doi.org/10.1016/0003-4916(70)90270-8) · [Delplace et al., p. 4](https://arxiv.org/pdf/1109.4608#page=4)

Rossini and Vicari give the same leading open-boundary gap in Eq. (28) and print a relative remainder $O(g^{2N})$ (their size variable is $L$). Under the usual fixed-field interpretation, dividing the relative error by $g^{2N}$ gives $N(1-g^2)-g^2+o(1)$, which is unbounded. The leading term and exponential decay rate in Eq. (28) stand. This calculation concerns that remainder alone. [Rossini and Vicari, p. 4](https://arpi.unipi.it/retrieve/e0d6c92e-9163-fcf8-e053-d805fe0aa794/PhysRevA.99.052113_CentralSpin.pdf#page=4)

At $g=1/\sqrt2$, the same equation yields the two additive corrections to the squared inverse norm in the companion paper. This note is a mathematical derivation. Priority and independent specialist review are open. [Companion paper](../paper/secular-series.pdf)
