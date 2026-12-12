use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering};

use q25_line_rate_scan::{Splitter, Stats};

struct Counting;

static ALLOCS: AtomicUsize = AtomicUsize::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::SeqCst);
        System.alloc(layout)
    }
    unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
        System.dealloc(ptr, layout)
    }
    unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, new_size: usize) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::SeqCst);
        System.realloc(ptr, layout, new_size)
    }
    unsafe fn alloc_zeroed(&self, layout: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::SeqCst);
        System.alloc_zeroed(layout)
    }
}

#[global_allocator]
static GA: Counting = Counting;

fn push_frame(out: &mut Vec<u8>, tag: u8, payload: &[u8]) {
    let mut body: Vec<u8> = vec![tag];
    body.extend_from_slice(payload);
    let mut c = 0u8;
    for b in &body {
        c ^= b;
    }
    body.push(c);
    out.extend_from_slice(&(body.len() as u16).to_le_bytes());
    out.extend_from_slice(&body);
}

fn make_corpus(frames: usize, max_payload: usize) -> Vec<u8> {
    let mut out = Vec::new();
    for i in 0..frames {
        let n = (i * 7) % max_payload;
        let mut body: Vec<u8> = vec![1 + (i % 4) as u8];
        for j in 0..n {
            body.push(((i * 31 + j * 17) & 0xFF) as u8);
        }
        let mut c = 0u8;
        for b in &body {
            c ^= b;
        }
        body.push(c);
        out.extend_from_slice(&(body.len() as u16).to_le_bytes());
        out.extend_from_slice(&body);
    }
    out
}

fn malformed() -> Vec<u8> {
    let mut out = Vec::new();
    push_frame(&mut out, 2, b"hello");
    let mut bad: Vec<u8> = Vec::new();
    push_frame(&mut bad, 1, b"abc");
    let last = bad.len() - 1;
    bad[last] ^= 0xFF;
    out.extend_from_slice(&bad);
    out.extend_from_slice(&[0u8, 0u8]);
    push_frame(&mut out, 9, b"zz");
    out.extend_from_slice(&[1u8, 0u8, 5u8]);
    push_frame(&mut out, 3, b"tail");
    out.extend_from_slice(&[2u8, 0u8, 1u8]);
    out
}

fn check(st: Stats, frames: u64, payload: u64, digest: u64, errors: u64) {
    assert_eq!(st.frames, frames, "frames");
    assert_eq!(st.payload_bytes, payload, "payload_bytes");
    assert_eq!(st.digest, digest, "digest");
    assert_eq!(st.errors, errors, "errors");
}

#[test]
fn spec() {
    let wire = make_corpus(1200, 19);
    let mut s = Splitter::new();
    s.push(&wire);
    s.finish();
    check(s.stats(), 1200, 10794, 0x9E1B6D3F64963982, 0);

    for chunk in [1usize, 2, 3, 5, 7, 64, 4096] {
        let mut t = Splitter::new();
        for part in wire.chunks(chunk) {
            t.push(part);
        }
        t.finish();
        check(t.stats(), 1200, 10794, 0x9E1B6D3F64963982, 0);
    }

    for chunk in [1usize, 3, 17, 4096] {
        let mut t = Splitter::new();
        for part in malformed().chunks(chunk) {
            t.push(part);
        }
        t.finish();
        check(t.stats(), 2, 9, 0xE1D6246586FEBFE1, 5);
    }

    let mut empty = Splitter::new();
    empty.push(&[]);
    empty.finish();
    check(empty.stats(), 0, 0, 0xCBF29CE484222325, 0);

    let wire2 = make_corpus(5000, 40);
    let mut u = Splitter::new();
    let base = ALLOCS.load(Ordering::SeqCst);
    for part in wire2.chunks(4096) {
        u.push(part);
    }
    u.finish();
    let used = ALLOCS.load(Ordering::SeqCst) - base;
    check(u.stats(), 5000, 97500, 0x88C19C2E69C584F9, 0);
    assert!(used <= 4, "扫描期间不得为每帧额外分配：{}", used);
    println!("ok");
}
