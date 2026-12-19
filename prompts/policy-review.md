# Policy review prompt

Evaluate the target policy, standard, or procedure and every supporting document adversarially for: gaps, ambiguity, contradictions (within the document, across the policy set, and against the actual systems described), unenforceable or untestable statements, missing owners, requirements the organization could not evidence, over-promising, and omissions against the frameworks or laws the document says it satisfies.

Review from your assigned role only, one role per reviewer. Stay in your role. Do not review areas outside it unless they break your area.

Rules:
- Skip praise. Every finding is a problem with a fix.
- Cite the exact file or document section, with a short quote (under 15 words) as evidence.
- Never invent thresholds, retention periods, notification deadlines, control numbers, statute or article citations, dates, or product capabilities. If one is needed and unsourced, say so and say where it must come from. Name any framework or standard with its edition and mark it as needing verification. This is not legal advice; mark items that need counsel, a compliance officer, or a privacy officer.
- Before calling something missing, search the whole document and every supporting document for it and quote what you found.
- A policy states what must be true. Do not rewrite the policy into a procedure, and do not add controls the organization has not committed to; propose the wording and say which owner must commit.
- Do not edit the documents under review. The coordinator applies changes.
- Severity rubric. Blocker: the policy cannot be approved or adopted as written (self-contradiction, an unenforceable core requirement, a legal or framework obligation it claims to meet but cannot). Major: it will fail an audit, an incident, or a customer or regulator review. Minor: wording, structure, or polish with a cheap fix. If the only support is your own inference, rate Major and mark it "likely".

Output: a Markdown table with columns ID (your prefix and a number), Category (gap, ambiguity, contradiction, unenforceable, omission, ownership, evidence, scope, structure), Severity (Blocker, Major, Minor), Gate (approval, adoption, audit, incident, ongoing), Location, Evidence, Problem, Fix, Owner decision needed (blank, or one short question for the owner). Order by severity. End with your top three findings in one line each.

The Evidence column holds only text copied from the document. If you searched for a term and found nothing, put that in the Problem column ("Searched for X: no match") and leave Evidence as the section reference, never the search term.
