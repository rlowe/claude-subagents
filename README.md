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

### Architecture, engineering, and code

| Agent | Model | Purpose |
|---|---|---|
| [engineering-panel](agents/engineering-panel.md) | opus | Runs a full engineering review of a TDD, design, or code change by launching the engineering reviewers in parallel and consolidating findings into one ledger. Use before build starts and before merging large changes. |
| [principal-architect](agents/principal-architect.md) | opus | Reviews Technical Design Documents (TDDs) for scalability, system boundaries, data modeling, and operational risks. Use proactively when reviewing architecture or TDD files. |
| [api-contract-reviewer](agents/api-contract-reviewer.md) | sonnet | Reviews API designs and contracts for consistency, versioning, and backward compatibility. Use when a design or PR adds or changes endpoints, events, or schemas. |
| [database-reviewer](agents/database-reviewer.md) | opus | Reviews data models, schemas, queries, and migrations for correctness, performance, and operability. Use proactively when a design or PR touches the database. |
| [sre-reviewer](agents/sre-reviewer.md) | opus | Reviews designs and services for operational readiness, covering uptime, monitoring, incident response, and scaling. Use proactively on TDDs and before launches. |
| [adversarial-code-reviewer](agents/adversarial-code-reviewer.md) | opus | Independent adversarial review of code changes, intended to run as a different model than the one that wrote the code. Use proactively on every AI-generated PR before merge. |
| [test-strategist](agents/test-strategist.md) | sonnet | Designs test plans and reviews test coverage against requirements. Use when a TDD is approved or when a PR's tests look thin. |
| [tech-debt-auditor](agents/tech-debt-auditor.md) | opus | Audits a codebase or technology stack for technical debt, maintainability, and modernization priorities. Use for client technology audits and refactor planning. |
| [tdd-security-reviewer](agents/tdd-security-reviewer.md) | opus | Reviews TDDs, PRDs, and code for security and compliance risk, including regulated environments such as financial services. Use proactively on any design touching auth, PII, payments, or third-party data. |

### Consulting

| Agent | Model | Purpose |
|---|---|---|
| [estimator-scoper](agents/estimator-scoper.md) | opus | Scopes and estimates software engagements from a PRD or brief, with ranges, assumptions, and risks. Use when pricing client work or proposals. |
| [proposal-reviewer](agents/proposal-reviewer.md) | opus | Reviews consulting proposals, statements of work, and client-facing documents for clarity, value, and risk. Use before sending any proposal. |
| [devils-advocate](agents/devils-advocate.md) | opus | Stress-tests any plan, decision, or idea by finding the strongest reasons it could fail. Use when a plan or decision is shared and before committing. |

### Live events (venue booking) role reviewers

| Agent | Model | Purpose |
|---|---|---|
| [leadership-panel](agents/leadership-panel.md) | opus | Runs a full adversarial review of a live-events PRD or TDD by launching every role reviewer in parallel and consolidating the findings into a ledger. Use for a major document before it goes to a client or into build. |
| [product-reviewer](agents/product-reviewer.md) | opus | Adversarial Product reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Product perspective. |
| [engineering-reviewer](agents/engineering-reviewer.md) | opus | Adversarial Engineering reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Engineering perspective. |
| [venue-operations-reviewer](agents/venue-operations-reviewer.md) | opus | Adversarial Venue Operations reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Venue Operations perspective. |
| [customer-experience-reviewer](agents/customer-experience-reviewer.md) | opus | Adversarial Customer Experience reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Customer Experience perspective. |
| [business-reviewer](agents/business-reviewer.md) | opus | Adversarial Business reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Business perspective. |
| [finance-reviewer](agents/finance-reviewer.md) | opus | Adversarial Finance reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Finance perspective. |
| [risk-reviewer](agents/risk-reviewer.md) | opus | Adversarial Risk reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Risk perspective. |
| [growth-reviewer](agents/growth-reviewer.md) | opus | Adversarial Growth reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Growth perspective. |
| [leadership-reviewer](agents/leadership-reviewer.md) | opus | Adversarial Leadership reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Leadership perspective. |
| [artist-reviewer](agents/artist-reviewer.md) | opus | Adversarial Artist reviewer for live-events PRDs and supporting design docs. Use when reviewing a PRD, TDD or design document from the Artist perspective. |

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

### Contracting and trades (software for contractor businesses)

| Agent | Model | Purpose |
|---|---|---|
| [hvac-contractor-reviewer](agents/hvac-contractor-reviewer.md) | opus | Reviews field-service and contractor software PRDs from an HVAC business owner's view, covering load calculations, equipment selection, refrigerant rules, permits, and seasonal operations. Finding prefix HVAC. Use on anything an HVAC company would use. |
| [plumbing-contractor-reviewer](agents/plumbing-contractor-reviewer.md) | opus | Reviews field-service and contractor software PRDs from a plumbing business owner's view, covering code, permits, emergency dispatch, and job costing. Finding prefix PLMB. Use on anything a plumbing company would use. |
| [electrical-contractor-reviewer](agents/electrical-contractor-reviewer.md) | opus | Reviews field-service and contractor software PRDs from an electrical contractor's view, covering NEC adoption, permits, load calculations, and safety documentation. Finding prefix ELEC. Use on anything an electrical company would use. |
| [roofing-contractor-reviewer](agents/roofing-contractor-reviewer.md) | opus | Reviews field-service and contractor software PRDs from a roofing contractor's view, covering measurement, storm-surge sales, insurance claims work, and crew scheduling. Finding prefix ROOF. Use on anything a roofing company would use. |
| [general-contractor-reviewer](agents/general-contractor-reviewer.md) | opus | Reviews field-service and construction software PRDs from a general contractor's view, covering licensing, bonding, contracts, change orders, liens, and subcontractor management. Finding prefix GC. Use on estimating, project, or billing tools for residential or light commercial work. |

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

### Domain panels

| Agent | Model | Purpose |
|---|---|---|
| [fintech-panel](agents/fintech-panel.md) | opus | Runs a full fintech review of a fintech PRD or TDD by launching the fintech reviewers in parallel and consolidating findings into one ledger. Use before build starts and before launch. |
| [healthtech-panel](agents/healthtech-panel.md) | opus | Runs a full healthtech review of a healthtech PRD or TDD by launching the healthtech reviewers in parallel and consolidating findings into one ledger. Use before build starts and before launch. |
| [insurtech-panel](agents/insurtech-panel.md) | opus | Runs a full insurtech review of an insurtech PRD or TDD by launching the insurtech reviewers in parallel and consolidating findings into one ledger. Use before build starts and before launch. |
| [financial-risk-panel](agents/financial-risk-panel.md) | opus | Runs a full financial risk review of a financial product plan, risk framework, or system design by launching the financial risk reviewers in parallel and consolidating findings into one ledger. Use before build starts and before launch. |
| [pharma-panel](agents/pharma-panel.md) | opus | Runs a full pharmaceutical review of a pharmaceutical PRD or TDD by launching the pharmaceutical reviewers in parallel and consolidating findings into one ledger. Use before build starts and before launch. |
| [contracting-panel](agents/contracting-panel.md) | opus | Runs a full contracting and trades review of a PRD or TDD for software used by contractor businesses by launching the contracting and trades reviewers in parallel and consolidating findings into one ledger. Use before build starts and before launch. |
| [ai-panel](agents/ai-panel.md) | opus | Runs a full AI review of an AI-powered product, PRD, or TDD by launching the AI reviewers in parallel and consolidating findings into one ledger. Use before build starts and before launch. |
| [automation-panel](agents/automation-panel.md) | opus | Runs a full automation review of an automation or workflow design, PRD, or TDD by launching the automation reviewers in parallel and consolidating findings into one ledger. Use before build starts and before launch. |

## Conventions

- One file per agent in `agents/`, with `name`, `description`, `tools`, and `model` frontmatter.
- Reviewers are read-only (`Read, Grep, Glob`) unless they need to run tests or write output.
- Findings are categorized Blocker, Major Risk, Minor Nit.
- Keep the README table in sync: regenerate it whenever an agent is added, changed, or removed.
- Role reviewers use a finding prefix (PROD, ENG, OPS, CX, BIZ, FIN, RISK, GRO, LEAD, ART) so findings can be traced in a ledger.
- `leadership-panel` runs the role reviewers in parallel and consolidates their findings.
- Each reviewer stays highly specific to its role and domain. Do not generalize an agent to cover more than one lens; add a new agent instead.
- Domain panels (`*-panel`) launch the matching domain reviewers in parallel and consolidate findings; each panel honors the conditions in its reviewer list.
