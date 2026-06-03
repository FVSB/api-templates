# Agent Working Agreement

This repository is an API template. Any coding agent working here must follow this agreement before planning or changing files.

## Mandatory First Step: Codegraph

Use Codegraph before making implementation decisions.

- Start with `codegraph_context` for feature, bug, architecture, or refactor work.
- Use `codegraph_search` for known symbol names.
- Use `codegraph_trace` for request, dependency, or execution flow questions.
- Use `codegraph_impact` or caller/callee queries before changing shared behavior.
- If Codegraph is not initialized, initialize or refresh it before continuing. Do not commit `.codegraph/`; it is local generated state.

State the relevant Codegraph findings in the plan or working notes before editing code.

## Spec-Driven Development

Use Spec-Driven Development for non-trivial work.

- Define the requested behavior before implementation.
- Use GitHub Spec Kit / Specify when a formal workflow is needed.
- Prefer the flow: spec, plan, tasks, implementation, verification.
- Keep specifications focused on what and why; put architecture and stack choices in the plan.
- For small mechanical fixes, the agent may skip full Spec Kit artifacts only after stating why the change is trivial.

When Spec Kit is initialized, keep project principles aligned with `.specify/memory/constitution.md`.

## Rule Sources

Read these standards before changing matching areas:

- `docs/standards/index.yml`
- `docs/standards/global/agent-workflow.md`
- `docs/standards/global/tech-stack.md`
- `docs/standards/architecture/hexagonal-patterns.md`
- Relevant API, Python, database, or testing standards under `docs/standards/`

## Adding More Rules

Add new conventions as Markdown files under `docs/standards/<category>/<rule-name>.md`, then register them in `docs/standards/index.yml`.

If a rule changes how agents work, link it from this file. If it changes project principles and Spec Kit is initialized, update `.specify/memory/constitution.md` as well.
