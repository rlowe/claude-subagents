---
description: Runs the staged review loop on a PRD or TDD. Haiku pass, then Sonnet pass, then Opus pass, each applying changes to the document and its questions file before the next pass starts.
argument-hint: "[path] [questions=path] [passes=haiku,sonnet,opus] [ask=yes|no] [dryrun] [report] [focus text]"
---
Run the /doc-review workflow (commands/doc-review.md) on the target in sequence. Arguments: $ARGUMENTS

1. Parse path (a local file or a Google Doc URL), questions=path, focus text, and passes (default haiku,sonnet,opus, in that order).
2. For each pass in order, run /doc-review with: the path, model=<pass model>, the questions file (editing is on by default; pass dryrun if the user gave dryrun or report; on the last pass also pass report if the user gave it, so only the final pass builds the revision guide from every pass's ledger), and the focus text. Each pass must see the document as changed by the previous pass, and the previous pass's ledger in docs/reviews/.
3. Pass ask=no to every pass except the last. On the last pass pass through the user's ask value, or none if they gave none, so the final pass offers to ask the open questions. Between passes, do not stop to ask. After each pass, print one line: pass model, reviewers run, findings by severity, fixed count, new questions added.
4. The passes are serial. A pass starts only after the previous pass has finished, edits included. Within a pass the reviewers run in parallel, one subagent per role.
5. Each later pass is adversarial against the earlier model's work. Its reviewers adjudicate the earlier findings (confirmed, disputed, refined), check the earlier edits for errors and invented facts, then report what was missed. They do not defer to earlier passes.
   In a dryrun or report run no edits are made, so every pass reviews the same unchanged document. Later passes still adjudicate the earlier ledgers and report only new findings beyond them. Do not stop early after the first pass. Finish with one merged list of findings across all passes with their dispositions.
6. Stop early and report if a pass confirms the earlier findings, disputes nothing, finds no Blocker or Major Risk, and adds no new questions, saying that the loop has converged. Never stop early in a dryrun or report run. In a report run, skip the open-questions offer; the revision guide lists them as decisions needed.
7. After the last pass, give one summary. It must include an Overrides section listing every finding a later model overruled (finding ID, earlier view, final ruling, evidence) and a list of escalated disputes with the question added for each. Also include: findings by severity per pass, total fixed, open owner questions (the count and the file), and the ledger paths.
