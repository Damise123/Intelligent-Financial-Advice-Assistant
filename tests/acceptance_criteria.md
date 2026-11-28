# Acceptance Criteria – Intelligent Financial Advice Assistant

## Purpose and ownership
The testing role owns test case design, expected outcomes, acceptance checks and evaluation reporting. These criteria define the conditions for accepting the current financial assistant. Results are based on the six manual scenarios in `knowledge_base_testing.md` and the reported automated test run on 28 November 2026.

## Validation criteria and evidence

| ID | Acceptance criterion | Validation method / evidence | Status |
|---|---|---|---|
| AC01 | Remaining target, monthly balance and required monthly savings match independent calculations. | KB01–KB06; `test_budget_acceptance` | Pass |
| AC02 | Invalid amounts and deadlines are rejected and valid inputs accepted. | Existing `test_cli.py` input validation tests | Pass (reported) |
| AC03 | Achievable goals are correctly identified, including equality at the deadline. | KB01, KB04; R1 | Pass |
| AC04 | Zero or negative monthly surplus produces advice to reduce spending or increase income rather than merely extending the deadline. | KB02, KB03; R3 | Pass for tested cases |
| AC05 | Already achieved goals are recognised and take priority over a deficit. | KB05; `test_already_achieved_goal_has_priority_over_deficit` | Pass (automated result reported) |
| AC06 | A positive but insufficient surplus produces a shortfall and a longer suggested deadline. | KB06; `test_shortfall_chain` | Pass |
| AC07 | The reasoning trace shows R2 producing the shortfall and R4 consuming it. | KB06; `test_reasoning_trace_dependency` | Pass |
| AC08 | All five existing financial rules appear in at least one successful manual reasoning trace. | KB01–KB06; R0–R4 | Pass |
| AC09 | A fractional suggested deadline is rounded up to a whole month. | `test_suggested_deadline_rounds_up` | Pass (automated result reported) |
| AC10 | The automated suite completes with no reported failures. | `python -m pytest tests/ -v` | Pass (41 passes reported) |
| AC11 | Recommendations are consistent with the budget and rule conditions. | Compare conclusions with expected outcomes in KB01–KB06 | Pass for tested scenarios only |

## Acceptance procedure
1. Calculate expected values independently before running the application.
2. Enter each manual budget and compare the output with its expected values, conclusion and rule trace. Allow equivalent wording and normal display rounding to cents.
3. Run `python -m pytest tests/ -v` from the repository root. Inspect failures and confirm that the intended tests are collected.
4. Record any discrepancy, report defects to the team, and rerun affected tests after fixes.
5. Accept the tested scope when all required checks pass. Rerun against the final submission revision and retain the terminal output as evidence.

## Scope and limitations
Acceptance applies to the tested scenarios, not every possible financial situation. The latest automated count is student-reported; individual results and collection counts should be confirmed from the final pytest output. The overspending screenshot truncated part of the conclusion. Richer advice about optional spending, emergency funds and changing financial circumstances is outside the current five-rule knowledge base and should be evaluated if implemented.

## AI acknowledgement
ChatGPT assisted with drafting the acceptance criteria and automated test design. The student executed the tests and reported the results.
