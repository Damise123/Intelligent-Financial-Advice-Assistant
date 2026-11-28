# Testing and Evaluation Report – Intelligent Financial Advice Assistant

## 1. Objective
Evaluate the accuracy of financial calculations, input validation, financial recommendations and knowledge-driven reasoning. This report addresses proposal feedback requesting ownership of test case design, validation criteria, acceptance testing and evaluation metrics.

## 2. Methodology
The testing approach combines automated Pytest checks with six fictional budget scenarios executed manually on 28 November 2026. Expected values were calculated independently and compared with application output. The automated suite covers CLI behaviour, the inference engine and financial acceptance tests. See `../tests/acceptance_criteria.md`, `../tests/knowledge_base_testing.md` and `../tests/test_knowledge_base.py`.

## 3. Evaluation metrics

| Metric | Definition | Observed result |
|---|---|---|
| Automated test pass rate | Passed / collected tests | 45 passes reported; 100% if 45 collected with no skips or failures |
| Manual test pass rate | Successful scenarios / scenarios executed | 9/9 (100%) |
| Manual rule coverage | Distinct rules observed / existing rules | 13/23 (56.23%) |
| Multi-rule financial chain coverage | Existing explicit financial chains verified | 1/1 (R2 → R4) |
| Manual recommendation agreement | Conclusions consistent with expected outcomes | 6/6 recorded; part of KB02 conclusion was truncated in screenshot |
| Successful test executions | Automated passes + manual passes | 54 (includes overlapping scenarios) |
| Defects identified and retested | Known defects reported and checked after correction | 1 CLI import defect |

### Updated Rule and Reasoning Chain Coverage

The updated knowledge base contains 23 rules. Manual testing verified 13 of these rules, achieving 56.52% manual rule coverage. Three multi-layer reasoning chains were successfully validated:

- S4 → D5 → A8: Early goal achievement.
- S5, S6 → D1 → A2 → T1: Optional spending reduction.
- S2, S7 → D4 → A5 → T2: Structural financial deficit.

All 45 automated tests passed in 0.31 seconds. Full combined automated and manual rule coverage has not yet been measured.

## 4. Knowledge representation and reasoning evaluation
Financial calculations produce three initial facts: `remaining_target`, `monthly_savings` and `needed_per_month`. Knowledge is represented using Rule objects containing a name, description, required premises, a condition and a function that concludes new facts. The engine applies eligible rules in priority order, does not overwrite existing facts and records the facts used and added in each firing.

| Rule | Behaviour | Manual evidence |
|---|---|---|
| R0 | Target already covered | KB05 |
| R1 | Positive surplus meets required savings | KB01, KB04 |
| R2 | Positive surplus below requirement generates shortfall | KB06 |
| R3 | Zero or negative surplus produces corrective advice | KB02, KB03 |
| R4 | Uses shortfall to infer a longer deadline | KB06 |

### Forward chaining evidence
KB06 uses income €1,000, essential expenses €600, optional spending €300, current savings €100, target €1,000 and deadline three months. The calculations produce a remaining target of €900, monthly savings of €100 and required monthly savings of €300.

- R2 uses the monthly savings and required savings facts to infer `shortfall = 200`.
- R4 consumes that newly inferred fact along with monthly savings and remaining target to infer `suggested_months = 9` and produce a conclusion.
- The observed CLI trace shows R2 followed by R4, matching the expected sequence.

This demonstrates a real dependency between rules rather than only isolated rule execution. However, the chain is short and its financial conclusions still depend heavily on arithmetic.

## 5. Defect identification and retesting
An initial automated run exposed a CLI import of the deleted `src.placeholders` module. The issue was reported to the team. A teammate corrected the import, and the subsequent test run passed. This illustrates the value of regression testing after code changes.

## 6. Critical evaluation and future improvements
The results support correctness within the tested scope. Boundary cases include an exactly achievable target, zero surplus and a target already covered by savings. The new automated test file also contains checks for rule priority, trace dependencies and deadline rounding.

The current knowledge base contains only five rules and one explicit multi-rule financial chain. Rule coverage measures whether rules were exercised, not whether all conditions, interactions or real-world budgets are correct. Optional spending is included in the calculation but the current rules do not specifically recommend how much optional spending to reduce. Constant income and expenses are assumed; unexpected costs, interest and variable income are not modelled. No financial expert validation or representative real-world dataset evaluation has been performed in the documented tests.

Future work should introduce rules that identify adjustable spending, determine whether spending reductions can close a shortfall, and recommend alternatives when reductions are insufficient. These are proposed enhancements, not implemented or tested features. Additional acceptance tests should verify each new rule and its interactions, including competing recommendations.

## 6.5 Evaluation of the Updated Three-Layer Architecture

Updated Evaluation Metrics

Evaluation metric

Result

Automated tests executed

45

Automated tests passed

45

Automated tests failed

0

Automated test pass rate

100%

Automated execution time

0.31 seconds

Original manual tests passed

6/6

Updated manual tests passed

3/3

Cumulative successful test executions

54

Reasoning layers validated

3/3

Distinct updated rules observed manually

13
## Regression Testing

Following changes to the knowledge base, the entire automated test suite was executed again. All 45 tests passed without failures. This provides evidence that the updated implementation continues to satisfy the behaviours covered by the automated tests.

## Reasoning Evaluation

The updated knowledge base separates reasoning into three layers:

Situation rules identify financial circumstances.

Diagnosis rules determine the causes of financial problems.

Advice rules generate appropriate recommendations.

Three additional manual scenarios were conducted to evaluate the interaction between these layers.

The results demonstrated successful reasoning chains for early goal achievement, optional spending reductions and structural financial deficits. The system also generated additional financial tips where appropriate.

## Comparison with the Original Implementation

The original knowledge base contained five rules and relied heavily on financial calculations. The updated implementation introduces intermediate facts and diagnoses before producing recommendations.

This strengthens the knowledge-driven component because recommendations depend on inferred financial circumstances rather than only calculated values.



## 7. Conclusion
The six manual scenarios and 41 reported automated passes provide evidence of successful testing of the current assistant. All five existing rules were exercised manually, and the R2 → R4 trace demonstrates forward chaining. The results do not establish that the assistant is bug-free or that its recommendations are suitable for every financial situation. Final acceptance should follow a fresh test run on the submission revision.

