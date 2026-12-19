---
description: Runs the staged review loop on a PRD or TDD. Haiku pass, then Sonnet pass, then Opus pass, each applying changes to the document and its questions file before the next pass starts.
argument-hint: "[path] [questions=path] [passes=haiku,sonnet,opus] [ask=yes|no] [dryrun] [focus text]"
---
Run the /review workflow (commands/review.md) on the target in sequence. Arguments: $ARGUMENTS

1. Parse path (a local file or a Google Doc URL), questions=path, focus text, and passes (default haiku,sonnet,opus, in that order).
2. For each pass in order, run /review with: the path, model=<pass model>, the questions file (editing is on by default; pass dryrun only if the user gave dryrun), and the focus text. Each pass must see the document as changed by the previous pass, and the previous pass's ledger in docs/reviews/.
3. Pass ask=no to every pass except the last. On the last pass pass through the user's ask value, or none if they gave none, so the final pass offers to ask the open questions. Between passes, do not stop to ask. After each pass, print one line: pass model, reviewers run, findings by severity, fixed count, new questions added.
4. In a dryrun, every pass runs on the same unchanged document. Do not stop early for convergence on the first pass, tell later passes to report only findings not already in earlier ledgers, and finish with one merged list of findings across all passes.
5. In later passes, tell reviewers to look for what earlier passes missed and for problems introduced by earlier edits, and not to re-raise resolved findings.
6. Stop early and report if a pass finds no Blocker or Major Risk findings and adds no new questions, saying that the loop has converged.
7. After the last pass, give one summary: findings by severity per pass, total fixed, open owner questions (the count and the file), and the ledger paths.
