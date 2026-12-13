//! Audio workers enqueue diagnostics; only the main thread writes them to disk.
//! Keep this module independent of libctru so its queue can be tested on a host.
use std::collections::VecDeque;
use std::sync::Mutex;

const MAX_PENDING: usize = 128;
static PENDING: Mutex<PendingLogs> = Mutex::new(PendingLogs::new());

struct PendingLogs {
    lines: VecDeque<String>,
    dropped: usize,
}

impl PendingLogs {
    const fn new() -> Self {
        Self {
            lines: VecDeque::new(),
            dropped: 0,
        }
    }

    fn push(&mut self, line: &str) {
        if self.lines.len() == MAX_PENDING {
            self.dropped = self.dropped.saturating_add(1);
        } else {
            self.lines.push_back(line.to_owned());
        }
    }

    fn take(&mut self) -> (VecDeque<String>, usize) {
        (
            std::mem::take(&mut self.lines),
            std::mem::take(&mut self.dropped),
        )
    }
}

pub fn enqueue(line: &str) {
    PENDING.lock().unwrap_or_else(|e| e.into_inner()).push(line);
}

/// The caller must be the main thread. Release the queue lock before any I/O.
pub fn drain() -> (VecDeque<String>, usize) {
    PENDING.lock().unwrap_or_else(|e| e.into_inner()).take()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn preserves_records_and_resets_after_drain() {
        let mut queue = PendingLogs::new();
        queue.push("audio started");
        queue.push("sound registered");
        let (lines, dropped) = queue.take();
        assert_eq!(
            lines.into_iter().collect::<Vec<_>>(),
            ["audio started", "sound registered"]
        );
        assert_eq!(dropped, 0);
        assert_eq!(queue.take(), (VecDeque::new(), 0));
    }

    #[test]
    fn bounds_pending_logs_and_reports_overflow() {
        let mut queue = PendingLogs::new();
        for _ in 0..MAX_PENDING + 3 {
            queue.push("record");
        }
        let (lines, dropped) = queue.take();
        assert_eq!(lines.len(), MAX_PENDING);
        assert_eq!(dropped, 3);
        queue.push("recovered");
        assert_eq!(queue.take(), (VecDeque::from(["recovered".to_owned()]), 0));
    }

    #[test]
    fn multiple_producers_preserve_complete_records() {
        use std::sync::Arc;
        let queue = Arc::new(Mutex::new(PendingLogs::new()));
        let workers: Vec<_> = (0..4)
            .map(|worker| {
                let queue = Arc::clone(&queue);
                std::thread::spawn(move || {
                    for n in 0..20 {
                        queue.lock().unwrap().push(&format!("worker {worker}: {n}"));
                    }
                })
            })
            .collect();
        for worker in workers {
            worker.join().unwrap();
        }
        let (lines, dropped) = queue.lock().unwrap().take();
        assert_eq!(dropped, 0);
        assert_eq!(lines.len(), 80);
        for worker in 0..4 {
            let actual: Vec<_> = lines
                .iter()
                .filter(|s| s.starts_with(&format!("worker {worker}:")))
                .cloned()
                .collect();
            let expected: Vec<_> = (0..20).map(|n| format!("worker {worker}: {n}")).collect();
            assert_eq!(actual, expected);
        }
    }
}
