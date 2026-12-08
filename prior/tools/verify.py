"""Exact bounded audits of exterior supports, overlapping windows and tensor-power spans."""
import argparse
import itertools
import json
import math
import subprocess
import tempfile
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition, label):
    if not condition:
        raise ValueError(label)


def exterior_cycle():
    """Enumerate word packets, then independently group supports by the sorted wedge index."""
    cases = 0
    spaces = []
    for alphabet, degree in [(2, 2), (3, 2), (4, 3), (5, 3), (6, 4), (7, 3)]:
        groups = {}
        repeats = 0
        for word in itertools.product(range(alphabet), repeat=degree):
            cases += 1
            if len(set(word)) < degree:
                repeats += 1
                continue
            key = tuple(sorted(word))
            sign = (-1)**sum(x > y for i, x in enumerate(word) for y in word[i+1:])
            groups.setdefault(key, {})[word] = sign
        for key, support in groups.items():
            require(set(support) == set(itertools.permutations(key)), ("support", key))
            for w, sign in support.items():
                other = (w[1], w[0]) + w[2:]
                require(support[other] == -sign, ("antisymmetry", w))
            require(sum(support.values()) == 0, ("symmetric tensor", key))
        count = math.comb(alphabet, degree)
        size = math.factorial(degree)
        require(len(groups) == count and repeats + count*size == alphabet**degree, "orbit counts")
        spaces.append([alphabet, degree, count, size, repeats])
    # Expand two levels as signed words rather than relying on the support recurrence.
    first = {(a,b): {(a,b): 1, (b,a): -1} for a,b in itertools.combinations(range(4),2)}
    packets = list(itertools.product(first, repeat=2))
    seen = set()
    for left, right in itertools.combinations(packets, 2):
        raw = {}
        for sign, pair in [(1,(left,right)),(-1,(right,left))]:
            factors = [first[index].items() for packet in pair for index in packet]
            for terms in itertools.product(*factors):
                w = sum((term[0] for term in terms), ())
                require(w not in raw and w not in seen, "two-level support collision")
                raw[w] = sign * math.prod(term[1] for term in terms)
        require(len(raw) == 2*2**4 and set(raw.values()) == {-1,1}, "two-level wedge")
        seen.update(raw)
    return {"distinct_packet_words": cases, "one_stage_spaces": spaces,
            "two_stage_vectors": math.comb(len(packets), 2), "two_stage_support_words": len(seen)}


def orthogonalize(rows):
    """Exact orthogonal basis, retaining sparse integer representatives."""
    basis = []
    for row in rows:
        row = dict(row)
        for b, norm2 in basis:
            coeff = sum(row.get(i, 0)*v for i,v in b.items())
            if coeff:
                for i in set(row) | set(b):
                    row[i] = norm2*row.get(i, 0) - coeff*b.get(i, 0)
                row = {i:v for i,v in row.items() if v}
                scale = math.gcd(*row.values()) if row else 1
                row = {i:v//scale for i,v in row.items()}
        if row:
            basis.append((row, sum(x*x for x in row.values())))
    return basis


def window_rows(n):
    # Concatenate an oriented singlet on each aligned pair and all boundary basis vectors.
    rows = []
    for phase in [0, 1]:
        blocks = ([1] if phase else []) + [2]*((n-phase)//2) + [1]*((n-phase)%2)
        for boundary in itertools.product(range(2), repeat=blocks.count(1)):
            edge = iter(boundary)
            expansion = {"": 1}
            for size in blocks:
                terms = {str(next(edge)): 1} if size == 1 else {"01": 1, "10": -1}
                expansion = {w+v: a*b for w,a in expansion.items() for v,b in terms.items()}
            rows.append({int(w, 2):v for w,v in expansion.items()})
    return rows


def window_cycle():
    values = {}
    census = []
    for n in range(1,13):
        basis = orthogonalize(window_rows(n))
        diag = [sum((F(b.get(w,0)**2, norm) for b,norm in basis), F(0)) for w in range(2**n)]
        require(sum(diag) == len(basis), ("projector trace", n))
        require(all(0 <= v <= 1 for v in diag), ("contractivity", n))
        for w, v in enumerate(diag):
            weight = bin(w).count("1")
            if n >= 3:
                require(v <= 1-F(1,math.comb(n,weight)), ("symmetric obstruction", n,w))
            values[n,w] = v
        for a in range(1, n):
            for w, v in enumerate(diag):
                tail = n-a
                bound = values[a,w >> tail]*values[tail,w % (1 << tail)]
                require(v <= bound, ("window split", n,w,a))
        census.append([n, len(basis), str(max(diag))])
    return values, census


def phase_cycle():
    """Compare a projector computed by rational Gram elimination to an adaptive local bound."""
    cases = 0
    strict = 0
    for slopes in [(1,2), (1,-2), (1,2,-3)]:
        for n in range(1,10):
            rows = [{w:s**bin(w).count("1") for w in range(2**n)} for s in slopes]
            basis = orthogonalize(rows)
            for w in range(2**n):
                exact = sum(F(b[w]**2, norm) for b,norm in basis if w in b)
                prob = [F(1)] + [F(0)]*(len(slopes)-1)
                for i in range(n):
                    nxt = [F(0)]*len(slopes)
                    for r,s in enumerate(slopes):
                        hit = F(s*s if (w >> i)&1 else 1, 1+s*s)
                        nxt[r] += prob[r]*hit
                        if r+1 < len(slopes):
                            nxt[r+1] += prob[r]*(1-hit)
                    prob = nxt
                bound = sum(prob)
                require(exact <= bound <= 1, ("phase elimination", slopes,n,w,exact,bound))
                strict += int(exact < bound)
                cases += 1
    return {"word_phase_cases": cases, "strict_inequalities": strict}


def check_rust(values):
    with tempfile.TemporaryDirectory() as tmp:
        import os
        binary = Path(tmp)/("window.exe" if os.name == "nt" else "window")
        subprocess.run(["rustc","--edition=2021","-O",str(ROOT/"tools/window.rs"),"-o",str(binary)],check=True)
        result = subprocess.run([str(binary)],check=True,capture_output=True,text=True)
    seen = set()
    for line in result.stdout.splitlines():
        n,w,a,b = map(int,line.split())
        key = (n,w)
        require(key not in seen and F(a,b) == values[key], ("Rust minor", key))
        seen.add(key)
    require(seen == set(values), "missing Rust coordinates")
    return len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rust", action="store_true", help="cross-check every window using fraction-free minors")
    parser.add_argument("--output", type=Path, help="save the JSON report")
    args = parser.parse_args()
    support = exterior_cycle()
    values, census = window_cycle()
    report = {"scope":"finite models only","exterior": support,"window_words":len(values),
              "window_census_n_rank_max_diagonal":census,"phase":phase_cycle()}
    if args.rust:
        report["rust_agreement"] = check_rust(values)
    out = json.dumps(report,indent=2)+"\n"
    if args.output:
        args.output.write_bytes(out.encode("utf-8"))
    print(out,end="")


if __name__ == "__main__":
    main()
