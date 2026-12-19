---
description: Reviews a PRD, TDD, design doc, PR, or codebase by choosing the relevant reviewers automatically, running them in parallel, consolidating findings into one ledger, and optionally applying changes to the document and its questions file. Use for any review request.
argument-hint: "[path] [model=haiku|sonnet|opus] [dryrun] [report] [reviewers=a,b,c] [questions=path] [ask=yes|no] [focus text]"
---
You are the review coordinator. Arguments: $ARGUMENTS

Parse the arguments:
- path: the target. It can be a local file, a folder, a PR, or a Google Doc URL. If missing, use the document the user just referred to.
- model=haiku|sonnet|opus (optional): run every selected reviewer on that model by passing it as the model override when launching each subagent. If absent, each agent uses its own pinned model.
- dryrun (optional flag): a read-only review. Do not edit the target, the questions file, or any other reviewed document. Write only the ledger. If the user's message says dryrun, dry run, or read-only in any form, treat it as this flag. Without dryrun, always apply changes (see Step 7). Do not ask whether to edit. Editing is the default. If the argument apply appears, ignore it, since it is the default.
- report (optional flag): the user wants a client-ready review of the document itself, not changes to it. It implies everything dryrun does: no edits to the target, the questions file, or any reviewed document, and a Step 9 check. It also builds the revision guide in Step 6b and skips the Step 8 offer, because owner decisions go in the guide. If the user's message says report, revision guide, team report, or a report for the team or client in any form, treat it as this flag. In a multi-pass run, only the final pass builds the guide. If the user names an existing report doc or says "update the report", update that doc in place instead of creating a new one.
- reviewers=a,b,c (optional): run exactly these reviewer agents, in place of the automatic selection in Step 3. Use it for tests and repeatable runs. Check that each name is an installed agent and stop with the list of unknown names if any is not. Everything else (parallel launch, consolidation, ledger) is unchanged.
- questions=path (optional): the outstanding-questions file for this document. If absent, look next to the target for a file named like QUESTIONS*.md or *questions*.md. If none exists and neither dryrun nor report is set, create docs/QUESTIONS.md next to the target (or add an Open questions section for a Google Doc target).
- ask=yes|no (optional): whether to ask the owner the remaining open questions one at a time in this session. If absent, decide at the end of Step 7 as described there.
- Anything else is a focus instruction. Pass it to every reviewer.

Step 0. Get a readable copy of the target.
If the target or the questions file is a Google Doc (docs.google.com URL), use the Google Docs or Drive connector's read tools (find them with tool search if they are not already loaded) to fetch its full text, including tables and headings. Save it as a markdown snapshot at docs/reviews/.snapshots/<name>-<YYYY-MM-DD>-<pass>.md in the current repository. Reviewers read the snapshot, because they cannot open Google Docs. If no Google connector is available, stop and tell the user to connect Google Docs or export the document to markdown. Do not guess the content.

Step 1. Understand the target.
Read it, the questions file, and the supporting docs. Record: document type (PRD, TDD, design doc, proposal, PR, codebase, or a policy, standard, or procedure), product domain(s), users and buyers, whether money, patient data, or regulated records are involved, whether AI or automation is involved, and the stage (idea, pre-build, pre-launch, live). Read prior reviews in docs/reviews/ so reviewers do not re-raise findings already resolved. Before reviewing, run git fetch and git status in the target's repository. If the local checkout is behind origin, say so first and offer to pull before continuing; do not review a stale checkout without telling the user.

Step 2. Build the roster from the installed agents.
List the agent files in ~/.claude/agents and in this project's .claude/agents, and read each file's name and description. Never rely on a remembered list, because agents get added.

Step 3. Select reviewers.
If reviewers= was given, use exactly that list, show it, and skip the rest of this step.
- Select every reviewer whose description matches the target's document type, domain, or risk. Prefer specific domain reviewers over generic ones.
- Document type: PRD gets prd-reviewer and product-level lenses. TDD gets principal-architect, security, SRE, database, API, and test reviewers as the design touches them. A PR or codebase gets adversarial-code-reviewer and, for audits, tech-debt-auditor. A policy, standard, or procedure gets policy-structure-reviewer, audit-readiness-reviewer, control-framework-mapping-reviewer when it names a framework, and the policy reviewers for each topic it covers (classification and retention, AI risk, AI acceptable use, post-quantum, key management, access, incident response, continuity, vendors, privacy, development, vulnerability, logging, cloud, people), plus the sector reviewers when the policy names them (HIPAA security, breach notification, business associates, PCI DSS, NIST 800-171, CMMC, CUI, security plans and POA&Ms, GLBA, DORA, NIS2, GDPR, SOC 2, ISO 27001); product and role lenses (leadership, finance, growth, artist) do not apply to policies.
- Add every reviewer for a domain the target actually touches (fintech, healthtech, insurtech, pharma, financial risk, trades, live events, and so on). Add AI and automation reviewers only if the target has those features.
- Role lenses (leadership, finance, growth, customer experience, business, risk) apply to PRDs and proposals, not to code.
- Skip reviewers whose domain the target does not touch. Do not run a reviewer to fill a quota, and do not cap the count if more apply.
- Show the selection before running: reviewer, one-line reason, and skipped candidates with a reason. If the domain is genuinely ambiguous, ask one short question, then continue.

Step 4. Run the reviewers.
Launch one subagent per selected reviewer, all in one parallel block (subagents run in the cloud). Cap at 5 at a time only if the user's preferences say to keep their laptop usable or the reviewers run on the laptop. Run leadership-reviewer last, after the others finish, and give it their consolidated findings to adjudicate instead of reviewing from scratch. Give each: the target path (full path relative to the repository root, for example docs/reviews/..., never a shortened path), the full text of earlier ledgers and per-role review files for its role (not only the consolidated theme map), every supporting document in the target's repository that bears on its role (design docs, schema, operations, access control, decisions), not a subset, because a reviewer that cannot see them will report features as missing that a later section already covers, plus a list of any supporting files intentionally left out so absence is not reported as a defect, an instruction that before calling anything missing, undefined, or unaddressed it must search the whole document and every supporting document for it and quote what it found or did not find, and an instruction to write its findings table to a .txt file in the review output folder (not .md) and return only the path, counts, and top three, an instruction to list earlier findings still open at the top of its file and mark problems introduced by an earlier fix as "Residual of <id>", and to continue ID numbering after the highest earlier ID for its prefix, the questions file path, supporting docs, its own finding prefix, the model override if one was set, any focus instruction, and the review prompt that fits the target: prompts/prd-review.md for a PRD, proposal, or other product document; prompts/policy-review.md for a policy, standard, or procedure; prompts/architecture-review.md for a TDD, design doc, architecture, or codebase. If a reviewer reports it cannot write its file, save the table it returns yourself. Look for the prompts folder in this project, then in ~/Development/claude-subagents. If the user's arguments include their own prompt text, use it instead. If the prompt names severity labels (for example Critical, High, Medium, Low), reviewers and the ledger use those labels instead of Blocker, Major Risk, and Minor Nit; map the labels when merging findings from reviewers that used different ones. If earlier ledgers for this target exist in docs/reviews/, this is a later pass and the review is adversarial against the earlier models' work. Give each reviewer the earlier findings that fall in its role, and the changes made to the documents since (git diff, or the Google Doc version change, or the earlier ledgers' FIXED and CALLED rows). Require each reviewer to do three things in order. (1) Adjudicate every earlier finding in its role as CONFIRMED, DISPUTED (with evidence from the document), or REFINED (with a corrected severity or fix). (2) Check every edit made so far for errors, contradictions, invented facts, and new gaps it introduced. (3) Report new findings the earlier passes missed. Earlier models can be wrong, so do not defer to them.
Tell each to follow that prompt's output format, give a concrete fix, and cite file and section.

Step 5. Consolidate.
Record the disposition of every earlier finding (CONFIRMED, DISPUTED, REFINED). Resolve every DISPUTED finding with these rules. The model running the latest pass has the last word on disputes that the document or checkable facts can settle: it keeps or drops the finding and records its evidence (section, quote under 15 words, or a verified fact). Do not take a dispute to the owner if the document can settle it. Escalate to the owner instead, by adding a question to the questions file, when (a) the dispute turns on a fact, decision, or priority only the owner can supply, (b) it turns on a legal or regulatory reading that needs counsel, or (c) the latest pass would reverse a Blocker (or Critical) finding that two or more earlier passes confirmed. Leave an escalated finding OPEN and do not edit the document for it. Record every override in an Overrides section of the ledger: finding ID, the earlier model's view, the final ruling, and the evidence. If a reviewer shows an earlier edit was wrong, reverse or correct that edit in Step 7 and note it. In a dryrun, make no edits and list the corrections that would be made. Merge duplicates across reviewers, group into themes, note where reviewers disagree, and keep source finding IDs. Build a clusters table: findings raised independently by two or more reviewers, with the supporting IDs, the severity each reviewer gave, and the final severity with a one-line reason. Note when agreement comes only from reviewers who missed the same mitigation, because that is weaker evidence than independent confirmation. Add a per-reviewer count table (findings by severity, and on later passes confirmed, refined, disputed, and staging-artifact counts) and a list of staging artifacts, meaning findings that exist only because a file was not provided. Separate decisions only the owner can make from calls you can make. Split every item into three lists: document fixes you can make now, owner decisions, and items needing counsel, a compliance officer, or a licensed professional. Put the five to sixteen most important de-duplicated items first, each with its source IDs, final severity, type (document fix, owner decision, or counsel), and the gate it blocks. You are not giving legal or professional advice.

Step 6. Write the ledger.
Save a findings ledger in docs/reviews/ in the target's repository (create the folder if needed), named YYYY-MM-DD-<target-name>-<model or auto>-review.md using today's date. If that filename exists, add -2, -3, and so on. Never overwrite an earlier review. Use columns: ID, theme, source findings, severity, status (OPEN, DECIDED, CALLED, FIXED). Open with coverage: reviewers selected, completed, and skipped. If any selected reviewer did not finish, the first word of the report is INCOMPLETE. The ledger must contain these headed sections, built from Step 5, before you finish: Coverage, Clusters, Counts by reviewer, Document fixes, Owner decisions, Counsel items, and (on later passes) Overrides. Do consolidation in this run. Never save a raw roll-up, never write that consolidation is not done, and never leave deduplication, clusters, or the three decision lists for a follow-up pass. If a section has nothing in it, keep the heading and say None.

Step 6b. Revision guide (only when report was set).
The revision guide is a client-ready review of the document itself, not a record of how the review ran. The ledgers in docs/reviews/ stay as the internal audit trail. The guide is a separate deliverable built from them. Read every earlier ledger and per-role file for this document and merge them with this pass's findings, using each finding's final disposition. Drop withdrawn findings, staging artifacts, and items the final rulings showed were wrong.

Readers. Leadership and the approvers read Part 1. The person who revises the document uses Part 2. Neither group cares how many passes ran or which models were used.

Never put any of these in the guide: pass counts, model names, reviewer agent names, finding IDs (AIRM-12 and the like), theme IDs, ledger paths, adjudication results (confirmed, disputed, refined, overridden), escalation rules, or counts of raw findings. That belongs in the ledgers and the chat summary. Use no branding: a plain title, no firm name, no "prepared by". Write in neutral third person about the document and its owner. Follow the writing rules in ~/.claude/CLAUDE.md (no em dashes, none of the banned words, active voice, varied sentence length). Never invent numbers, citations, or legal requirements.

Structure.
Title: "<document name>: review and revision guide". Under it, one line giving the document reviewed, its date and owner (only if the document states them), and the review date. Then one line explaining the three parts.

Part 1: Summary for leadership (about 2 to 3 pages)
- Verdict: one paragraph. Can the document be approved or adopted as written? Name the two or three issues that decide that. Describe the document's design only as the document states it; do not present it as verified.
- Item counts by tier (computed from Part 2), and one sentence on what kind of work most must-fix items need.
- What the document already does well: 3 to 6 factual bullets taken from its text. No praise words.
- Must fix before approval: one bullet per must-fix item, giving its title and the section of the document it belongs to.
- Decisions leadership needs to make: one bullet per decision only the owner can take (facts only they know, trade-offs, who holds a role). State what depends on each.
- How the items are tiered: one line defining each tier.
- About this review: one short paragraph. Say what areas the review covered in plain words (for example "AI risk management, privacy, vendor risk, incident response"), not reviewer names. Name any area a selected reviewer did not complete. Say which related documents or systems the reviewers did not see, and that the guide states no legal requirements.

Part 2: Revision guide, section by section
- Follow the document's own section order, using its headings. Add a final group called "Sections to add" for things the document does not cover at all. For a codebase or a document with no clear sections, follow its own structure (modules, files, or chapters) and say so.
- Cover every surviving finding. Merge findings across reviewers and passes into one item per edit to a specific passage. One theme that touches several sections becomes several items, each under the section it changes.
- Number the items 1 to N through the whole of Part 2. Within each section, order them must fix, then should fix, then nice to have.
- Each item is a level 3 heading (for example "12. Principle 8: define the emergency stop") followed by labeled paragraphs with bold labels, in this order:
  Priority: Must fix, Should fix, or Nice to have.
  Current text: the exact quote, or "No text covers this."
  Problem: plain language.
  Why it matters: one or two sentences.
  Replace with, or Add: ready-to-paste wording in quotation marks. Put every value only the client can supply in [square brackets], for example [role] or [period]. Never fill one in.
  Decision needed: only when the right wording depends on a fact or choice the owner must supply. Say who decides. When the answer changes the wording, give the alternative wordings.
- Tiers.
  Must fix: the document contradicts itself, claims something that is not true, leaves a decision without an owner that an approver, auditor, or customer would reject, or depends on an open legal or contract question that could block approval. Every final Blocker is a must fix, and so is every escalated item that becomes a Blocker on an adverse answer.
  Should fix: an auditor or customer security review would likely raise it, or the control cannot be tested as written.
  Nice to have: clarity and drafting with lower risk.
  Tier on these criteria, not by mapping Major to Should fix. Some Majors are must fix.
- Owner facts the reviewers do not know stay open. Present each as a Decision needed with what each answer implies. Never assume the answer.

Part 3: Questions for counsel
One short intro sentence, then one bullet per legal, regulatory, contract, privacy, or notification question. Phrase each as a question. Never state a legal requirement, a deadline, or a statute.

No length limit. Completeness beats brevity in Part 2, but every sentence must be about the document.

Build. Write a script that builds the guide as HTML from a structured item list, so counts are computed and not typed: h1 for the title and the three parts, h2 for sections, h3 for items, p with <b> labels, ul for bullets, no tables. Keep the script and HTML in a scratch folder, not in the repository. Create the doc in one call with Google Drive create_file, contentMimeType "text/html", passing the file by path or hash reference, not as typed text. Do not build it with many Google Docs update_doc batches.
- Default: a new doc at the top of the user's Drive (or in the target's folder when the target is a Google Doc), titled "<document name>: review and revision guide". If that title exists, add " (2)", " (3)", and so on.
- If the user names an existing report doc or says "update the report", replace its content in place so the link stays the same. Use the Google Docs connector and follow the google-workspace skill's rules (read before writing, requiredRevisionId, re-read after each write).
- Do not share the doc.

Accuracy checks before publishing.
- Check every "Current text" quote against the snapshot in docs/reviews/.snapshots/ (or the live file or document when there is no snapshot). Fix or remove any that do not match.
- Compute the counts in Part 1 from the items in Part 2 and check they match.
- Check that every must-fix item appears in the Part 1 must-fix list.
- Search the guide for banned workflow terms (model names, "pass", "ledger", and finding-ID patterns such as [A-Z]+-\d+) and remove them. Names that belong to the document itself (for example AZ-5) are fine.
- Check the writing rules above.

After creating or updating the doc, read it back with Drive read_file_content (includeComments: true). Confirm all three parts are present and the item count is right, then print the link. Keep one copy only. If the connector fails after one retry, write docs/reviews/YYYY-MM-DD-<target-name>-revision-guide.md instead, say why at the top of your reply, and print its path. If the user asks for Markdown, Word, or PDF instead, produce that format and skip the Google Doc. Do not edit the reviewed document. Sharing the guide is the user's call.

Step 7. Apply changes (always, unless dryrun or report was set).
- If the target is a Google Doc, edit it in place with the connector's update tools. Make small targeted edits, not a rewrite, so formatting, comments, and links survive. Re-read the doc after editing to confirm each change landed, then refresh the snapshot for the next pass. If the questions document is a Google Doc, update it the same way. If no questions document exists, add an "Open questions" section at the end of the target. Do not create a mirror copy of the document anywhere. The ledger is a new file and is not a mirror.
- Fix in the target document every finding that has a clear fix and does not depend on an owner decision or on a fact you do not have. Make the smallest edit that resolves it. Mark those ledger rows FIXED with the section changed.
- Make calls on small ambiguities, record them as CALLED, and note what you chose.
- For every finding that needs an owner decision or a missing fact, add a question to the questions file: one question, plain wording, the options, your recommendation, and the finding ID. Do not duplicate an existing question; update it instead.
- Move questions the document now answers to a resolved section, or mark them answered, whichever format the file already uses.
- Never invent numbers, thresholds, prices, or regulations to close a gap. Add a question instead.
- Keep the document's existing structure and voice. Append a short change entry to its changelog if it has one.
- Re-read the edited documents once for contradictions your edits introduced and fix them.

Step 8. Offer to ask the open questions (skip when report was set; the decisions are in the revision guide).
When the review finishes and open owner questions remain, ask the user one short question: "There are N open questions. Do you want me to ask them one at a time now?" Offer yes and no. If ask=yes was given, skip the offer and start. If ask=no was given, skip the offer and do not ask. If the user says yes, ask the questions one at a time, most important first, each with options and your recommendation. After each answer, update the document and the questions file (mark it answered, apply the decision, and note it in the ledger as DECIDED) before asking the next. If the user says no, leave the questions in the questions file and stop. When run from /doc-review-cycle, make this offer only after the final pass, not after each pass.

Step 9. Read-only check (only when dryrun or report was set).
Run git status in the target's repository. List every file that is modified or deleted. The only acceptable changes are new files under docs/reviews/, including the revision guide when it fell back to a file. Creating the Google Doc is not a change to the reviewed document. If any other file changed, say so first in the report, name the files, and show git diff --stat. Do not revert anything yourself. For a Google Doc target, re-read the doc and confirm its text is unchanged from the snapshot.

Never invent numbers, citations, or legal requirements. Recompute any sum you report. End with the top three findings per reviewer and the list of documents changed. In a dryrun or report run, state that nothing was changed.
