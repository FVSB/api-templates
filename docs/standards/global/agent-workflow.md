# Agent Workflow Standard

This standard defines how AI coding agents must work with this template.

## Start With Codegraph

Agents must consult Codegraph before planning or editing code.

Use the smallest Codegraph query that answers the question:

- `codegraph_context`: default first call for features, bugs, architecture questions, and refactors
- `codegraph_search`: find a known symbol by name
- `codegraph_trace`: trace how one symbol or flow reaches another
- `codegraph_callers` / `codegraph_callees`: inspect direct dependencies
- `codegraph_impact`: estimate blast radius before changing shared behavior
- `codegraph_files`: inspect directory structure
- `codegraph_status`: verify index readiness or pending sync

If `.codegraph/` is missing or stale, rebuild or refresh the local index before relying on raw text search. Do not commit `.codegraph/`; it is generated local state.

Agents must record the relevant Codegraph findings before making changes. A brief statement is enough when the change is narrow.

## Spec-Driven Development

Use Spec-Driven Development for non-trivial work. As of June 2026, this template standardizes on GitHub Spec Kit / Specify for formal SDD workflows.

Default workflow:

1. Specify the intended behavior and success criteria.
2. Plan the technical approach and affected interfaces.
3. Break the plan into implementation tasks.
4. Implement against the spec and plan.
5. Verify with focused tests or checks.

When the repository has not been initialized for Spec Kit and the work needs formal SDD artifacts, initialize it with the Codex integration:

```powershell
specify init . --integration codex --integration-options="--skills"
```

If agent-tool checks block initialization in a prepared environment, use the documented Spec Kit option for skipping agent tool detection:

```powershell
specify init . --integration codex --integration-options="--skills" --ignore-agent-tools
```

After initialization, keep project governance in `.specify/memory/constitution.md` aligned with this standard and the standards index.

Small mechanical changes may skip formal Spec Kit artifacts when all of the following are true:

- the expected behavior is already obvious;
- no public API, persistence, security, or architecture decision changes;
- the agent states why the change is trivial;
- verification is still performed or a clear reason is given.

## Required Working Order

For implementation work:

1. Read `AGENTS.md` and `docs/standards/index.yml`.
2. Consult Codegraph for the relevant code area.
3. Read the matching standards documents.
4. Produce or update SDD artifacts when the change is non-trivial.
5. Make focused changes that follow existing architecture.
6. Run the smallest meaningful validation set.
7. Report changed files, verification, and any remaining risk.

## Rule Extension Convention

Rules live under `docs/standards/<category>/<rule-name>.md`.

When adding a rule:

- write it as an actionable standard with concrete requirements;
- add it to `docs/standards/index.yml`;
- link it from `AGENTS.md` if it affects agent behavior;
- update `.specify/memory/constitution.md` if Spec Kit is initialized and the rule changes project principles.

Use these categories unless a new one is clearly needed:

- `api`
- `architecture`
- `database`
- `global`
- `python`
- `testing`

Rules should describe required behavior, exceptions, and validation. Avoid vague preferences that cannot be checked during review.
