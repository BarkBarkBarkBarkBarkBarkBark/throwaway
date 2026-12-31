# Engineering instructions

- Follow the project's closest guidance and agreed scope. Use upstream Superpowers for general engineering workflow; apply these standards alongside it.
- For substantial new functionality, discover-before-build and library evaluation are required before implementation. Check the codebase, standard library and installed dependencies. For public library candidates use Context7 MCP (`resolve-library-id`, then `query-docs`) when available, or upstream docs. Send only generic public queries, never private code, names, paths or secrets. Verify version, license, maintenance and fit. Prefer reuse with minimal glue. Before building a replacement, name the closest option and the concrete gap. Skip research for trivial edits.
- Record the decision in the PR or a short review note. Cite evaluated alternatives with source links and versions, actual checks and limitations. Explain any substantial custom code with a concrete gap and why the smallest adapter is insufficient. Do not substitute size quotas for review.
- Keep analytical pipelines concise and readable. Show scientific intent, units, assumptions and named operations in order. Keep validated details in readable, typed, reusable source modules with tests for known results and failures. Review both layers.
- Use GitHub CLI (`gh`) for GitHub operations. For repository discovery, apply `discover-before-build`; no GitHub MCP connection is required.
- Start with explicit component ownership and one authoritative writer per resource. Keep core logic independent of presentation and transport. Distinguish planned and working capabilities.
- Preserve public contracts by default. Get approval for material contract or architecture changes, sensitive data transfers, destructive operations, and new infrastructure costs.
- Test the real behavior, including a meaningful failure case, and report the checks actually run. Match documentation to active behavior, not intent.
- Keep credentials, private source, local paths and personal data out of shared configuration. Discovery is not permission to execute.
- Load only the relevant specialist skill. Use project registries and lockfiles for technology choices; preferences are not required dependencies.
