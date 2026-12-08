//! Exact diagonal of the binary singlet window projector for every word, n=1..12.
//! Build with rustc -O tools/window.rs -o window. Output: n, word, numerator, denominator.
use std::collections::BTreeMap;

fn determinant(a: &[Vec<i128>]) -> i128 {
    // Fraction-free Bareiss elimination. An empty minor has determinant one.
    if a.is_empty() { return 1; }
    let mut a = a.to_vec();
    let mut denominator = 1;
    let mut sign = 1;
    for i in 0..a.len() - 1 {
        let Some(pivot) = (i..a.len()).find(|&j| a[j][i] != 0) else { return 0; };
        if pivot != i { a.swap(i, pivot); sign = -sign; }
        for j in i+1..a.len() {
            for k in i+1..a.len() {
                let numerator = a[i][i]*a[j][k] - a[j][i]*a[i][k];
                assert_eq!(numerator % denominator, 0);
                a[j][k] = numerator/denominator;
            }
        }
        denominator = a[i][i];
    }
    sign*a.last().unwrap().last().unwrap()
}

fn dot(a: &[i128], b: &[i128]) -> i128 {
    a.iter().zip(b).map(|(x,y)| x*y).sum()
}

fn gram(rows: &[Vec<i128>]) -> Vec<Vec<i128>> {
    rows.iter().map(|x| rows.iter().map(|y| dot(x,y)).collect()).collect()
}

fn main() {
    for n in 1..=12 {
        let size = 1usize << n;
        let mut basis = Vec::new();
        for offset in 0..2.min(n+1) {
            let mut rows: BTreeMap<usize, Vec<i128>> = BTreeMap::new();
            for word in 0..size {
                let mut sign = 1;
                let mut index = offset;
                while index+1 < n {
                    let pair = (word >> index) & 3;
                    match pair { 1 => (), 2 => sign = -sign, _ => { sign = 0; break; } }
                    index += 2;
                }
                if sign == 0 { continue; }
                let mut ends = if offset == 1 { word & 1 } else { 0 };
                if index < n { ends = (ends << 1) | (word >> index); }
                rows.entry(ends).or_insert_with(|| vec![0; size])[word] = sign;
            }
            for row in rows.into_values() {
                basis.push(row);
                if determinant(&gram(&basis)) == 0 { basis.pop(); }
            }
        }
        let g = gram(&basis);
        let denominator = determinant(&g);
        assert!(denominator > 0);
        for word in 0..size {
            let mut augmented = g.clone();
            let mut last = Vec::new();
            for (row, basis_row) in augmented.iter_mut().zip(&basis) {
                row.push(basis_row[word]);
                last.push(basis_row[word]);
            }
            last.push(1);
            augmented.push(last);
            let numerator = denominator - determinant(&augmented);
            println!("{n} {word} {numerator} {denominator}");
        }
    }
}
