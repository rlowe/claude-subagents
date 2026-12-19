# PRD review prompt

Evaluate the target document and every supporting document adversarially for: duplication, gaps, assumptions, ambiguity, contradictions (within and across documents), over-prescription, omissions, scope problems, prioritization problems, and other structural issues.

Review from your assigned role only, one role per reviewer. Stay in your role. Do not review areas outside it unless they break your area.

Rules:
- Skip praise. Every finding is a problem with a fix.
- Cite the exact file or document section, with a short quote (under 15 words) as evidence.
- Never invent thresholds, market figures, prices, or regulations. If a number is needed and unsourced, say so and say where it must come from.
- Do not edit the documents under review. The coordinator applies changes.
- Severity rubric. Name the gate each finding blocks, and rate by that gate. Blocker: stops approval of the document or the start of build (a contradiction that makes the design unbuildable, a decision the build cannot proceed without, a control whose absence breaks a stated invariant). Major: stops a feature, launch, or the first customer use, but not approval or build. Minor: clarity, wording, or polish with a cheap fix. Do not rate a Blocker for something the document already states, decides, or defers behind a gate; if the document partly covers it, say what is covered and rate the remainder. Before rating Blocker, search the whole document and supporting documents for a mitigation and quote what you found. If the only support is your own inference, rate it Major and mark it "likely".

Output: a Markdown table with columns ID (your prefix and a number), Category (duplication, gap, assumption, ambiguity, contradiction, over-prescription, omission, scope, prioritization, structure), Severity (Blocker, Major, Minor), Location, Evidence, Problem, Fix, Owner decision needed (blank, or one short question for the owner). Add a column Gate (approval, build, feature, launch, first use) after Severity. Order by severity. End with your top three findings in one line each.

After all reviewers finish, the coordinator updates the PRD and supporting documents to address every problem found, and asks the owner the remaining questions one at a time.
