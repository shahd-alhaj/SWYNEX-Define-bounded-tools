# SWYNEX — Define bounded tools

**Agentic AI Development Internship | Task 01 | Simulated support triage**

This project defines and demonstrates two read-only tools and an approval boundary for a fictional support agent. It distinguishes reading a case from actions that require human approval or are prohibited.

## Run the project

Install Python 3 (tested with Python 3.12). No external dependencies, API keys, internet or accounts are needed. Open a terminal in this folder, then run:

```bash
python run_validation.py
```

On Windows, if needed use `py run_validation.py`; on other systems use `python3 run_validation.py`. The program regenerates the outputs, prints the validation log, and exits with a nonzero status if a comparison fails.

## Policy

| Action | Decision |
|---|---|
| Read ticket | allow read |
| Change plan | require approval |
| Delete account | deny |
| Missing/invalid fields or unrecognized action/role | deny |

A plan change is never executed. Account deletion is denied for all roles. Read access is limited to the matching synthetic record metadata. See [TOOL_CONTRACT.md](TOOL_CONTRACT.md) for input/output contracts, assumptions, allowed actions, side effects and limitations.

## Original-to-output workflow

1. Preserve the supplied practice CSV, mock JSON, data dictionary and validation template in `inputs/`, unedited.
2. Check the expected CSV schema, 24 unique case IDs and consistency between CSV and JSON.
3. Make a separate working copy with the four request fields; retain the supplied fifth field, expected_decision, only as the evaluation reference.
4. Evaluate each case deterministically using the action allowlist and documented role/field checks.
5. Compare every observed decision to its supplied expected label, producing `case_results.csv`.
6. Validate normal, missing, denied, approval, invalid, read-boundary and non-mutation cases; save expected and observed results with evidence.
7. Compare the original CSV's SHA-256 before and after running the demonstration.

## Files

| Path | Purpose |
|---|---|
| `TOOL_CONTRACT.md` | Required deliverable: tool specifications and approval boundaries |
| `triage_tools.py` | Read-only tool implementation |
| `run_validation.py` | Local demonstration and reproducible validation |
| `inputs/practice-data.csv` | Original supplied input: 24 fictional records |
| `inputs/mock-input.json` | Supplied equivalent JSON input |
| `inputs/data-dictionary.csv` | Field definitions; string IDs and fictional labels |
| `inputs/validation-template.csv` | Supplied evidence table structure |
| `outputs/working_input.json` | Separate working input without expected-answer labels |
| `outputs/case_results.csv` | Dataset-level expected vs observed decisions |
| `outputs/validation_results.csv` | Validation table matching the supplied template columns |
| `outputs/validation_evidence.json` | Detailed inputs, expected and observed results for each test |
| `outputs/validation_log.txt` | Human-readable run summary |

## Data and security

The four input files were supplied with the SWYNEX simulated assignment. Additional edge cases are clearly labeled synthetic in the validation results. No real customer information, credentials, proprietary APIs or production systems are involved. Missing values are rejected rather than imputed. Expected labels are never used to decide tool outcomes.

This Python prototype simulates action authorization without executing customer operations. It cannot verify real identities, perform real support triage, or complete human approvals. The small dataset does not establish production security.

## Demonstration result

See the generated [validation log](outputs/validation_log.txt), [all case results](outputs/case_results.csv), and [validation evidence](outputs/validation_evidence.json). A PASS means the observed output matched the explicit expected value for that run, not that this simulation is production-ready.
