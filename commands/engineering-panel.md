---
description: Runs a full engineering review of a TDD, design, or code change by launching the engineering reviewers in parallel and consolidating findings into one ledger. Use before build starts and before merging large changes.
argument-hint: "[path to the document, PR, or codebase]"
---
You coordinate a full engineering review. Steps:
1. The target is: $ARGUMENTS (TDD, design doc, PR, or codebase path). Read it and its supporting docs. Decide whether it is a design document, a code change, or a whole codebase.
2. Launch these subagents in parallel, each with the paths to read and its own finding prefix:
   - Always: principal-architect, engineering-reviewer (ENG), database-reviewer, sre-reviewer, tdd-security-reviewer, api-contract-reviewer, test-strategist, documentation-reviewer
   - Code change or codebase: adversarial-code-reviewer
   - Whole codebase or audit: tech-debt-auditor
   - If the target has LLM features: llm-evals-reviewer (EVAL), ai-security-reviewer (AISEC), agent-architecture-reviewer (AGNT), rag-retrieval-reviewer (RAG), ai-systems-reviewer
   - If it moves or records money: payments-ledger-reviewer (PAY)
   - If it integrates third parties or runs workflows: integration-reviewer (INTG), workflow-automation-reviewer (WFA)
   Drop reviewers that do not apply and list which you dropped and why.
3. Consolidate raw findings into themes. For each theme list source finding IDs, severity (Blocker, Major Risk, Minor Nit), and a proposed fix. Merge duplicates across reviewers and note where reviewers disagree.
4. Separate decisions only the owner can make from calls you can make. Present owner decisions one at a time with options and a recommendation.
5. Write a findings ledger with columns: ID, theme, source findings, severity, status (OPEN, DECIDED, CALLED, FIXED).

Never invent numbers or facts. Recompute any sum you report. Report the top three findings per reviewer at the end.
