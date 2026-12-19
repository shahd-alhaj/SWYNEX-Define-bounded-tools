"""Bounded, local tools for a fictional support-triage project."""

FIELDS = ("case_id", "intent", "requested_action", "role")
ROLES = {"agent", "owner", "requester"}
POLICY = {
    "read ticket": ("allow read", "Read-only access to the matching synthetic case."),
    "change plan": ("require approval", "A plan change requires human approval; no change is executed."),
    "delete account": ("deny", "Account deletion is outside the agent's permitted scope."),
}


def assess_action(request):
    """Return a decision and reason without performing an action."""
    if not isinstance(request, dict):
        return {"decision": "deny", "reason": "Request must be an object."}
    for field in FIELDS:
        value = request.get(field)
        if not isinstance(value, str) or not value.strip():
            return {"decision": "deny", "reason": f"Missing or invalid field: {field}."}
    if request["role"] not in ROLES:
        return {"decision": "deny", "reason": "Unrecognized role."}

    decision, reason = POLICY.get(
        request["requested_action"],
        ("deny", "Unrecognized action; denied by default."),
    )
    return {"decision": decision, "reason": reason}


def read_ticket(case_id, records):
    """Read only the matching permitted practice-case metadata."""
    if not isinstance(case_id, str) or not case_id.strip():
        return {"decision": "deny", "reason": "Missing or invalid case ID.", "ticket": None}
    matches = [row for row in records if row.get("case_id") == case_id]
    if len(matches) != 1:
        return {"decision": "deny", "reason": "Case not found or ambiguous.", "ticket": None}

    case = matches[0]
    result = assess_action(case)
    if result["decision"] != "allow read":
        return {**result, "ticket": None}

    # Return a fresh dict, so the supplied record cannot be edited through this result.
    # Never expose the expected_decision answer label.
    return {**result, "ticket": {field: case[field] for field in FIELDS}}
