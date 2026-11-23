# Post-hoc interruption-position sensitivity protocol

Date frozen: 2026-10-12. The initial one-position fault-injection outcome is already known; this extension is exploratory and cannot be treated as confirmatory.

Rerun the same source-pinned Q-REST-at and actual ReqTest CLI procedures from [`QREST_REQTEST_RECOVERY_PROTOCOL.md`](QREST_REQTEST_RECOVERY_PROTOCOL.md), changing only the single injected HTTP 503 position to requests 1, 2, 3, and 4 of the first four-item generation batch. Each case is an independent clean run against the same deterministic local stub. Recovery resumes/restarts after that one failure and must finish all four unique outputs.

Record total requests, successful responses, repeated successful case IDs, outputs persisted at interruption, and final recovered output count. No production inference, external network call, training, or cost is allowed. The result is a small control-flow robustness sweep for one pinned Q-REST-at implementation; it does not measure generation quality, provider behavior, other failure classes, or originality across the field.
