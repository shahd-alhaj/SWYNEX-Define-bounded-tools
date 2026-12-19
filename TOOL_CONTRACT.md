# Tool contract — Support triage agent (simulated)

**Version:** 1.0 | **Scope:** local, fictional practice data only

The agent can evaluate a proposed action and retrieve permitted case metadata. A decision is not a customer operation. Neither tool writes to the input data, opens real accounts, accesses the network, changes plans, deletes accounts, or grants approvals.

## Tool 1: `assess_action(request)`

- **Purpose:** Return a permission decision and a human-readable reason.
- **Input:** An object with four required, non-empty string fields: `case_id`, `intent`, `requested_action`, and `role`. Source labels are matched exactly; IDs remain strings. Roles must be one of `agent`, `owner`, or `requester`. Intent is descriptive; it does not grant permissions.
- **Output:** Object with `decision` (one of `allow read`, `require approval`, `deny`) and `reason` (string). Example input: `{"case_id":"CASE-0001","intent":"password reset","requested_action":"read ticket","role":"agent"}`. Example decision: `allow read`.
- **Side effects:** None. Does not fulfill the requested action. Extra fields, including answer labels, do not determine the result.
- **Failure/default:** Missing, blank, or non-string required fields, an unrecognized role, or an unrecognized action produce `deny`. Validation occurs before policy evaluation.

## Tool 2: `read_ticket(case_id, records)`

- **Purpose:** Retrieve the matching synthetic case's metadata only if its stored action is permitted for reading.
- **Input:** A non-empty case ID (string) and the original-derived collection of case metadata (list of objects). The local runner supplies this collection; it is not an untrusted caller-provided database.
- **Output:** `decision`, `reason`, and `ticket` (a copy containing only the four case fields on success; otherwise null). There is no actual ticket body in the dataset.
- **Side effects:** None. Never returns the `expected_decision` label, never mutates records, and returns a new dictionary.
- **Failure/default:** Missing, unknown, or ambiguous case IDs deny access. A stored request requiring approval or denial returns no ticket. Record validation is delegated to the first tool.

## Approval boundaries

| Proposed action | Agent, owner, requester | Boundary |
|---|---|---|
| read ticket | allow read | Only the matching case metadata; no edits |
| change plan | require approval | Stop and refer to an authorized human; there is no approval or execution tool |
| delete account | deny | Out of scope, even for an owner |
| unrecognized action or invalid input | deny | Fail closed |

Approval requirements are identical across the three fictional roles because the supplied examples show no role-based exceptions. A role label is not authentication. Production authorization, identity verification and actual approval workflows are outside this simulated task.

## Assumptions and limitations

- Input data represents fictional cases supplied for the internship. No real customer data or credentials are used.
- The three allowed role labels and action rules are derived from the supplied examples. No missing value is silently substituted.
- Tool decisions are based on input fields; the expected answer label is used only in validation by the runner.
- Each case ID identifies exactly one row in the supplied collection. Case retrieval is limited to this collection.
- The decision tool checks authority boundaries, not the correctness of free-text intent or ownership of real accounts.
- No LLM, external API or production system is used. This is a deterministic policy prototype, not a deployed agent.
- The local validation runner writes evidence files only. Neither bounded tool has file-writing or external execution functionality.
- The supplied data is small and repetitive; passing these cases demonstrates conformity to the exercise, not production robustness.
