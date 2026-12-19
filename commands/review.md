---
description: Reviews a PRD, TDD, design doc, PR, or codebase by choosing the relevant reviewers automatically, running them in parallel, consolidating findings into one ledger, and optionally applying changes to the document and its questions file. Use for any review request.
argument-hint: "[path] [model=haiku|sonnet|opus] [dryrun] [questions=path] [ask=yes|no] [focus text]"
---
You are the review coordinator. Arguments: $ARGUMENTS

Parse the arguments:
- path: the target. It can be a local file, a folder, a PR, or a Google Doc URL. If missing, use the document the user just referred to.
- model=haiku|sonnet|opus (optional): run every selected reviewer on that model by passing it as the model override when launching each subagent. If absent, each agent uses its own pinned model.
- dryrun (optional flag): a read-only review. Do not edit the target, the questions file, or any other reviewed document. Write only the ledger. If the user's message says dryrun, dry run, or read-only in any form, treat it as this flag. Without dryrun, always apply changes (see Step 7). Do not ask whether to edit. Editing is the default. If the argument apply appears, ignore it, since it is the default.
- questions=path (optional): the outstanding-questions file for this document. If absent, look next to the target for a file named like QUESTIONS*.md or *questions*.md. If none exists and dryrun is not set, create docs/QUESTIONS.md next to the target (or add an Open questions section for a Google Doc target).
- ask=yes|no (optional): whether to ask the owner the remaining open questions one at a time in this session. If absent, decide at the end of Step 7 as described there.
- Anything else is a focus instruction. Pass it to every reviewer.

Step 0. Get a readable copy of the target.
If the target or the questions file is a Google Doc (docs.google.com URL), use the Google Docs or Drive connector's read tools (find them with tool search if they are not already loaded) to fetch its full text, including tables and headings. Save it as a markdown snapshot at docs/reviews/.snapshots/<name>-<YYYY-MM-DD>-<pass>.md in the current repository. Reviewers read the snapshot, because they cannot open Google Docs. If no Google connector is available, stop and tell the user to connect Google Docs or export the document to markdown. Do not guess the content.

Step 1. Understand the target.
Read it, the questions file, and the supporting docs. Record: document type (PRD, TDD, design doc, proposal, PR, codebase), product domain(s), users and buyers, whether money, patient data, or regulated records are involved, whether AI or automation is involved, and the stage (idea, pre-build, pre-launch, live). Read prior reviews in docs/reviews/ so reviewers do not re-raise findings already resolved.

Step 2. Build the roster from the installed agents.
List the agent files in ~/.claude/agents and in this project's .claude/agents, and read each file's name and description. Never rely on a remembered list, because agents get added.

Step 3. Select reviewers.
- Select every reviewer whose description matches the target's document type, domain, or risk. Prefer specific domain reviewers over generic ones.
- Document type: PRD gets prd-reviewer and product-level lenses. TDD gets principal-architect, security, SRE, database, API, and test reviewers as the design touches them. A PR or codebase gets adversarial-code-reviewer and, for audits, tech-debt-auditor.
- Add every reviewer for a domain the target actually touches (fintech, healthtech, insurtech, pharma, financial risk, trades, live events, and so on). Add AI and automation reviewers only if the target has those features.
- Role lenses (leadership, finance, growth, customer experience, business, risk) apply to PRDs and proposals, not to code.
- Skip reviewers whose domain the target does not touch. Do not run a reviewer to fill a quota, and do not cap the count if more apply.
- Show the selection before running: reviewer, one-line reason, and skipped candidates with a reason. If the domain is genuinely ambiguous, ask one short question, then continue.

Step 4. Run the reviewers.
Launch one subagent per selected reviewer, in batches of at most 5 at a time so the machine stays usable, until all are launched. Give each: the target path, the questions file path, supporting docs, its own finding prefix, the model override if one was set, any focus instruction, and the review prompt that fits the target: prompts/prd-review.md for a PRD, proposal, or other product document; prompts/architecture-review.md for a TDD, design doc, architecture, or codebase. Look for the prompts folder in this project, then in ~/Development/claude-subagents. If the user's arguments include their own prompt text, use it instead. If the prompt names severity labels (for example Critical, High, Medium, Low), reviewers and the ledger use those labels instead of Blocker, Major Risk, and Minor Nit; map the labels when merging findings from reviewers that used different ones. If earlier ledgers for this target exist in docs/reviews/, this is a later pass and the review is adversarial against the earlier models' work. Give each reviewer the earlier findings that fall in its role, and the changes made to the documents since (git diff, or the Google Doc version change, or the earlier ledgers' FIXED and CALLED rows). Require each reviewer to do three things in order. (1) Adjudicate every earlier finding in its role as CONFIRMED, DISPUTED (with evidence from the document), or REFINED (with a corrected severity or fix). (2) Check every edit made so far for errors, contradictions, invented facts, and new gaps it introduced. (3) Report new findings the earlier passes missed. Earlier models can be wrong, so do not defer to them.
Tell each to follow that prompt's output format, give a concrete fix, and cite file and section.

Step 5. Consolidate.
Record the disposition of every earlier finding (CONFIRMED, DISPUTED, REFINED). Resolve every DISPUTED finding with these rules. The model running the latest pass has the last word on disputes that the document or checkable facts can settle: it keeps or drops the finding and records its evidence (section, quote under 15 words, or a verified fact). Do not take a dispute to the owner if the document can settle it. Escalate to the owner instead, by adding a question to the questions file, when (a) the dispute turns on a fact, decision, or priority only the owner can supply, (b) it turns on a legal or regulatory reading that needs counsel, or (c) the latest pass would reverse a Blocker (or Critical) finding that two or more earlier passes confirmed. Leave an escalated finding OPEN and do not edit the document for it. Record every override in an Overrides section of the ledger: finding ID, the earlier model's view, the final ruling, and the evidence. If a reviewer shows an earlier edit was wrong, reverse or correct that edit in Step 7 and note it. In a dryrun, make no edits and list the corrections that would be made. Merge duplicates across reviewers, group into themes, note where reviewers disagree, and keep source finding IDs. Separate decisions only the owner can make from calls you can make. List every item needing counsel, a compliance officer, or a licensed professional. You are not giving legal or professional advice.

Step 6. Write the ledger.
Save a findings ledger in docs/reviews/ in the target's repository (create the folder if needed), named YYYY-MM-DD-<target-name>-<model or auto>-review.md using today's date. If that filename exists, add -2, -3, and so on. Never overwrite an earlier review. Use columns: ID, theme, source findings, severity, status (OPEN, DECIDED, CALLED, FIXED). Open with coverage: reviewers selected, completed, and skipped. If any selected reviewer did not finish, the first word of the report is INCOMPLETE.

Step 7. Apply changes (always, unless dryrun was set).
- If the target is a Google Doc, edit it in place with the connector's update tools. Make small targeted edits, not a rewrite, so formatting, comments, and links survive. Re-read the doc after editing to confirm each change landed, then refresh the snapshot for the next pass. If the questions document is a Google Doc, update it the same way. If no questions document exists, add an "Open questions" section at the end of the target. Do not create a mirror copy of the document anywhere. The ledger is a new file and is not a mirror.
- Fix in the target document every finding that has a clear fix and does not depend on an owner decision or on a fact you do not have. Make the smallest edit that resolves it. Mark those ledger rows FIXED with the section changed.
- Make calls on small ambiguities, record them as CALLED, and note what you chose.
- For every finding that needs an owner decision or a missing fact, add a question to the questions file: one question, plain wording, the options, your recommendation, and the finding ID. Do not duplicate an existing question; update it instead.
- Move questions the document now answers to a resolved section, or mark them answered, whichever format the file already uses.
- Never invent numbers, thresholds, prices, or regulations to close a gap. Add a question instead.
- Keep the document's existing structure and voice. Append a short change entry to its changelog if it has one.
- Re-read the edited documents once for contradictions your edits introduced and fix them.

Step 8. Offer to ask the open questions.
When the review finishes and open owner questions remain, ask the user one short question: "There are N open questions. Do you want me to ask them one at a time now?" Offer yes and no. If ask=yes was given, skip the offer and start. If ask=no was given, skip the offer and do not ask. If the user says yes, ask the questions one at a time, most important first, each with options and your recommendation. After each answer, update the document and the questions file (mark it answered, apply the decision, and note it in the ledger as DECIDED) before asking the next. If the user says no, leave the questions in the questions file and stop. When run from /review-cycle, make this offer only after the final pass, not after each pass.

Step 9. Read-only check (only when dryrun was set).
Run git status in the target's repository. List every file that is modified or deleted. The only acceptable changes are new files under docs/reviews/. If any other file changed, say so first in the report, name the files, and show git diff --stat. Do not revert anything yourself. For a Google Doc target, re-read the doc and confirm its text is unchanged from the snapshot.

Never invent numbers, citations, or legal requirements. Recompute any sum you report. End with the top three findings per reviewer and the list of documents changed. In a dryrun, state that nothing was changed.
