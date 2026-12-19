---
description: Tests the policy reviewers by running a read-only review of the flawed sample policy in evals/ and scoring how many planted flaws the findings catch. Use after changing policy agents or prompts. It makes model calls.
argument-hint: "[model=haiku|sonnet|opus] [min-recall=0.75]"
---
Evaluate the policy reviewers. Arguments: $ARGUMENTS
1. Find this repository's evals/sample-policy/policy.md (in this project, then in ~/Development/claude-subagents). It is a deliberately flawed fictional policy.
2. Run /doc-review on it with dryrun and the model argument if one was given (default sonnet). Do not use report. Let it select reviewers as usual.
3. Run `python3 evals/score.py <the review output folder or the per-role findings files> --min-recall <value or 0.75>` from the repository root. It prints each planted flaw as FOUND or MISSED, the recall, and any invented citations.
4. Report the recall, every MISSED flaw with the reviewer that should have caught it, and any invented citation. Do not edit evals/expected.json to make a miss pass; if a pattern is too narrow, say so and propose the change.
Nothing in the sample policy is a real requirement. Do not copy it into any other document.
