---
description: Tests the policy reviewers by running a read-only review of the flawed sample policy in evals/ and scoring how many planted flaws the findings catch. Use after changing policy agents or prompts. It makes model calls.
argument-hint: "[model=haiku|sonnet|opus] [min-recall=0.75]"
---
Evaluate the policy reviewers. Arguments: $ARGUMENTS
1. Find this repository's evals/sample-policy/policy.md (in this project, then in ~/Development/claude-subagents). It is a deliberately flawed fictional policy.
2. Run /doc-review on it with dryrun, the model argument if one was given (default sonnet), and reviewers=policy-structure-reviewer,audit-readiness-reviewer,data-classification-retention-reviewer,logging-monitoring-policy-reviewer,third-party-risk-policy-reviewer,information-security-policy-reviewer so every run uses the same six reviewers and recall can be compared across runs. Do not use report. Do not give reviewers any earlier ledger from a previous eval run, and write the review output to a fresh folder.
3. Run `python3 evals/score.py <the review output folder or the per-role findings files> --ledger <the ledger file> --min-recall <value or 0.75>` from the repository root. It prints each planted flaw as FOUND, OFF-OWNER (found only by a reviewer that does not own it), or MISSED, the recall, the owner recall, any invented citations, and whether the ledger has every required section (clusters, counts, document fixes, owner decisions, counsel items). If the ledger check fails, finish the consolidation in the ledger and run the scorer again.
4. Report the recall and owner recall, every MISSED or OFF-OWNER flaw with the reviewer that should have caught it, any invented citation, and the ledger check result. Do not edit evals/expected.json to make a miss pass; if a pattern is too narrow, say so and propose the change.
Nothing in the sample policy is a real requirement. Do not copy it into any other document.
