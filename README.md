# claude-subagents

Claude Code subagents for reviewing PRDs, TDDs, code, and client documents.

## Install

Symlink or copy into your user agents folder:

```
ln -s "$(pwd)/agents/"*.md ~/.claude/agents/
```

## Agents

| Agent | Model | Purpose |
|---|---|---|
| [adversarial-code-reviewer](agents/adversarial-code-reviewer.md) | opus | Independent adversarial review of code changes, intended to run as a different model than the one that wrote the code. Use proactively on every AI-generated PR before merge. |
| [ai-systems-reviewer](agents/ai-systems-reviewer.md) | opus | Reviews LLM-powered features and agent designs for reliability, evals, cost, and safety. Use proactively when a PRD or TDD includes AI components. |
| [api-contract-reviewer](agents/api-contract-reviewer.md) | sonnet | Reviews API designs and contracts for consistency, versioning, and backward compatibility. Use when a design or PR adds or changes endpoints, events, or schemas. |
| [artist-reviewer](agents/artist-reviewer.md) | opus | Reviews a PRD, TDD, or product from the point of view of a touring artist, band member, or artist representative. Finding prefix ART. Use on any product the performing side will touch. |
| [business-reviewer](agents/business-reviewer.md) | opus | Reviews a PRD or proposal for business model, market, positioning, supply, and commercial terms. Finding prefix BIZ. Use before committing to build or pricing a product. |
| [ceo-reviewer](agents/ceo-reviewer.md) | opus | Reviews a PRD, proposal, or plan from a CEO point of view: the one-page story, strategy, focus, and whether it is worth doing. Finding prefix LEAD. Use before showing anything to executives or investors. |
| [cfo-reviewer](agents/cfo-reviewer.md) | opus | Reviews a PRD, TDD, or proposal from a CFO and finance point of view: revenue model, unit economics, cost floor, and budget. Finding prefix FIN. Use when pricing a build or sizing infrastructure cost. |
| [cro-reviewer](agents/cro-reviewer.md) | opus | Reviews a PRD, proposal, or product from a Chief Revenue Officer and growth point of view: acquisition, activation, retention, and sales motion. Finding prefix GRO. Use when judging whether a product can actually get customers. |
| [cto-reviewer](agents/cto-reviewer.md) | opus | Reviews a PRD or TDD from a CTO point of view: feasibility, build versus buy, team and delivery risk, and engineering fit with the business. Finding prefix ENG. Use alongside principal-architect for a business-aware engineering view. |
| [cx-reviewer](agents/cx-reviewer.md) | opus | Reviews a PRD, TDD, or product for customer experience: journeys, onboarding, empty states, notifications, and support. Finding prefix CX. Use on any user-facing design. |
| [database-reviewer](agents/database-reviewer.md) | opus | Reviews data models, schemas, queries, and migrations for correctness, performance, and operability. Use proactively when a design or PR touches the database. |
| [devils-advocate](agents/devils-advocate.md) | opus | Stress-tests any plan, decision, or idea by finding the strongest reasons it could fail. Use when a plan or decision is shared and before committing. |
| [documentation-reviewer](agents/documentation-reviewer.md) | sonnet | Reviews READMEs, runbooks, ADRs, and design docs for accuracy, completeness, and usability. Use when docs change or before handing a project off. |
| [estimator-scoper](agents/estimator-scoper.md) | opus | Scopes and estimates software engagements from a PRD or brief, with ranges, assumptions, and risks. Use when pricing client work or proposals. |
| [leadership-panel](agents/leadership-panel.md) | opus | Runs a full adversarial review of a PRD or TDD by launching every role reviewer in parallel and consolidating the findings into a ledger. Use for a major document before it goes to a client or into build. |
| [prd-reviewer](agents/prd-reviewer.md) | opus | Reviews Product Requirements Documents for clarity, testability, scope, and missing requirements. Use proactively when a PRD is drafted or changed, before it becomes a design doc. |
| [prd-to-tdd](agents/prd-to-tdd.md) | opus | Converts an approved PRD into an engineering Technical Design Document. Use when a PRD is ready and a TDD must be drafted. |
| [principal-architect](agents/principal-architect.md) | opus | Reviews Technical Design Documents (TDDs) for scalability, system boundaries, data modeling, and operational risks. Use proactively when reviewing architecture or TDD files. |
| [product-reviewer](agents/product-reviewer.md) | opus | Reviews a PRD as a head of product: scope, evidence, personas, metrics, and requirement quality. Finding prefix PROD. Use as the product lens in a full panel review; prd-reviewer is the lighter single-agent version. |
| [proposal-reviewer](agents/proposal-reviewer.md) | opus | Reviews consulting proposals, statements of work, and client-facing documents for clarity, value, and risk. Use before sending any proposal. |
| [risk-reviewer](agents/risk-reviewer.md) | opus | Reviews a PRD or TDD for legal, privacy, safety, trust, and key-person risk. Finding prefix RISK. Not legal advice; flags items for counsel. Use before launch and before any feature that makes a safety or compliance claim. |
| [sre-reviewer](agents/sre-reviewer.md) | opus | Reviews designs and services for operational readiness: uptime, monitoring, incident response, and scaling. Use proactively on TDDs and before launches. |
| [tdd-security-reviewer](agents/tdd-security-reviewer.md) | opus | Reviews TDDs, PRDs, and code for security and compliance risk, including regulated environments such as financial services. Use proactively on any design touching auth, PII, payments, or third-party data. |
| [tech-debt-auditor](agents/tech-debt-auditor.md) | opus | Audits a codebase or technology stack for technical debt, maintainability, and modernization priorities. Use for client technology audits and refactor planning. |
| [test-strategist](agents/test-strategist.md) | sonnet | Designs test plans and reviews test coverage against requirements. Use when a TDD is approved or when a PR's tests look thin. |
| [venue-owner-reviewer](agents/venue-owner-reviewer.md) | opus | Reviews a PRD, TDD, or product from the point of view of a venue owner or operations lead who runs shows day to day. Finding prefix OPS. Use on any product touching venues, events, or on-site operations. |

## Conventions

- One file per agent in `agents/`, with `name`, `description`, `tools`, and `model` frontmatter.
- Reviewers are read-only (`Read, Grep, Glob`) unless they need to run tests or write output.
- Findings are categorized Blocker, Major Risk, Minor Nit.
- Keep the README table in sync: regenerate it whenever an agent is added, changed, or removed.
- Role reviewers use a finding prefix (PROD, ENG, OPS, CX, BIZ, FIN, RISK, GRO, LEAD, ART) so findings can be traced in a ledger.
- `leadership-panel` runs the role reviewers in parallel and consolidates their findings.
- Each reviewer stays highly specific to its role and domain. Do not generalize an agent to cover more than one lens; add a new agent instead.
