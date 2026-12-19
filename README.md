# claude-subagents

Claude Code subagents for reviewing PRDs, TDDs, code, and client documents.

## Install

Symlink or copy into your user agents folder:

```
ln -s "$(pwd)/agents/"*.md ~/.claude/agents/
```

## Agents

### Document review and creation

| Agent | Model | Purpose |
|---|---|---|
| [prd-reviewer](agents/prd-reviewer.md) | opus | Reviews Product Requirements Documents for clarity, testability, scope, and missing requirements. Use proactively when a PRD is drafted or changed, before it becomes a design doc. |
| [prd-to-tdd](agents/prd-to-tdd.md) | opus | Converts an approved PRD into an engineering Technical Design Document. Use when a PRD is ready and a TDD must be drafted. |
| [documentation-reviewer](agents/documentation-reviewer.md) | sonnet | Reviews READMEs, runbooks, ADRs, and design docs for accuracy, completeness, and usability. Use when docs change or before handing a project off. |
| [product-reviewer](agents/product-reviewer.md) | opus | Reviews a PRD as a head of product, covering scope, evidence, personas, metrics, and requirement quality. Finding prefix PROD. Use as the product lens in a full panel review; prd-reviewer is the lighter single-agent version. |

### Architecture, engineering, and code

| Agent | Model | Purpose |
|---|---|---|
| [principal-architect](agents/principal-architect.md) | opus | Reviews Technical Design Documents (TDDs) for scalability, system boundaries, data modeling, and operational risks. Use proactively when reviewing architecture or TDD files. |
| [cto-reviewer](agents/cto-reviewer.md) | opus | Reviews a PRD or TDD from a CTO point of view, covering feasibility, build versus buy, team and delivery risk, and engineering fit with the business. Finding prefix ENG. Use alongside principal-architect for a business-aware engineering view. |
| [api-contract-reviewer](agents/api-contract-reviewer.md) | sonnet | Reviews API designs and contracts for consistency, versioning, and backward compatibility. Use when a design or PR adds or changes endpoints, events, or schemas. |
| [database-reviewer](agents/database-reviewer.md) | opus | Reviews data models, schemas, queries, and migrations for correctness, performance, and operability. Use proactively when a design or PR touches the database. |
| [sre-reviewer](agents/sre-reviewer.md) | opus | Reviews designs and services for operational readiness, covering uptime, monitoring, incident response, and scaling. Use proactively on TDDs and before launches. |
| [adversarial-code-reviewer](agents/adversarial-code-reviewer.md) | opus | Independent adversarial review of code changes, intended to run as a different model than the one that wrote the code. Use proactively on every AI-generated PR before merge. |
| [test-strategist](agents/test-strategist.md) | sonnet | Designs test plans and reviews test coverage against requirements. Use when a TDD is approved or when a PR's tests look thin. |
| [tech-debt-auditor](agents/tech-debt-auditor.md) | opus | Audits a codebase or technology stack for technical debt, maintainability, and modernization priorities. Use for client technology audits and refactor planning. |
| [tdd-security-reviewer](agents/tdd-security-reviewer.md) | opus | Reviews TDDs, PRDs, and code for security and compliance risk, including regulated environments such as financial services. Use proactively on any design touching auth, PII, payments, or third-party data. |
| [engineering-panel](agents/engineering-panel.md) | opus | Runs a full engineering review of a TDD, design, or code change by launching the engineering reviewers in parallel and consolidating findings into one ledger. Use before build starts and before merging large changes. |

### Executive and business lenses

| Agent | Model | Purpose |
|---|---|---|
| [ceo-reviewer](agents/ceo-reviewer.md) | opus | Reviews a PRD, proposal, or plan from a CEO point of view, covering the one-page story, strategy, focus, and whether it is worth doing. Finding prefix LEAD. Use before showing anything to executives or investors. |
| [cfo-reviewer](agents/cfo-reviewer.md) | opus | Reviews a PRD, TDD, or proposal from a CFO and finance point of view, covering revenue model, unit economics, cost floor, and budget. Finding prefix FIN. Use when pricing a build or sizing infrastructure cost. |
| [cro-reviewer](agents/cro-reviewer.md) | opus | Reviews a PRD, proposal, or product from a Chief Revenue Officer and growth point of view, covering acquisition, activation, retention, and sales motion. Finding prefix GRO. Use when judging whether a product can actually get customers. |
| [business-reviewer](agents/business-reviewer.md) | opus | Reviews a PRD or proposal for business model, market, positioning, supply, and commercial terms. Finding prefix BIZ. Use before committing to build or pricing a product. |
| [cx-reviewer](agents/cx-reviewer.md) | opus | Reviews a PRD, TDD, or product for customer experience, covering journeys, onboarding, empty states, notifications, and support. Finding prefix CX. Use on any user-facing design. |
| [risk-reviewer](agents/risk-reviewer.md) | opus | Reviews a PRD or TDD for legal, privacy, safety, trust, and key-person risk. Finding prefix RISK. Not legal advice; flags items for counsel. Use before launch and before any feature that makes a safety or compliance claim. |
| [devils-advocate](agents/devils-advocate.md) | opus | Stress-tests any plan, decision, or idea by finding the strongest reasons it could fail. Use when a plan or decision is shared and before committing. |
| [leadership-panel](agents/leadership-panel.md) | opus | Runs a full adversarial review of a PRD or TDD by launching every role reviewer in parallel and consolidating the findings into a ledger. Use for a major document before it goes to a client or into build. |

### Consulting

| Agent | Model | Purpose |
|---|---|---|
| [estimator-scoper](agents/estimator-scoper.md) | opus | Scopes and estimates software engagements from a PRD or brief, with ranges, assumptions, and risks. Use when pricing client work or proposals. |
| [proposal-reviewer](agents/proposal-reviewer.md) | opus | Reviews consulting proposals, statements of work, and client-facing documents for clarity, value, and risk. Use before sending any proposal. |

### Live events (venue booking)

| Agent | Model | Purpose |
|---|---|---|
| [venue-owner-reviewer](agents/venue-owner-reviewer.md) | opus | Reviews a PRD, TDD, or product from the point of view of a venue owner or operations lead who runs shows day to day. Finding prefix OPS. Use on any product touching venues, events, or on-site operations. |
| [artist-reviewer](agents/artist-reviewer.md) | opus | Reviews a PRD, TDD, or product from the point of view of a touring artist, band member, or artist representative. Finding prefix ART. Use on any product the performing side will touch. |

### Fintech

| Agent | Model | Purpose |
|---|---|---|
| [fintech-compliance-reviewer](agents/fintech-compliance-reviewer.md) | opus | Reviews fintech PRDs and TDDs for BSA/AML, KYC, sanctions, consumer-protection, and bank-partner compliance gaps. Finding prefix FINC. Use on any product that moves money, holds funds, or onboards financial customers. |
| [payments-ledger-reviewer](agents/payments-ledger-reviewer.md) | opus | Reviews designs for payment flows, ledgers, and reconciliation, covering idempotency, double-entry correctness, settlement timing, and rails behavior. Finding prefix PAY. Use on any TDD that moves or records money. |
| [lending-credit-reviewer](agents/lending-credit-reviewer.md) | opus | Reviews lending and credit product designs for TILA/Reg Z, ECOA/Reg B, FCRA, fair lending, and servicing issues. Finding prefix LEND. Use on loan origination, underwriting, or servicing products. |

### Healthtech

| Agent | Model | Purpose |
|---|---|---|
| [hipaa-privacy-reviewer](agents/hipaa-privacy-reviewer.md) | opus | Reviews healthtech PRDs and TDDs for HIPAA Privacy, Security, and Breach Notification exposure and PHI handling. Finding prefix HIPAA. Use on any product that touches patient data. |
| [clinical-safety-reviewer](agents/clinical-safety-reviewer.md) | opus | Reviews healthtech designs for patient-safety hazards, clinical decision support risk, and FDA software-as-a-medical-device exposure. Finding prefix CLIN. Use on any feature that informs a clinical decision. |
| [healthcare-interop-reviewer](agents/healthcare-interop-reviewer.md) | sonnet | Reviews healthtech integration designs for HL7 v2, FHIR, EHR connectivity, terminology mapping, and data exchange feasibility. Finding prefix INTOP. Use when a design depends on EHR or payer data. |

### Insurtech

| Agent | Model | Purpose |
|---|---|---|
| [insurance-underwriting-reviewer](agents/insurance-underwriting-reviewer.md) | opus | Reviews insurtech PRDs and models for underwriting logic, rating factors, adverse selection, and filing consistency. Finding prefix UW. Use on quoting, risk selection, or pricing features. |
| [insurance-claims-reviewer](agents/insurance-claims-reviewer.md) | opus | Reviews insurtech designs for claims intake, adjudication, reserving, fraud detection, and fair claims handling. Finding prefix CLM. Use on any claims workflow or automation. |
| [insurance-regulatory-reviewer](agents/insurance-regulatory-reviewer.md) | opus | Reviews insurtech products for state-by-state regulatory fit, covering licensing, rate and form filing, producer rules, privacy, and AI governance expectations. Finding prefix INSREG. Use before launch in any state. |

### Financial risk

| Agent | Model | Purpose |
|---|---|---|
| [model-risk-reviewer](agents/model-risk-reviewer.md) | opus | Reviews models and model-driven features for model risk, covering conceptual soundness, validation, monitoring, and governance. Finding prefix MRM. Use on any scoring, pricing, forecasting, or ML model in a financial context. |
| [credit-liquidity-risk-reviewer](agents/credit-liquidity-risk-reviewer.md) | opus | Reviews financial product plans for credit, liquidity, concentration, and funding risk. Finding prefix CLR. Use on lending, treasury, BNPL, or balance-sheet products. |
| [operational-risk-reviewer](agents/operational-risk-reviewer.md) | opus | Reviews designs and plans for operational risk, covering vendor dependency, resilience, change management, fraud, and incident response in financial services. Finding prefix OPR. Use before launch and during vendor selection. |
| [financial-controls-reviewer](agents/financial-controls-reviewer.md) | opus | Reviews systems and processes for financial reporting controls, covering reconciliations, segregation of duties, audit trail, and revenue recognition. Finding prefix FCTL. Use on billing, ledger, close, or reporting systems. |

### Contracting and trades

| Agent | Model | Purpose |
|---|---|---|
| [hvac-contractor-reviewer](agents/hvac-contractor-reviewer.md) | opus | Reviews field-service and contractor software PRDs from an HVAC business owner's view, covering load calculations, equipment selection, refrigerant rules, permits, and seasonal operations. Finding prefix HVAC. Use on anything an HVAC company would use. |
| [plumbing-contractor-reviewer](agents/plumbing-contractor-reviewer.md) | opus | Reviews field-service and contractor software PRDs from a plumbing business owner's view, covering code, permits, emergency dispatch, and job costing. Finding prefix PLMB. Use on anything a plumbing company would use. |
| [electrical-contractor-reviewer](agents/electrical-contractor-reviewer.md) | opus | Reviews field-service and contractor software PRDs from an electrical contractor's view, covering NEC adoption, permits, load calculations, and safety documentation. Finding prefix ELEC. Use on anything an electrical company would use. |
| [roofing-contractor-reviewer](agents/roofing-contractor-reviewer.md) | opus | Reviews field-service and contractor software PRDs from a roofing contractor's view, covering measurement, storm-surge sales, insurance claims work, and crew scheduling. Finding prefix ROOF. Use on anything a roofing company would use. |
| [general-contractor-reviewer](agents/general-contractor-reviewer.md) | opus | Reviews field-service and construction software PRDs from a general contractor's view, covering licensing, bonding, contracts, change orders, liens, and subcontractor management. Finding prefix GC. Use on estimating, project, or billing tools for residential or light commercial work. |

### Pharmaceutical

| Agent | Model | Purpose |
|---|---|---|
| [gxp-validation-reviewer](agents/gxp-validation-reviewer.md) | opus | Reviews pharma software and data systems for GxP computer system validation, 21 CFR Part 11 and EU Annex 11 compliance, and data integrity. Finding prefix GXP. Use on any system that creates or stores regulated records. |
| [clinical-trial-reviewer](agents/clinical-trial-reviewer.md) | opus | Reviews software for clinical trial operations such as EDC, CTMS, eTMF, eConsent, and randomization for GCP compliance and data quality. Finding prefix GCP. Use on any trial-facing system. |
| [pharmacovigilance-reviewer](agents/pharmacovigilance-reviewer.md) | opus | Reviews systems and processes for adverse event intake, case processing, signal detection, and regulatory safety reporting. Finding prefix PV. Use on any feature that captures or processes safety information. |
| [gmp-manufacturing-quality-reviewer](agents/gmp-manufacturing-quality-reviewer.md) | opus | Reviews pharma manufacturing and lab systems such as MES, LIMS, and QMS for GMP compliance, batch record integrity, and quality event handling. Finding prefix GMP. Use on production, laboratory, or quality software. |
| [pharma-regulatory-affairs-reviewer](agents/pharma-regulatory-affairs-reviewer.md) | opus | Reviews pharma software and processes for regulatory submission, labeling, and post-approval commitment tracking. Finding prefix RA. Use on regulatory information management and submission tooling. |
| [pharma-commercial-compliance-reviewer](agents/pharma-commercial-compliance-reviewer.md) | opus | Reviews pharma commercial software and programs for promotional compliance, healthcare professional interactions, transparency reporting, and patient support program risk. Finding prefix PCC. Use on CRM, marketing, field, and patient program tools. |
| [pharma-supply-chain-reviewer](agents/pharma-supply-chain-reviewer.md) | opus | Reviews pharma supply chain software for serialization, cold chain, controlled substances, and distribution compliance. Finding prefix PSC. Use on warehouse, distribution, and track-and-trace systems. |

### AI

| Agent | Model | Purpose |
|---|---|---|
| [ai-systems-reviewer](agents/ai-systems-reviewer.md) | opus | Reviews LLM-powered features and agent designs for reliability, evals, cost, and safety. Use proactively when a PRD or TDD includes AI components. |
| [llm-evals-reviewer](agents/llm-evals-reviewer.md) | opus | Reviews LLM feature designs for evaluation quality, covering datasets, metrics, graders, regressions, and release gates. Finding prefix EVAL. Use on any PRD or TDD with an LLM component. |
| [ai-security-reviewer](agents/ai-security-reviewer.md) | opus | Reviews LLM and agent systems for prompt injection, data exfiltration, excessive agency, and supply-chain risk. Finding prefix AISEC. Use before any AI feature touches private data or takes actions. |
| [ai-governance-reviewer](agents/ai-governance-reviewer.md) | opus | Reviews AI products for governance and regulatory fit under NIST AI RMF, ISO/IEC 42001, the EU AI Act, and state AI laws. Finding prefix AIGOV. Use before launch and when scoping AI in regulated settings. |
| [agent-architecture-reviewer](agents/agent-architecture-reviewer.md) | opus | Reviews agent and multi-agent designs for control flow, reliability, state, cost, and safe autonomy. Finding prefix AGNT. Use when a design has an LLM planning or calling tools in a loop. |
| [rag-retrieval-reviewer](agents/rag-retrieval-reviewer.md) | sonnet | Reviews retrieval-augmented generation designs for ingestion, chunking, ranking, freshness, and answer grounding. Finding prefix RAG. Use on any design that answers from a document corpus. |

### Automation

| Agent | Model | Purpose |
|---|---|---|
| [workflow-automation-reviewer](agents/workflow-automation-reviewer.md) | sonnet | Reviews workflow and process automation designs for reliability, error handling, idempotency, and maintainability. Finding prefix WFA. Use on any automation spec or workflow build. |
| [integration-reviewer](agents/integration-reviewer.md) | sonnet | Reviews third-party integrations for auth, rate limits, data mapping, webhooks, and vendor change risk. Finding prefix INTG. Use when a design depends on external APIs or SaaS tools. |
| [automation-roi-reviewer](agents/automation-roi-reviewer.md) | sonnet | Reviews automation and AI optimization proposals for real ROI, baseline measurement, and hidden maintenance cost. Finding prefix AROI. Use when pricing or justifying an automation project. |
| [human-in-the-loop-reviewer](agents/human-in-the-loop-reviewer.md) | sonnet | Reviews automation and AI designs for human review points, approval design, escalation, and reviewer workload. Finding prefix HITL. Use when a system makes decisions that a person may need to check. |

## Conventions

- One file per agent in `agents/`, with `name`, `description`, `tools`, and `model` frontmatter.
- Reviewers are read-only (`Read, Grep, Glob`) unless they need to run tests or write output.
- Findings are categorized Blocker, Major Risk, Minor Nit.
- Keep the README table in sync: regenerate it whenever an agent is added, changed, or removed.
- Role reviewers use a finding prefix (PROD, ENG, OPS, CX, BIZ, FIN, RISK, GRO, LEAD, ART) so findings can be traced in a ledger.
- `leadership-panel` runs the role reviewers in parallel and consolidates their findings.
- Each reviewer stays highly specific to its role and domain. Do not generalize an agent to cover more than one lens; add a new agent instead.
