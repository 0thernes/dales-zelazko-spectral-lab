//! Exact low-energy certificates for the uniform open transverse-field Ising chain.
//! Run `cargo run --release --locked -- --help` for the normalization and controls.

use num_bigint::{BigInt, Sign};
use std::{env, process::ExitCode};

const HELP: &str = "spin-gap [N P Q [BITS]]
With no arguments, run three certified four-site examples.
H = -(P/Q) sum Z_j - sum X_j X_(j+1), with open boundaries.
N in 1..=6, P in 0..=1000000, Q in 1..=1000000, BITS in 0..=48 (default 24).
Report the two lowest energies, counting multiplicity, and their difference.
Intervals have rational endpoints. BITS sets the dyadic precision for Q*H.
Overlapping level enclosures are reported explicitly.
At P/Q=N/(N+1), also certify the exact physical gap by polynomial factorization.
Example: cargo run --release --locked -- 5 5 6 32";

// Coefficients are in ascending powers. All matrices and polynomial arithmetic
// use integer Q*H, retaining *both* spin-parity sectors.
type Poly = Vec<BigInt>;

#[derive(Clone, Copy)]
struct Input {
    sites: usize,
    p: u32,
    q: u32,
    bits: u32,
}

impl Input {
    fn new(sites: usize, p: u32, q: u32, bits: u32) -> Result<Self, String> {
        if !(1..=6).contains(&sites) || p > 1_000_000 || !(1..=1_000_000).contains(&q) || bits > 48
        {
            return Err("arguments outside the stated bounds; use --help".into());
        }
        Ok(Self { sites, p, q, bits })
    }
}

fn characteristic(a: Input) -> Result<Poly, String> {
    let d = 1usize << a.sites;
    let diagonal: Vec<_> = (0..d)
        .map(|state| i64::from(a.p) * (2 * i64::from(state.count_ones()) - a.sites as i64))
        .collect();
    let flips: Vec<_> = (1..a.sites).map(|j| 3usize << (j - 1)).collect();
    let mut b = vec![BigInt::from(0); d * d];
    let mut poly = vec![BigInt::from(0); d + 1];
    poly[d] = 1.into();
    for i in 0..d {
        b[i * d + i] = 1.into();
    }
    for k in 1..=d {
        let mut ab = vec![BigInt::from(0); d * d];
        for (i, row) in ab.chunks_mut(d).enumerate() {
            for (j, value) in row.iter_mut().enumerate() {
                *value = &b[i * d + j] * diagonal[i];
                for &mask in &flips {
                    *value -= &b[(i ^ mask) * d + j] * a.q;
                }
            }
        }
        let trace: BigInt = (0..d).map(|i| &ab[i * d + i]).sum();
        if (&trace % k).sign() != Sign::NoSign {
            return Err("nonintegral characteristic coefficient".into());
        }
        let coefficient = -trace / k;
        poly[d - k] = coefficient.clone();
        for i in 0..d {
            ab[i * d + i] += &coefficient;
        }
        b = ab;
    }
    if b.iter().any(|v| v.sign() != Sign::NoSign) {
        return Err("Cayley-Hamilton residual is nonzero".into());
    }
    Ok(poly)
}

// Horner's rule with indeterminate X+t computes P(X+t) exactly.
fn translate(poly: &[BigInt], t: i128) -> Poly {
    let mut result = vec![poly.last().unwrap().clone()];
    for coefficient in poly.iter().rev().skip(1) {
        result.push(0.into());
        for j in (1..result.len()).rev() {
            result[j] = &result[j] * t + &result[j - 1];
        }
        result[0] = &result[0] * t + coefficient;
    }
    result
}

fn scaled_poly(poly: &[BigInt], bits: u32) -> Poly {
    let degree = poly.len() - 1;
    poly.iter()
        .enumerate()
        .map(|(j, c)| c << (bits as usize * (degree - j)))
        .collect()
}

// For a real-rooted polynomial Descartes' sign variations equal the positive
// root count, including multiplicity. Zeros at the origin are read separately.
fn counts(poly: &[BigInt], point: i128) -> (usize, usize) {
    let coefficients = translate(poly, point);
    let equal = coefficients
        .iter()
        .take_while(|c| c.sign() == Sign::NoSign)
        .count();
    let mut positive = 0;
    let mut last = Sign::NoSign;
    for coefficient in coefficients.iter().rev() {
        let sign = coefficient.sign();
        if sign != Sign::NoSign {
            if last != Sign::NoSign && sign != last {
                positive += 1;
            }
            last = sign;
        }
    }
    (poly.len() - 1 - positive - equal, equal)
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Interval {
    lo: i128,
    hi: i128,
}

fn isolate(poly: &[BigInt], bound: i128, rank: usize) -> Interval {
    let (mut lo, mut hi) = (-bound, bound);
    while hi - lo > 1 {
        let mid = lo + (hi - lo) / 2;
        let (below, equal) = counts(poly, mid);
        if rank < below {
            hi = mid;
        } else if rank < below + equal {
            return Interval { lo: mid, hi: mid };
        } else {
            lo = mid;
        }
    }
    Interval { lo, hi }
}

fn multiply(a: &[BigInt], b: &[BigInt]) -> Poly {
    let mut p = vec![BigInt::from(0); a.len() + b.len() - 1];
    for (i, x) in a.iter().enumerate() {
        for (j, y) in b.iter().enumerate() {
            p[i + j] += x * y;
        }
    }
    p
}

// Check P(X)=Q(X)Q(X-d). Coefficients of the unique possible monic Q
// are recovered from the top down, then the entire identity is checked.
fn threshold_factor(poly: &[BigInt], delta: i128) -> Result<Poly, String> {
    let m = (poly.len() - 1) / 2;
    let mut factor = vec![BigInt::from(0); m + 1];
    factor[m] = 1.into();
    for j in (0..m).rev() {
        let product = multiply(&factor, &translate(&factor, -delta));
        let residual = &poly[m + j] - &product[m + j];
        if (&residual % 2u8).sign() != Sign::NoSign {
            return Err("threshold factor requires a nonintegral coefficient".into());
        }
        factor[j] = residual / 2u8;
    }
    if multiply(&factor, &translate(&factor, -delta)) != poly {
        return Err("threshold factor product failed".into());
    }
    Ok(factor)
}

fn format_interval(v: Interval, denominator: i128) -> String {
    if v.lo == v.hi {
        format!("{}/{denominator} (exact)", v.lo)
    } else {
        format!("({}/{denominator}, {}/{denominator})", v.lo, v.hi)
    }
}

fn run(a: Input) -> Result<String, String> {
    let poly = characteristic(a)?;
    let scaled = scaled_poly(&poly, a.bits);
    let scale = 1i128 << a.bits;
    let n = a.sites as i128;
    // Strict row-sum bound, including the one-site zero Hamiltonian.
    let bound = (n * i128::from(a.p) + (n - 1) * i128::from(a.q) + 1) * scale;
    let ground = isolate(&scaled, bound, 0);
    let first = isolate(&scaled, bound, 1);
    let denominator = scale * i128::from(a.q);
    // Exact point levels and strict level enclosures imply these differences.
    // For p>0, interchanging X and Z makes the single-spin flips connect
    // every configuration with strictly negative entries. Perron-Frobenius
    // then gives a simple ground level, hence a strict positive gap.
    let gap = Interval {
        lo: (first.lo - ground.hi).max(0),
        hi: first.hi - ground.lo,
    };
    let mut result = format!(
        "N={}, g={}/{}, matrix dimension={}\n  E0 {}\n  E1 {}\n  gap {}\n",
        a.sites,
        a.p,
        a.q,
        poly.len() - 1,
        format_interval(ground, denominator),
        format_interval(first, denominator),
        format_interval(gap, denominator)
    );
    if a.p > 0 && first.lo < ground.hi {
        result.push_str("  overlapping level enclosures at this precision; the positive gap bound uses ground-state simplicity\n");
    }
    if i128::from(a.p) * (n + 1) == i128::from(a.q) * n {
        let delta = 2 * i128::from(a.q) / (n + 1);
        let factor = threshold_factor(&poly, delta)?;
        // Lowest root of P is the lowest root of Q. Show the second root
        // of Q lies above it plus d, so the shifted partner is the next level.
        if factor.len() > 2 {
            let mut bits = a.bits.max(4);
            loop {
                let f = scaled_poly(&factor, bits);
                let unit = 1i128 << bits;
                let base = isolate(&f, (bound / scale) * unit, 0);
                let (below, equal) = counts(&f, base.hi + delta * unit);
                if below + equal == 1 {
                    break;
                }
                if bits >= 48 {
                    return Err("threshold partner ordering unresolved".into());
                }
                bits = (bits + 8).min(48);
            }
        }
        result.push_str(&format!("  exact threshold gap 2/{}; verified full characteristic factorization and level ordering\n", n + 1));
    }
    Ok(result)
}

fn parse(args: &[String]) -> Result<Vec<Input>, String> {
    if args.is_empty() {
        return [(1, 2), (4, 5), (3, 2)]
            .into_iter()
            .map(|(p, q)| Input::new(4, p, q, 24))
            .collect();
    }
    if !(3..=4).contains(&args.len()) {
        return Err(HELP.into());
    }
    let num = |i: usize| {
        args[i]
            .parse::<u32>()
            .map_err(|_| format!("invalid nonnegative integer: {}", args[i]))
    };
    let bits = if args.len() == 4 { num(3)? } else { 24 };
    Ok(vec![Input::new(num(0)? as usize, num(1)?, num(2)?, bits)?])
}

fn main() -> ExitCode {
    let args: Vec<_> = env::args().skip(1).collect();
    if matches!(args.as_slice(), [flag] if flag == "--help" || flag == "-h") {
        println!("{HELP}");
        return ExitCode::SUCCESS;
    }
    match parse(&args).and_then(|cases| {
        for case in cases {
            print!("{}", run(case)?);
        }
        Ok(())
    }) {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("{error}");
            ExitCode::FAILURE
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn one_site_and_zero_field_multiplicities() {
        let p = characteristic(Input::new(1, 3, 2, 0).unwrap()).unwrap();
        assert_eq!(p, vec![(-9).into(), 0.into(), 1.into()]);
        let zero = characteristic(Input::new(3, 0, 1, 12).unwrap()).unwrap();
        assert_eq!(counts(&zero, -2), (0, 2));
        assert_eq!(counts(&zero, 0), (2, 4));
        assert_eq!(counts(&zero, 2), (6, 2));
        assert_eq!(isolate(&zero, 3, 0), Interval { lo: -2, hi: -2 });
        assert_eq!(isolate(&zero, 3, 1), Interval { lo: -2, hi: -2 });
    }

    #[test]
    fn two_site_direct_even_and_odd_blocks() {
        let p = characteristic(Input::new(2, 2, 3, 0).unwrap()).unwrap();
        // ±3 in the odd block and ±sqrt(3^2+4*2^2)=±5 in the even block.
        assert_eq!(
            p,
            vec![225.into(), 0.into(), (-34).into(), 0.into(), 1.into()]
        );
        assert_eq!(counts(&p, -5), (0, 1));
        assert_eq!(counts(&p, -3), (1, 1));
        assert!(run(Input::new(2, 2, 3, 0).unwrap())
            .unwrap()
            .contains("exact threshold gap 2/3"));
        assert!(threshold_factor(&p, 1).is_err());
    }

    #[test]
    fn ordered_and_disordered_ground_gaps() {
        for (p, q) in [(1, 2), (3, 2)] {
            let input = Input::new(4, p, q, 20).unwrap();
            let polynomial = scaled_poly(&characteristic(input).unwrap(), input.bits);
            let bound = ((4 * p + 3 * q + 1) as i128) << input.bits;
            let low = isolate(&polynomial, bound, 0);
            let high = isolate(&polynomial, bound, 1);
            assert!(low.hi < high.lo);
        }
        assert!(run(Input::new(4, 8, 10, 8).unwrap())
            .unwrap()
            .contains("exact threshold gap 2/5"));
    }

    #[test]
    fn coarse_grid_reports_overlap_and_strict_positive_gap() {
        let output = run(Input::new(4, 1, 1000, 0).unwrap()).unwrap();
        assert!(output.contains("overlapping level enclosures"));
        assert!(output.contains("gap (0/1000,"));
    }

    #[test]
    fn accepts_boundary_inputs_and_rejects_excess_dimensions() {
        assert!(Input::new(6, 1_000_000, 1_000_000, 48).is_ok());
        assert!(Input::new(1, 0, 1, 0).is_ok());
        for (n, p, q, b) in [(0, 1, 1, 0), (7, 1, 1, 0), (2, 0, 0, 3), (2, 1, 1, 49)] {
            assert!(Input::new(n, p, q, b).is_err());
        }
    }
}
