# claude-subagents

92 Claude Code subagents and 11 slash-command panels for reviewing PRDs, TDDs, code, corporate policies, and client documents. Every reviewer is deliberately specific to one role or domain. Add a new agent instead of widening an existing one.

## Install

```
git clone https://github.com/rlowe/claude-subagents.git ~/Development/claude-subagents
~/Development/claude-subagents/install.sh
```

`install.sh` also adds a Claude Code `SessionStart` hook to `~/.claude/settings.json` (your other settings are kept, and the original is saved once as `settings.json.bak-subagents`). Each time you start Claude Code, the hook runs `git pull` (a merge) in this repo and re-runs the installer, so pushed changes and new agents arrive without a manual pull. Agents added that way likely load on the next start. If your clone has local commits, the hook merges the new commits in (it never resets, reverts, or rewrites history, and it stashes and restores uncommitted edits). Only a true merge conflict stops it: the merge is aborted so nothing is left half-done, and the reason goes to `claude-subagents-update.log` in `~/.claude`. Turn it off with `CLAUDE_SUBAGENTS_AUTOUPDATE=0 ./install.sh --no-hook` and delete the `claude-subagents-autoupdate` entry from `settings.json`. `install.sh` is safe to re-run. It symlinks every agent and command into `~/.claude`, removes links to files that were deleted from the repo, and adds one block to `~/.claude/CLAUDE.md`: when you ask for a review of a PRD, TDD, design doc, proposal, PR, or codebase, Claude runs the full `/doc-review-cycle` (Haiku, Sonnet, Opus) and edits the documents without asking. Say `dryrun` to run the same cycle with no edits to any document. Re-run `install.sh` after pulling new agents. Restart Claude Code, or run `/agents`, to load them.

To scope the install to one project instead, link `agents/` and `commands/` into that project's `.claude/` folder yourself.

Edits are the default, so keep a way back: Google Docs keep version history, and local documents should be in git.

## Use

**One reviewer.** Ask for it by name in the main session:

```
Use the database-reviewer agent on docs/TDD.md
```

You can also mention it directly, for example `@agent-sre-reviewer`, or run `/agents` to browse them.

**Automatic review (recommended).** Run `/doc-review` with the path. It reads the document, picks the relevant reviewers from whatever is installed, shows its selection, runs them in parallel, and writes one findings ledger to `docs/reviews/YYYY-MM-DD-<target>-review.md` in the target's repo (earlier reviews are never overwritten):

```
/doc-review docs/PRD.md
/doc-review docs/TDD.md focus on data and security
```

**Your staged workflow.** Write the PRD and its questions file in your main session. Then run the loop:

```
/doc-review-cycle docs/PRD.md questions=docs/QUESTIONS.md
```

That runs a Haiku pass, then a Sonnet pass, then an Opus pass. Each pass picks the relevant reviewers, runs one subagent per reviewer on that model, fixes the PRD where the fix is clear, and adds a question to the questions file where it needs your decision. The passes run one after another, and each later pass is adversarial against the earlier model's work. Its reviewers confirm, dispute, or refine every earlier finding, check the earlier edits for errors and invented facts, then report what was missed. The latest pass has the last word on disputes the document can settle. Disputes that turn on owner-only facts or decisions, need counsel, or would reverse a Blocker that two earlier passes confirmed become questions for you. Every override is listed in an Overrides section of the ledger and the final summary so you can scan and revert it. It stops early if a pass finds no Blocker or Major Risk and adds no questions.

When a review ends with open owner questions, it asks whether you want to answer them one at a time right then. Pass `ask=yes` or `ask=no` to skip that prompt. In `/doc-review-cycle` it asks only after the final pass.

To run a single pass by hand: `/doc-review docs/PRD.md model=sonnet questions=docs/QUESTIONS.md`. Reviews edit your documents by default. Say `dryrun` (for example `/doc-review docs/PRD.md dryrun`) for a review that makes no edits and writes only the ledger. In a dryrun this is an instruction, not a permission block, so `/doc-review` ends by running `git status` and reporting any file changed outside `docs/reviews/`.

**Revision guide.** Say `report` (for example `/doc-review-cycle docs/policies/data-classification.md report`) when you want a client-ready review of the document instead of changes to it. A report run is read-only like `dryrun`, runs the full Haiku, Sonnet, Opus cycle, and ends by creating a Google Doc titled `<document name>: review and revision guide` (in the target's folder when it is a Google Doc, otherwise at the top of your Drive; the Google Drive connector must be connected, and without it the guide falls back to `docs/reviews/YYYY-MM-DD-<name>-revision-guide.md`). It has three parts: a summary for leadership (verdict, must-fix list, decisions needed), a section-by-section revision guide with ready-to-paste wording, and questions for counsel. It contains no workflow detail such as models, reviewers, or finding IDs; that stays in the ledgers and the chat summary. Say `update the report` to refresh an existing guide in place.

Because edits are the default, Claude Code's default permission mode will ask you to approve each edit. To let reviews run without stopping, switch Claude Code to its accept-edits mode, or allow edits to your docs folders in your settings.

**Google Docs.** The target and the questions file can be Google Doc URLs. The coordinator reads them through the Google Docs connector (it must be connected in Claude Code), saves a markdown snapshot for the reviewers, and with `apply` makes small in-place edits to the doc. The ledger is saved to `docs/reviews/` in the current repository.

**Review prompts.** `/doc-review` sends each reviewer the prompt that fits the document: `prompts/prd-review.md` for PRDs and product documents, `prompts/architecture-review.md` for TDDs, designs, and codebases, and `prompts/policy-review.md` for policies, standards, and procedures. Edit those files to change what every reviewer is told. Your original prompts are kept verbatim in `prompts/examples/`. Pass your own prompt text in the arguments to override for one run.

**A fixed panel.** Run the matching slash command with the path to review:

```
/engineering-panel docs/TDD.md
/pharma-panel docs/PRD.md
/leadership-panel docs/PRD.md
```

A panel reads the target, launches the matching reviewers in parallel, merges duplicates, separates owner decisions from calls it can make, and writes a findings ledger (ID, theme, source findings, severity, status).

`/doc-review` reads agent descriptions at run time, so a new agent file is picked up with no other change; write each description to say when the agent applies. Panels are fixed lists you can use to force a set. They are slash commands and not subagents because a subagent likely cannot launch other subagents, while the main session can.

**Reading findings.** Each reviewer uses its own finding prefix (for example `OPS-3`, `HIPAA-2`). Severity is Blocker, Major Risk, or Minor Nit. Reviewers in regulated domains flag items for counsel and mark unverified rules as questions. They do not give legal advice.

## Typical workflows

| Situation | Run |
|---|---|
| New PRD, any product | `prd-reviewer`, then `/engineering-panel` once a TDD exists |
| Live-events or venue product | `/leadership-panel` on the PRD, then `/engineering-panel` on the TDD |
| Regulated domain | The matching domain panel on the PRD, then `/engineering-panel` on the TDD |
| Pricing client work | `estimator-scoper`, then `proposal-reviewer` before sending |
| Every AI-generated PR | `adversarial-code-reviewer`, ideally on a different model than the author |
| Client technology audit | `tech-debt-auditor`, then `/engineering-panel` on the codebase |
| Any plan or decision | `devils-advocate` |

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

### Policy, security program, and compliance

For corporate policies, standards, and procedures (classification and retention, AI risk, post-quantum posture, access, incident response, and so on). Use `/policy-panel` or let `/doc-review` pick them. These reviewers have `Write` only so they can save their findings file; they never edit the document under review.

| Agent | Model | Purpose |
|---|---|---|
| [policy-structure-reviewer](agents/policy-structure-reviewer.md) | opus | Reviews corporate policies, standards, and procedures for structure and enforceability, covering purpose, scope, roles, exceptions, and review cadence. Finding prefix POLS. Use on any policy document before approval. |
| [control-framework-mapping-reviewer](agents/control-framework-mapping-reviewer.md) | opus | Reviews policies and control statements for mapping to SOC 2, ISO/IEC 27001, NIST CSF, NIST 800-53, and similar frameworks. Finding prefix MAPC. Use when a policy must satisfy a named framework or audit. |
| [data-classification-retention-reviewer](agents/data-classification-retention-reviewer.md) | opus | Reviews Data Classification and Retention policies for classification scheme, handling rules, retention schedules, legal hold, and disposal. Finding prefix DCR. Use on classification, records, retention, and disposal policies. |
| [ai-risk-management-policy-reviewer](agents/ai-risk-management-policy-reviewer.md) | opus | Reviews corporate AI Risk Management policies against NIST AI RMF, ISO/IEC 42001, and the EU AI Act for governance, inventory, risk tiering, and lifecycle controls. Finding prefix AIRM. Use on AI governance and AI risk policies. |
| [ai-acceptable-use-policy-reviewer](agents/ai-acceptable-use-policy-reviewer.md) | opus | Reviews employee-facing AI acceptable use policies for approved tools, data allowed into AI, output review, shadow AI, and disclosure. Finding prefix AIAUP. Use on generative AI use rules for staff. |
| [post-quantum-crypto-reviewer](agents/post-quantum-crypto-reviewer.md) | opus | Reviews post-quantum cryptography plans and vendor posture documents for crypto inventory, migration roadmap, crypto agility, and harvest-now-decrypt-later exposure. Finding prefix PQC. Use on PQC readiness or vendor posture reviews. |
| [encryption-key-management-policy-reviewer](agents/encryption-key-management-policy-reviewer.md) | opus | Reviews encryption and key management policies for algorithm standards, key lifecycle, custody, rotation, and recovery. Finding prefix KEYM. Use on cryptography standards and key management policies. |
| [information-security-policy-reviewer](agents/information-security-policy-reviewer.md) | opus | Reviews top-level information security policies for governance, risk management, control domains, and alignment with ISO/IEC 27001 and SOC 2. Finding prefix ISP. Use on the master security policy. |
| [access-control-policy-reviewer](agents/access-control-policy-reviewer.md) | opus | Reviews access control and identity policies for least privilege, joiner-mover-leaver, privileged access, authentication, and access reviews. Finding prefix IAM. Use on identity and access management policies. |
| [incident-response-policy-reviewer](agents/incident-response-policy-reviewer.md) | opus | Reviews incident response and breach notification policies for severity, roles, communication, notification clocks, and testing. Finding prefix IRP. Use on incident response plans and policies. |
| [business-continuity-dr-policy-reviewer](agents/business-continuity-dr-policy-reviewer.md) | opus | Reviews business continuity and disaster recovery policies for impact analysis, recovery objectives, dependencies, and tested recovery. Finding prefix BCDR. Use on BCP and DR policies and plans. |
| [third-party-risk-policy-reviewer](agents/third-party-risk-policy-reviewer.md) | opus | Reviews third-party and vendor risk management policies for tiering, due diligence, contract terms, subprocessors, monitoring, and exit. Finding prefix TPRM. Use on vendor risk and procurement security policies. |
| [privacy-policy-reviewer](agents/privacy-policy-reviewer.md) | opus | Reviews privacy and data protection policies for lawful basis, individual rights, impact assessments, transfers, and breach duties under GDPR, CCPA, and state laws. Finding prefix PRIV. Use on privacy policies and procedures. |
| [secure-sdlc-change-policy-reviewer](agents/secure-sdlc-change-policy-reviewer.md) | opus | Reviews secure development and change management policies for design review, code review, testing, release gates, and separation of duties. Finding prefix SSDLC. Use on SDLC and change management policies. |
| [vulnerability-patch-policy-reviewer](agents/vulnerability-patch-policy-reviewer.md) | opus | Reviews vulnerability and patch management policies for scanning scope, severity, remediation timelines, exceptions, and reporting. Finding prefix VULN. Use on vulnerability management and patching standards. |
| [logging-monitoring-policy-reviewer](agents/logging-monitoring-policy-reviewer.md) | opus | Reviews logging, monitoring, and audit trail policies for coverage, retention, integrity, review, and alerting. Finding prefix LOGM. Use on logging and monitoring standards. |
| [security-awareness-hr-policy-reviewer](agents/security-awareness-hr-policy-reviewer.md) | opus | Reviews security awareness, personnel security, and acceptable use policies for screening, onboarding, training, discipline, and offboarding. Finding prefix HRSEC. Use on HR-linked security policies. |
| [cloud-security-policy-reviewer](agents/cloud-security-policy-reviewer.md) | opus | Reviews cloud and infrastructure security policies for shared responsibility, account structure, configuration baselines, network, and data protection. Finding prefix CLOUD. Use on cloud security standards. |
| [audit-readiness-reviewer](agents/audit-readiness-reviewer.md) | opus | Reviews policies and control narratives for audit readiness, covering whether each statement can be evidenced to an auditor or enterprise customer. Finding prefix AUDR. Use before a SOC 2, ISO, or customer security review. |

### Sector compliance: health data, card payments, federal contracts

For policies and security plans tied to HIPAA, PCI DSS, NIST SP 800-171, or CMMC. Run by `/policy-panel` when the policy touches the sector, or picked by `/doc-review`. They never state legal deadlines or control numbers from memory.

| Agent | Model | Purpose |
|---|---|---|
| [hipaa-security-policy-reviewer](agents/hipaa-security-policy-reviewer.md) | opus | Reviews HIPAA Security Rule policies and procedures for administrative, physical, and technical safeguards, risk analysis, and required documentation. Finding prefix HIPSEC. Use on healthcare security policies and before a HIPAA audit. |
| [hipaa-breach-notification-policy-reviewer](agents/hipaa-breach-notification-policy-reviewer.md) | opus | Reviews HIPAA breach and incident notification policies for breach definition, risk assessment, notification roles, vendor duties, and documentation. Finding prefix HIPBR. Use on breach response and notification procedures involving PHI. |
| [business-associate-management-reviewer](agents/business-associate-management-reviewer.md) | opus | Reviews business associate and downstream vendor policies for PHI, covering inventory, BAAs, minimum necessary, subcontractors, and offboarding. Finding prefix BAM. Use on vendor policies where PHI may flow to a third party. |
| [pci-dss-policy-reviewer](agents/pci-dss-policy-reviewer.md) | opus | Reviews payment card security policies for PCI DSS scope, cardholder data handling, network and access controls, and evidence. Finding prefix PCIP. Use on policies for any organization that stores, processes, or transmits card data. |
| [nist-800-171-policy-reviewer](agents/nist-800-171-policy-reviewer.md) | opus | Reviews policies and system security plans against NIST SP 800-171 for protecting controlled unclassified information in nonfederal systems. Finding prefix N171. Use when a company handles CUI or must meet a federal contract security clause. |
| [cmmc-assessment-readiness-reviewer](agents/cmmc-assessment-readiness-reviewer.md) | opus | Reviews documentation and policies for CMMC assessment readiness, covering scoping, objectives, evidence, scoring, and affirmation. Finding prefix CMMC. Use before a CMMC self-assessment or third-party assessment. |
| [cui-handling-policy-reviewer](agents/cui-handling-policy-reviewer.md) | opus | Reviews controlled unclassified information handling policies for identification, marking, access, storage, transmission, and disposal. Finding prefix CUI. Use on policies for organizations that receive or create CUI. |
| [ssp-poam-reviewer](agents/ssp-poam-reviewer.md) | opus | Reviews system security plans and plans of action and milestones for accuracy, completeness, and traceability to real systems. Finding prefix SSP. Use on security plans and remediation trackers for federal, CMMC, or customer audits. |

### Financial services, regional law, and audit frameworks

For policies tied to GLBA, DORA, NIS2, GDPR, SOC 2, or ISO 27001. Run by `/policy-panel` when the policy touches them, or picked by `/doc-review`. They never state deadlines, thresholds, or article numbers from memory.

| Agent | Model | Purpose |
|---|---|---|
| [glba-safeguards-policy-reviewer](agents/glba-safeguards-policy-reviewer.md) | opus | Reviews financial institution information security and privacy policies against GLBA and FTC Safeguards Rule style program requirements. Finding prefix GLBA. Use on written security programs and privacy notices for lenders, advisers, insurers, and fintechs. |
| [soc2-readiness-reviewer](agents/soc2-readiness-reviewer.md) | opus | Reviews policies and control descriptions for SOC 2 readiness against the trust services criteria, covering scope, control design, and evidence. Finding prefix SOC2. Use before a SOC 2 readiness review, Type I, or Type II audit. |
| [iso27001-isms-reviewer](agents/iso27001-isms-reviewer.md) | opus | Reviews an information security management system and its policies against ISO/IEC 27001 for scope, risk treatment, statement of applicability, and management review. Finding prefix ISMS. Use before an ISO 27001 certification or surveillance audit. |
| [dora-ict-risk-policy-reviewer](agents/dora-ict-risk-policy-reviewer.md) | opus | Reviews ICT risk management, incident, resilience testing, and third-party policies of EU financial entities against DORA. Finding prefix DORA. Use on policies for EU banks, insurers, investment firms, payment institutions, and their ICT providers. |
| [nis2-cybersecurity-policy-reviewer](agents/nis2-cybersecurity-policy-reviewer.md) | opus | Reviews cybersecurity risk-management measures and reporting procedures of EU essential and important entities against NIS2 style obligations. Finding prefix NIS2. Use on security policies for organizations that may fall under NIS2 national laws. |
| [gdpr-privacy-program-reviewer](agents/gdpr-privacy-program-reviewer.md) | opus | Reviews privacy programs and policies for GDPR and UK data protection style obligations, covering lawful basis, records, rights, transfers, and processors. Finding prefix GDPR. Use on privacy policies, records of processing, and data protection programs with EU or UK data subjects. |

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

## Commands in `commands/`

`/doc-review` is the automatic router. The panels below are fixed sets.

| Command | Runs |
|---|---|
| `/doc-review-cycle` | Haiku, Sonnet, then Opus passes of `/doc-review`, each editing the document and adding questions |
| `/doc-review` | Chosen automatically from all installed agents, based on the document |
| `/ai-panel` | Evals, AI security, AI governance, agent and RAG reviewers, human-in-the-loop, automation ROI |
| `/automation-panel` | Workflow, integration, automation ROI, and human-in-the-loop reviewers |
| `/contracting-panel` | HVAC, plumbing, electrical, roofing, and general contractor reviewers, plus integration, CX, and payments |
| `/engineering-panel` | Architecture, CTO, database, SRE, security, API, test, docs, plus code, AI, payments, and integration reviewers when they apply |
| `/financial-risk-panel` | Model, credit and liquidity, operational risk, and financial controls |
| `/fintech-panel` | Fintech compliance, payments, lending, controls, operational and model risk |
| `/healthtech-panel` | HIPAA, clinical safety, interoperability, plus security and AI governance when they apply |
| `/insurtech-panel` | Underwriting, claims, insurance regulatory, plus model risk and AI governance when they apply |
| `/leadership-panel` | All ten live-events role reviewers |
| `/pharma-panel` | GxP validation, plus trial, PV, GMP, regulatory affairs, commercial, and supply chain reviewers when they apply |
| `/policy-eval` | Not a panel: tests the policy reviewers by running a read-only review of the flawed sample policy and scoring how many planted flaws they catch (see Tests) |
| `/policy-panel` | Policy structure, framework mapping, audit readiness, plus the topic reviewers that apply (classification and retention, AI risk and use, post-quantum, key management, access, incident response, continuity, vendors, privacy, SDLC, vulnerability, logging, cloud, people) and the sector, regional, and audit-framework reviewers (HIPAA, PCI DSS, NIST 800-171, CMMC, GLBA, DORA, NIS2, GDPR, SOC 2, ISO 27001) |

## Tests

- `python3 -m unittest discover -s tests` runs fixture tests for the linter (one broken fixture per rule), the installer (every option and path), the eval scorer, and the ledger verifier. With `coverage` installed, `bash scripts/test.sh` also enforces 100% line and branch coverage of `scripts/lint.py`, `evals/score.py` and `scripts/verify_review.py`. The shell scripts (`install.sh` and the hooks) are covered by scenario tests, not line coverage.
- `python3 scripts/verify_review.py --ledger L.md --findings DIR --target DOC.md` checks a consolidated review ledger against the per-reviewer findings: every finding ID is in the ledger, cluster severity tallies and the per-reviewer counts table match, no cluster is listed twice, and evidence quotes appear in the reviewed document. `/doc-review` and `/policy-eval` run it before they call a ledger done.
- `bash scripts/test-install.sh` is the end-to-end install test (auto-update hook, a diverged clone, git hooks). CI runs everything on every push.
- `/policy-eval [model=sonnet]` tests review quality. It reviews `evals/sample-policy/policy.md`, a fictional policy with 28 planted flaws (14 of them subtle cross-section ones, such as a dangling section reference, mismatched clocks and conflicting duties) and 6 decoys, controls the policy does state, listed in `evals/sample-policy/expected.json`. A reviewer that calls a decoy missing, or quotes evidence that is not in the policy, fails the run, using a fixed set of six reviewers so runs are comparable (it passes `reviewers=` to `/doc-review`, which also works on its own), then runs `python3 evals/score.py <findings> --ledger <ledger>` to print each flaw as FOUND, OFF-OWNER (only a reviewer that does not own it caught it) or MISSED, the recall and owner recall, whether the ledger has its required sections (a raw roll-up fails), and any invented statute or article citation. It makes model calls, so it is manual and not part of CI. Do not loosen `expected.json` to make a miss pass.

## Conventions

- One file per agent in `agents/`, with `name`, `description`, `tools`, and `model` frontmatter. Descriptions must be valid YAML (no `: ` inside the text).
- One file per panel in `commands/`, with `description` and `argument-hint` frontmatter.
- Reviewers have `Read, Grep, Glob`, plus `Write` only to save their findings file, and never edit the document under review.
- Findings are categorized Blocker, Major Risk, Minor Nit. Each reviewer has its own finding prefix so findings can be traced in a ledger.
- Each reviewer stays highly specific to its role and domain. Do not generalize an agent to cover more than one lens.
- Reviewers never invent numbers, citations, or legal requirements.
- Keep this README in sync whenever an agent or panel is added, changed, or removed. `install.sh` enables the git hooks in `.githooks/`: `pre-commit` runs `python3 scripts/lint.py` (and a shell syntax check) and `pre-push` runs `bash scripts/test.sh` (unit tests, coverage gate, install test); bypass once with `--no-verify`. Install PyYAML (`pip install pyyaml`) for full YAML checks; without it the lint uses a basic parser. Both scripts check frontmatter, unique finding prefixes, agent names used by commands, README sync, and a clean install. A GitHub Action runs both on every push.

## Naming

The router is `/doc-review` and the cycle is `/doc-review-cycle`, because Claude Code and plugins already ship a `/review` and a `code-review`. Re-run `install.sh` after pulling so the old links are removed and the new ones created.
