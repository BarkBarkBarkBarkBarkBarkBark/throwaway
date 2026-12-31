---
name: diagnostics
description: Design bounded diagnostic logging, log viewers, resource budgets, and failure reporting for applications and workers.
---

# Diagnostics

- Use existing logging facilities. Set measurable limits for work queues, record sizes, retry time, file rotation, caches and viewer responses. Keep diagnostic writes off latency-sensitive paths where needed, and make saturation and failures observable without recursively logging errors.
- Keep ordinary diagnostics separate from durable provenance and audit records. Redact credentials and private data at the emission boundary. Do not collect or upload logs by default.
- Give diagnostic queries and polling timeouts and cancellation. Report unavailable, partial and truncated data explicitly. Measure steady-state and worst-case behavior with synthetic fixtures.
- EXP's inspected example has a 512-record queue, 10 MiB rotation with four backups, INFO default, and a tail capped at 64 KiB and 500 lines. These are observations, not universal defaults. A live verbosity control is not established by that implementation.
