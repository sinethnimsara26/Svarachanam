//! Fixed-mask K-weighted short-word reference core (Goal #026 preparation).
//! Not integrated into qualification until arbitrary-rate resampling and parity pass.
//! Unlike integrated LUFS this reports K-weighted mean-square dB relative to FS.
const K: [([f64; 3], [f64; 3]); 2] = [
    ([1.53512485958697, -2.69169618940638, 1.19839281085285],
     [1.0, -1.69065929318241, 0.73248077421585]),
    ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]),
];
pub const WEIGHT_RATE: u32 = 48_000;
#[derive(Debug, Clone, PartialEq)]
pub struct ActivityMask {
    pub source_rate: u32,
    pub source_samples: usize,
    pub active_ranges: Vec<(usize, usize)>,
    pub active_samples: usize,
}
fn valid(xs: &[f64]) -> bool {
    !xs.is_empty() && xs.iter().all(|x| x.is_finite() && x.abs() <= 16.0)
}
/// Same 20 ms baseline frames, -25 dB relative gate and -70 dBFS floor
/// as scripts/audit_loudness.py. Mask is for metering, NEVER speech cutting.
pub fn activity_mask(reference: &[f64], rate: u32) -> Result<ActivityMask, &'static str> {
    if !(8_000..=192_000).contains(&rate) || !valid(reference) {
        return Err("invalid reference or rate");
    }
    let len = ((rate as f64 * 0.02).round_ties_even() as usize).max(1);
    let energies: Vec<f64> = reference.chunks(len)
        .map(|frame| frame.iter().map(|x| x*x).sum::<f64>() / frame.len() as f64)
        .collect();
    let gate = 1e-7_f64.max(energies.iter().copied().fold(0.0_f64, f64::max) * 10_f64.powf(-2.5));
    let active_ranges: Vec<_> = energies.iter().enumerate()
        .filter(|(_, e)| **e >= gate)
        .map(|(i, _)| (i*len, ((i+1)*len).min(reference.len())))
        .collect();
    let active_samples = active_ranges.iter().map(|(a,b)| b-a).sum();
    Ok(ActivityMask { source_rate: rate, source_samples: reference.len(), active_ranges, active_samples })
}
/// Consume a full, already-resampled 48 kHz mono signal (including inactive
/// frames). The resampler is intentionally external for this initial slice.
pub fn fixed_mask_k_db_48k(signal: &[f64], mask: &ActivityMask) -> Result<Option<f64>, &'static str> {
    if !valid(signal) || !(8_000..=192_000).contains(&mask.source_rate) || mask.source_samples == 0 {
        return Err("invalid signal or mask");
    }
    let expected = ((mask.source_samples as u128 * WEIGHT_RATE as u128)
        .div_ceil(mask.source_rate as u128)) as usize;
    if signal.len() != expected { return Err("resampled length mismatch"); }
    let mut prev = 0;
    let mut count = 0usize;
    for &(a,b) in &mask.active_ranges {
        if a < prev || a >= b || b > mask.source_samples { return Err("invalid mask range"); }
        count += b-a;
        prev=b;
    }
    if count != mask.active_samples { return Err("mask count mismatch"); }
    if 1000u128 * (count as u128) < 100u128 * (mask.source_rate as u128) { return Ok(None); }
    let mut weighted = signal.to_vec();
    // Direct form II transposed with zero initial state, as in scipy lfilter.
    for (b,a) in K {
        let (mut z1, mut z2) = (0.0,0.0);
        for x in &mut weighted {
            let input=*x;
            let y=b[0]*input+z1;
            z1=b[1]*input-a[1]*y+z2;
            z2=b[2]*input-a[2]*y;
            *x=y;
        }
    }
    let map = |i: usize| (i as f64 * (WEIGHT_RATE as f64 / mask.source_rate as f64)).round_ties_even() as usize;
    let (mut power,mut n)=(0.0,0usize);
    for &(a,b) in &mask.active_ranges {
        let (a,b)=(map(a),map(b));
        if b > weighted.len() { return Err("mapped range out of bounds"); }
        for x in &weighted[a..b] { power += x*x; n+=1; }
    }
    if !power.is_finite() { return Err("nonfinite weighted energy"); }
    if n==0 || power<=0.0 { return Ok(None); }
    Ok(Some(10.0*(power/n as f64).log10()))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn parity_fixture_48k() {
        let frame=960;
        let amps=[0,128,128,128,0,128,128,128,0,0];
        let reference: Vec<_>=(0..9120).map(|i: i32| {
            let tri=16-(i%64-32).abs();
            (tri*amps[(i/frame) as usize]) as f64 /32768.0
        }).collect();
        let candidate: Vec<_>=(0..9120).map(|i: i32| {
            let tri=16-(i%64-32).abs();
            let k=(i/frame) as usize;
            (tri*if k==4 {32} else {amps[k]/2}) as f64/32768.0
        }).collect();
        let mask=activity_mask(&reference,48000).unwrap();
        assert_eq!(mask.active_samples,5760);
        let k=fixed_mask_k_db_48k(&candidate,&mask).unwrap().unwrap();
        assert!((k-(-34.52374494244866)).abs()<1e-8, "{k}");
    }
    #[test]
    fn insufficient_and_invalid() {
        let mask=activity_mask(&vec![0.1; 2400],48000).unwrap();
        assert_eq!(fixed_mask_k_db_48k(&vec![0.1;2400],&mask),Ok(None));
        assert!(fixed_mask_k_db_48k(&[0.1],&mask).is_err());
        assert!(activity_mask(&[f64::NAN],48000).is_err());
    }
}
