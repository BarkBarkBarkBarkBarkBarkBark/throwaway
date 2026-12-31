---
name: scientific-computing
description: Select numerical libraries or languages and validate reproducible scientific data processing, performance, and artifacts.
---

# Scientific computing

- Apply the analytical review standard in AGENTS.md. Read the pipeline aloud as a sequence of scientific operations. Check every exclusion, unit conversion and inference against the typed source and known-answer tests. Explain the choice of estimator and what missing data means.

- Reuse established numerical and domain libraries in the current ecosystem. Start with clear Python/NumPy/SciPy kernels where appropriate. Profile before moving hot paths to Rust; use C++ where an existing SDK or interoperability requires it. Verify native output against the reference and measure copying and memory, not just elapsed time.
- Preserve immutable source, units, precision, timestamps, identity and lineage. Record exact dependencies, inputs, parameters and runtime versions; distinguish caches from reproducible artifacts. Use bounded read windows and explicit behavior for gaps, cancellation and stale source.
- Set tolerances or exact invariants before testing. Use synthetic known cases and edge conditions, then verify the real API/workflow, persistence and reopening. Check dimensions, units, finiteness and failure cases. "Ran successfully" is not scientific validation.
- Use synthetic or explicitly approved public inputs. Do not index or share restricted recordings or participant data without authorization.
