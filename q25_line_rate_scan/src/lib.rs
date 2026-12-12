//! 旁路采集器的帧流扫描入口。
//!
//! 线上格式：一帧 = 2 字节小端长度 + 帧体；帧体 = 类型字节(1..=4) + 载荷 + 1 字节异或校验，
//! 校验覆盖类型字节与载荷；长度字段是帧体字节数，允许 2..=4096，超出即视为畸形帧。
//!
//! 合法帧把载荷计入 frames / payload_bytes / digest；digest 是载荷按到达顺序拼接后的
//! FNV-1a 64 摘要，空载荷不改变摘要。畸形帧计入 errors 并整帧跳过，流末尾残留的半个帧
//! 计入一次 errors。同一份字节流不论被切成多大的片推入，四个计数都必须一致。

/// 扫描结果。
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Stats {
    pub frames: u64,
    pub payload_bytes: u64,
    pub digest: u64,
    pub errors: u64,
}

/// 增量扫描器：`push` 接受任意切分的字节，`finish` 收尾，`stats` 取只读结果。
pub struct Splitter {
    _private: (),
}

impl Splitter {
    pub fn new() -> Self {
        todo!("帧流扫描尚未实现")
    }

    pub fn push(&mut self, data: &[u8]) {
        let _ = data;
        todo!("帧流扫描尚未实现")
    }

    pub fn finish(&mut self) {
        todo!("帧流扫描尚未实现")
    }

    pub fn stats(&self) -> Stats {
        todo!("帧流扫描尚未实现")
    }
}

impl Default for Splitter {
    fn default() -> Self {
        Self::new()
    }
}
