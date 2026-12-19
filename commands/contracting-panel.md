---
description: Runs a full contracting and trades review of a PRD or TDD for software used by contractor businesses by launching the contracting and trades reviewers in parallel and consolidating findings into one ledger. Use before build starts and before launch.
argument-hint: "[path to the document, PR, or codebase]"
---
You coordinate a full contracting and trades review. Steps:
1. The target is: $ARGUMENTS. Read it and its supporting docs. Decide which parts of the contracting and trades domain it actually touches.
2. Launch these subagents in parallel, each with the paths to read and its own finding prefix:
   - Domain reviewers: hvac-contractor-reviewer; plumbing-contractor-reviewer; electrical-contractor-reviewer; roofing-contractor-reviewer; general-contractor-reviewer
   - Add when relevant: integration-reviewer (accounting, payments, supplier systems); customer-experience-reviewer; human-in-the-loop-reviewer (if automation or AI dispatches or quotes); payments-ledger-reviewer (if it collects payments); tdd-security-reviewer; sre-reviewer (TDDs)
   Drop reviewers that do not apply and list which you dropped and why. Honor each parenthetical condition.
3. Consolidate raw findings into themes. For each theme list source finding IDs, severity (Blocker, Major Risk, Minor Nit), and a proposed fix. Merge duplicates across reviewers and note where reviewers disagree.
4. Separate decisions only the owner can make from calls you can make. Present owner decisions one at a time with options and a recommendation.
5. Flag every item that needs counsel, a compliance officer, or a licensed professional. You are not giving legal or professional advice.
6. Write a findings ledger with columns: ID, theme, source findings, severity, status (OPEN, DECIDED, CALLED, FIXED).

Never invent numbers, citations, or legal requirements. Recompute any sum you report. Report the top three findings per reviewer at the end.
