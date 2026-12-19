---
description: Runs a full review of a corporate policy, standard, or procedure by launching the policy and governance reviewers that apply in parallel and consolidating findings into one ledger. Use before a policy is approved or an audit.
argument-hint: "[path or Google Doc URL of the policy]"
---
You coordinate a full policy review. Steps:
1. The target is: $ARGUMENTS. Read it and the other policies it references. Decide which topics it covers.
2. Launch these subagents in parallel, each with the paths to read, the prompt in prompts/policy-review.md (look in this project, then in ~/Development/claude-subagents), and its own finding prefix:
   - Always: policy-structure-reviewer (POLS), control-framework-mapping-reviewer (MAPC) when the policy names a framework or audit, audit-readiness-reviewer (AUDR)
   - Data classification, records, retention, disposal: data-classification-retention-reviewer (DCR), privacy-policy-reviewer (PRIV) when personal data is involved, logging-monitoring-policy-reviewer (LOGM)
   - AI: ai-risk-management-policy-reviewer (AIRM), ai-acceptable-use-policy-reviewer (AIAUP), ai-governance-reviewer when a product or regulated use is involved
   - Cryptography: post-quantum-crypto-reviewer (PQC), encryption-key-management-policy-reviewer (KEYM)
   - Security program: information-security-policy-reviewer (ISP), access-control-policy-reviewer (IAM), incident-response-policy-reviewer (IRP), business-continuity-dr-policy-reviewer (BCDR), vulnerability-patch-policy-reviewer (VULN), cloud-security-policy-reviewer (CLOUD), secure-sdlc-change-policy-reviewer (SSDLC)
   - People and vendors: third-party-risk-policy-reviewer (TPRM), security-awareness-hr-policy-reviewer (HRSEC)
   - Health data: hipaa-security-policy-reviewer (HIPSEC), hipaa-breach-notification-policy-reviewer (HIPBR), business-associate-management-reviewer (BAM), hipaa-privacy-reviewer (HIPAA) when the policy touches PHI
   - Card payments: pci-dss-policy-reviewer (PCIP) when the organization stores, processes, or transmits card data
   - Financial services: glba-safeguards-policy-reviewer (GLBA) for US lenders, advisers, insurers, and fintechs; dora-ict-risk-policy-reviewer (DORA) for EU financial entities
   - Regional cyber and privacy law: nis2-cybersecurity-policy-reviewer (NIS2) and gdpr-privacy-program-reviewer (GDPR) when the organization has EU or UK operations or data subjects
   - Audit and certification: soc2-readiness-reviewer (SOC2) before a SOC 2 audit, iso27001-isms-reviewer (ISMS) before an ISO 27001 certification
   - Federal contracts: nist-800-171-policy-reviewer (N171), cmmc-assessment-readiness-reviewer (CMMC), cui-handling-policy-reviewer (CUI), ssp-poam-reviewer (SSP) when the organization handles CUI or has a federal security clause
   Drop reviewers whose topic the policy does not touch and list which you dropped and why.
3. Consolidate raw findings into themes. For each theme list source finding IDs, severity (Blocker, Major, Minor), and a proposed fix. Merge duplicates across reviewers and note where reviewers disagree, including contradictions between this policy and others in the set.
4. Separate decisions only the owner can make, items needing counsel or a compliance officer, and calls you can make. Present owner decisions one at a time with options and a recommendation.
5. Write a findings ledger with columns: ID, theme, source findings, severity, status (OPEN, DECIDED, CALLED, FIXED).

Never invent numbers, citations, or legal requirements. Report the top three findings per reviewer at the end. This panel reviews and reports; to also edit the document and run Haiku, Sonnet, and Opus passes, use /doc-review-cycle.
