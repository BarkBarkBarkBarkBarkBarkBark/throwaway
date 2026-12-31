---
name: software-architecture
description: Define component boundaries, resource ownership, API and CLI contracts, and headless lifecycle for software changes.
---

# Software architecture

- Before changing a contract, identify component IDs, responsibilities, dependencies, affected callers, ownership, and a measurable acceptance check. Mark each capability planned, experimental or verified.
- Give each durable resource one authoritative writer. Let UI clients hold IDs and disposable views; define how stale reads, concurrent writes, and cancellation are handled.
- Start with a modular monolith and explicit boundaries. Separate pure computations and stores from HTTP/CLI/UI adapters. Keep domain operations usable headlessly; closing a window must not implicitly kill a backend that owns work.
- Use typed, versioned contracts with explicit failures and ownership of shutdown/cleanup. Keep API/CLI semantics aligned where both expose the same operation.
- Verify with an actual headless call, relevant consumer regression and a failure case. Document significant decisions, alternatives, and limitations; code and reproducible checks determine which parts are implemented.
