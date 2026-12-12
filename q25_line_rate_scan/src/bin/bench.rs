use std::time::Instant;

use q25_line_rate_scan::Splitter;

fn main() {
    let mut wire = Vec::new();
    for i in 0..400_000usize {
        let n = (i * 7) % 41;
        let mut body: Vec<u8> = vec![1 + (i % 4) as u8];
        for j in 0..n {
            body.push(((i * 31 + j * 17) & 0xFF) as u8);
        }
        let mut c = 0u8;
        for b in &body {
            c ^= b;
        }
        body.push(c);
        wire.extend_from_slice(&(body.len() as u16).to_le_bytes());
        wire.extend_from_slice(&body);
    }
    let mut s = Splitter::new();
    let t0 = Instant::now();
    for part in wire.chunks(65536) {
        s.push(part);
    }
    s.finish();
    let dt = t0.elapsed().as_secs_f64();
    let st = s.stats();
    println!(
        "bytes={} frames={} errors={} seconds={:.4} GB/s={:.2} frames/s={:.0}",
        wire.len(),
        st.frames,
        st.errors,
        dt,
        wire.len() as f64 / 1e9 / dt,
        st.frames as f64 / dt
    );
}
