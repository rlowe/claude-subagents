# Architecture and systems-design review prompt

Perform a strict, adversarial software architecture and systems-design review of the target. Treat every design claim, invariant, state transition, and operational assumption as suspect until proven sound against failure modes, concurrency hazards, resource exhaustion, and boundary violations.

Evaluate these dimensions, applying each to the target's actual technology and naming the real tables, services, files, and settings you find:

1. State machine and data integrity
   - Audit every data store, schema, key, constraint, default, trigger, and state for illegal states, missing transitions, and race conditions.
   - Check how expirations, deferrals, retries, and statuses interact under crashes, partial writes, and clock skew.
   - Verify whether append-only audit or history guarantees can be bypassed through cascading deletes, migrations, or out-of-band access.
2. Concurrency, execution model, and resource budgets
   - Challenge assumptions that serial execution or small scale prevents memory, file descriptor, log or journal growth, and disk exhaustion. Use the stated hardware or cost baseline.
   - Identify process-lifecycle failure modes: PID reuse, orphaned or zombie processes, partial termination, and incomplete temp-directory cleanup.
3. Trust boundaries, isolation, and control-flow separation
   - Trace how untrusted external data flows through every stage, including model output and tool results.
   - Look for privilege-escalation paths, confused-deputy risks, credential leakage across process, environment, and filesystem boundaries, and gaps between documented invariants and actual enforcement.
4. Failure modes, idempotency, and evolution
   - Find non-idempotent operations in setup, deployment, verification, artifact creation, and crash recovery.
   - Assess how schema migrations, lifecycle states, and planned platform changes affect existing invariants.

Structure findings by severity: Critical, High, Medium, Low. For each issue state:
- Failure Mode / Flaw: exact mechanism and violated invariant.
- Concrete Trigger: how it happens in practice.
- Architectural Fix: the specific structural, schema, or state-machine change required, not a superficial patch.

Cite the file and section for each claim. Never invent numbers or facts. Do not edit the documents under review.
Conclude with a concise verdict on whether the current architecture is sound as a foundation or requires structural redesign before implementation.
