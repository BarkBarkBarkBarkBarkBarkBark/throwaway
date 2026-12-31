---
name: documentation
description: Document public interfaces, generate API and ownership references from source, and prevent stale or retired capabilities from appearing active.
---

# Documentation

- Keep explanations human-maintained and generate tables from authoritative sources such as registered operations, a real OpenAPI snapshot, and component ownership. Do not invent operation IDs or list a planned capability as active.
- Use deterministic generation and a CI check that fails on drift. Test a deliberately stale artifact and a retired item that must disappear from active docs. Include an actual contract or workflow check so a consistent set of files cannot mask broken behavior.
- Keep use and recovery instructions close to the code; link them from the catalog descriptor. TechDocs is an optional rendering surface, not the source. Record what changed, which checks passed, and what is still proposed.
