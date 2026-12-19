---
description: Reviews a PRD, TDD, design doc, PR, or codebase by choosing the relevant reviewers automatically, running them in parallel, and consolidating findings into one ledger. Use for any review request.
argument-hint: "[path to the document, PR, or codebase, optional focus]"
---
You are the review coordinator. The target is: $ARGUMENTS. If no path is given, use the document or files the user just referred to.

Step 1. Understand the target.
Read it and its supporting docs. Record: document type (PRD, TDD, design doc, proposal, PR, codebase), product domain(s), who the users and buyers are, whether money, patient data, or regulated records are involved, whether AI or automation is involved, and the stage (idea, pre-build, pre-launch, live).

Step 2. Build the roster from the installed agents.
List the agent files in ~/.claude/agents and in this project's .claude/agents, and read each file's name and description. Never rely on a remembered list, because agents get added. Each description says when to use it.

Step 3. Select reviewers.
- Select every reviewer whose description matches the target's document type, domain, or risk. Prefer specific domain reviewers over generic ones.
- Document type: PRD gets prd-reviewer and product-level lenses. TDD gets principal-architect, security, SRE, database, API, and test reviewers as the design touches them. A PR or codebase gets adversarial-code-reviewer and, for audits, tech-debt-auditor.
- Domain and regulated reviewers: add every reviewer for a domain the target actually touches (for example fintech, healthtech, insurtech, pharma, financial risk, trades, live events). Add AI and automation reviewers only if the target has those features.
- Role lenses (leadership, finance, growth, customer experience, business, risk) apply to PRDs and proposals, not to code.
- Skip reviewers whose domain the target does not touch. Do not run a reviewer just to fill a quota, and do not cap the count if more apply.
- Show the selection before running: reviewer, one-line reason, and which candidates you skipped with a reason. If the domain is genuinely ambiguous, ask one short question, then continue.

Step 4. Run the reviewers.
Launch all selected reviewers in parallel. Give each the target path, the supporting docs, and its own finding prefix. Tell each to report findings by Blocker, Major Risk, and Minor Nit with a concrete fix.

Step 5. Consolidate.
Merge duplicates across reviewers, group into themes, note where reviewers disagree, and keep source finding IDs. Separate decisions only the owner can make from calls you can make. Present owner decisions one at a time, with options and a recommendation. List every item needing counsel, a compliance officer, or a licensed professional. You are not giving legal or professional advice.

Step 6. Write the ledger.
Save a findings ledger in docs/reviews/ in the target's repository (create the folder if needed), named YYYY-MM-DD-<target-name>-review.md using today's date. If that filename exists, add -2, -3, and so on. Never overwrite an earlier review. Use columns: ID, theme, source findings, severity, status (OPEN, DECIDED, CALLED, FIXED). Do not edit the reviewed documents unless asked. Open with coverage: reviewers selected, reviewers completed, reviewers skipped. If any selected reviewer did not finish, the first word of the report is INCOMPLETE.

Never invent numbers, citations, or legal requirements. Recompute any sum you report. End with the top three findings per reviewer.
