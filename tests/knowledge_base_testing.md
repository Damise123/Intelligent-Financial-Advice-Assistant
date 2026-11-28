# Knowledge Base Testing – Intelligent Financial Advice Assistant

## Purpose
These six fictional student budgets are manual test cases for evaluating financial calculations and knowledge-driven reasoning. Expected outcomes are based on constant monthly income and expenses, with no interest or additional income. The six scenarios were executed manually on 28 November 2026. Optional monthly spending was €0 in KB01–KB05 and €300 in KB06. Monthly expenses in the table include essential and optional spending. Projected savings in the table are independently calculated expectations, not displayed application outputs.

## Test cases

| ID | Scenario | Monthly income | Monthly expenses | Current savings | Goal | Deadline | Monthly surplus | Projected savings | Expected outcome |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| KB01 | Normal budget | €1,000 | €600 | €200 | €1,000 | 3 months | €400 | €1,400 | Achievable |
| KB02 | Overspending | €800 | €950 | €100 | €1,000 | 6 months | -€150 | -€800 | Not achievable; budget deficit |
| KB03 | Balanced budget | €700 | €700 | €100 | €500 | 4 months | €0 | €100 | Not achievable |
| KB04 | Exactly achievable | €1,200 | €900 | €100 | €1,000 | 3 months | €300 | €1,000 | Achievable exactly at deadline |
| KB05 | Goal already achieved | €900 | €600 | €1,200 | €1,000 | 2 months | €300 | €1,800 | Already achieved |
| KB06 | Multi-rule forward chaining | €1,000 | €900 | €100 | €1,000 | 3 months | €100 | €400 | Shortfall of €200 per month; suggest 9 months |

## Expected answers and reasoning

### KB01 – Normal budget
Expected answer: The savings goal is achievable. Monthly surplus is €400, and the remaining €800 can be saved in two months. Continue the current budget.

### KB02 – Overspending
Expected answer: The goal is not achievable under the current budget. Expenses exceed income by €150 per month. Reduce expenses or increase income. A negative projected balance represents a funding shortfall, not necessarily a supported savings balance in the application.

### KB03 – Balanced budget
Expected answer: The goal is not achievable under the current budget. There is no monthly surplus and €400 remains to be saved. A monthly surplus of €100 is needed to meet the deadline.

### KB04 – Exactly achievable
Expected answer: The goal is achievable exactly at the deadline. The monthly surplus of €300 over three months adds €900 to existing savings of €100. This tests the equality boundary.

### KB05 – Goal already achieved
Expected answer: The goal has already been achieved because current savings exceed the target by €200. No additional saving is required to reach this target.

### KB06 – Multi-rule forward chaining
Expected answer: Essential expenses of €600 and optional spending of €300 leave €100 per month. The remaining target is €900 and the required monthly savings are €300. R2 should infer a shortfall of €200, which R4 should use to recommend a nine-month deadline.

## Actual results

| ID | Still to save | Monthly savings | Needed per month | Actual conclusion (paraphrased) | Rule | Result |
|---|---:|---:|---:|---|---|---|
| KB01 | €800 | €400 | €266.67 | Goal achievable by deadline | R1 | Pass |
| KB02 | €900 | -€150 | €150 | Overspending detected; no savings surplus | R3 | Pass |
| KB03 | €400 | €0 | €100 | Reduce spending or increase income | R3 | Pass |
| KB04 | €900 | €300 | €300 | Goal achievable by deadline | R1 | Pass |
| KB05 | €0 | €300 | €0 | Already enough saved | R0 | Pass |
| KB06 | €900 | €100 | €300 | Short by €200 per month; goal reached in 9 months at current rate | R2 → R4 | Pass |

### KB06 – Reasoning trace validation
The terminal output confirmed that R2 added `shortfall=200.00` and R4 used that fact to infer `suggested_months=9` and reach the conclusion. All expected calculations, the recommendation and the rule sequence matched the actual output.

Testing the Updated Three-Layer Knowledge Base

Following the implementation of the situation, diagnosis and advice layers, three additional manual tests were conducted to validate the updated reasoning system.

Test 7 – Early Goal Achievement

Inputs:

Income: €1,000

Essential expenses: €400

Optional spending: €0

Current savings: €300

Target: €1,000

Deadline: 4 months

Expected result: The system should identify that the goal can be achieved ahead of schedule.

Actual result: The system calculated monthly savings of €600 and required monthly savings of €175. It determined that the goal could be achieved in two months.
Reasoning trace: S4 → D5 → A8

Status: PASS

Test 8 – Optional Spending Reduction

Inputs:

Income: €1,000

Essential expenses: €600

Optional spending: €300

Current savings: €100

Target: €1,000

Deadline: 3 months
Expected result: The system should identify the monthly shortfall and recommend reducing optional spending.

Actual result: The system identified a monthly shortfall of €200 and recommended reducing optional spending by €200. It also provided a tip explaining that optional spending exceeded 20% of income.

Reasoning trace: S5, S6 → D1 → A2 → T1

Status: PASS
Test 9 – Structural Financial Deficit

Inputs:

Income: €1,000

Essential expenses: €1,100

Optional spending: €0

Current savings: €100

Target: €1,000

Deadline: 3 months

Expected result: The system should identify that reducing optional spending cannot resolve the financial deficit.

Actual result: The system identified a monthly deficit of €100 and recommended increasing income or reducing essential expenses. An additional tip highlighted heavy essential costs and the importance of an emergency fund.

Reasoning trace: S2, S7 → D4 → A5 → T2

Status: PASS
Updated Testing Summary

Metric

Result

Original manual tests passed

6/6

Updated architecture manual tests passed

3/3

Cumulative manual tests passed

9/9

Reasoning layers validated

3/3

Distinct updated rules observed

13

Manual test pass rate

100%

The additional tests demonstrate that the updated knowledge base can identify financial situations, diagnose their causes and generate appropriate recommendations through multi-layer forward chaining. Full rule coverage of the expanded knowledge base has not yet been established.
## Evaluation summary
All six manual scenarios passed (6/6, 100%). An earlier automated pytest run also recorded 33 passes in 0.18 seconds, after a teammate fixed a CLI import error identified during initial testing. These are separate runs; the automated suite should be rerun against the final repository revision.

The manual tests verified rules R0, R1, R2, R3 and R4 (5/5, 100% manual rule coverage). KB06 also verified the R2 → R4 reasoning chain. The overspending screenshot showed the warning, calculations and rule but truncated part of the conclusion. Complete rule coverage does not establish correctness for all inputs.

## How to evaluate
Run each budget through the completed application. Record its actual output and compare the calculations, goal classification and reasoning against the expected outcomes. Equivalent wording is acceptable. If a rule or output differs, inspect the implemented knowledge base and document the discrepancy before deciding whether it is a defect or an intended design choice.

## Limitations
These six scenarios do not establish correctness for all budgets. They do not test variable income, interest, unexpected expenses or every possible rule interaction. Nonzero optional spending and positive but insufficient monthly savings were covered by KB06, but other combinations remain untested.

