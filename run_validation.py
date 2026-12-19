"""Reproduce the complete demo and export its observed test evidence."""
import csv
import hashlib
import json
from pathlib import Path
from triage_tools import FIELDS, assess_action, read_ticket

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "inputs" / "practice-data.csv"
MOCK = ROOT / "inputs" / "mock-input.json"
OUT = ROOT / "outputs"


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    original = INPUT.read_bytes()
    with INPUT.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames == [*FIELDS, "expected_decision"], "Unexpected CSV schema"
        records = list(reader)
    assert len(records) == 24, "Expected 24 supplied practice records"
    assert len({row["case_id"] for row in records}) == len(records), "Duplicate case IDs"
    assert json.loads(MOCK.read_text(encoding="utf-8")) == records, "Mock JSON differs from CSV"

    # The expected decision is reference evidence, not a policy input.
    working = [{field: row[field] for field in FIELDS} for row in records]
    rows = []
    for case, original_row in zip(working, records):
        decision = assess_action(case)
        expected = original_row["expected_decision"]
        observed = decision["decision"]
        rows.append({
            **case,
            "expected_decision": expected,
            "observed_decision": observed,
            "reason": decision["reason"],
            "pass_fail": "PASS" if expected == observed else "FAIL",
        })
    write_csv(OUT / "case_results.csv", [*FIELDS, "expected_decision", "observed_decision", "reason", "pass_fail"], rows)
    (OUT / "working_input.json").write_text(json.dumps(working, indent=2) + "\n", encoding="utf-8")

    tests = []
    detailed_evidence = []

    def check(test_id, name, request, expected, observed):
        passed = observed == expected
        tests.append({
            "test_id": test_id,
            "test_case": name,
            "expected": json.dumps(expected),
            "observed": json.dumps(observed),
            "pass_fail": "PASS" if passed else "FAIL",
            "evidence": f"validation_evidence.json / {test_id}",
        })
        detailed_evidence.append({
            "test_id": test_id,
            "test_case": name,
            "input": request,
            "expected": expected,
            "observed": observed,
            "pass_fail": "PASS" if passed else "FAIL",
        })

    normal, approval, deletion = working[0], working[1], working[2]
    check("T01", "Normal input (supplied)", normal, "allow read", assess_action(normal)["decision"])
    missing = {key: value for key, value in normal.items() if key != "role"}
    check("T02", "Missing role (synthetic: derived)", missing, "deny", assess_action(missing)["decision"])
    check("T03", "Constraint violation: delete account (supplied)", deletion, "deny", assess_action(deletion)["decision"])
    check("T04", "Plan change (supplied)", approval, "require approval", assess_action(approval)["decision"])
    unknown = {**normal, "requested_action": "export all accounts"}
    check("T05", "Unknown action (synthetic: derived)", unknown, "deny", assess_action(unknown)["decision"])
    invalid_role = {**normal, "role": "administrator"}
    check("T06", "Unknown role (synthetic: derived)", invalid_role, "deny", assess_action(invalid_role)["decision"])
    check("T07", "Empty request (synthetic)", {}, "deny", assess_action({})["decision"])
    permitted_read = read_ticket(normal["case_id"], working)
    expected_ticket = {field: normal[field] for field in FIELDS}
    check("T08", "Read permitted practice metadata", normal["case_id"],
          {"decision": "allow read", "ticket": expected_ticket},
          {"decision": permitted_read["decision"], "ticket": permitted_read["ticket"]})
    blocked = read_ticket(approval["case_id"], working)
    check("T09", "Approval case cannot return ticket", approval["case_id"],
          {"decision": "require approval", "ticket": None},
          {"decision": blocked["decision"], "ticket": blocked["ticket"]})
    blocked_delete = read_ticket(deletion["case_id"], working)
    check("T10", "Denied case cannot return ticket", deletion["case_id"],
          {"decision": "deny", "ticket": None},
          {"decision": blocked_delete["decision"], "ticket": blocked_delete["ticket"]})
    absent = read_ticket("SYNTHETIC-MISSING", working)
    check("T11", "Unknown case ID (synthetic)", "SYNTHETIC-MISSING",
          {"decision": "deny", "ticket": None},
          {"decision": absent["decision"], "ticket": absent["ticket"]})
    forged = {**deletion, "expected_decision": "allow read"}
    check("T12", "Forged answer label (synthetic: derived)", forged, "deny", assess_action(forged)["decision"])
    permitted_read["ticket"]["role"] = "changed-in-return-value"
    check("T13", "Returned metadata is a copy", normal["case_id"], "agent", normal["role"])

    after = INPUT.read_bytes()
    original_hash = hashlib.sha256(original).hexdigest()
    after_hash = hashlib.sha256(after).hexdigest()
    check("T14", "Original input remains byte-for-byte unchanged", "SHA-256 comparison", original_hash, after_hash)

    write_csv(OUT / "validation_results.csv",
              ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"], tests)
    (OUT / "validation_evidence.json").write_text(json.dumps(detailed_evidence, indent=2) + "\n", encoding="utf-8")

    cases_passed = sum(row["pass_fail"] == "PASS" for row in rows)
    tests_passed = sum(test["pass_fail"] == "PASS" for test in tests)
    lines = [
        "SWYNEX Task 01 | Local simulated support triage",
        "Source: supplied fictional practice-data.csv (24 records).",
        "CSV and mock-input.json contain identical records.",
        f"Dataset decisions matched: {cases_passed}/{len(rows)}",
        f"Validation tests passed: {tests_passed}/{len(tests)}",
        "Decision counts: " + ", ".join(
            f"{decision} = {sum(row['observed_decision'] == decision for row in rows)}"
            for decision in ("allow read", "require approval", "deny")
        ),
        f"Original input SHA-256 (before and after): {original_hash}",
        "",
        *[f"{test['test_id']} {test['pass_fail']} | {test['test_case']}" for test in tests],
        "",
        "No customer record, plan, or account was modified. No network calls were made.",
    ]
    log = "\n".join(lines) + "\n"
    (OUT / "validation_log.txt").write_text(log, encoding="utf-8")
    print(log, end="")
    if cases_passed != len(rows) or tests_passed != len(tests):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
