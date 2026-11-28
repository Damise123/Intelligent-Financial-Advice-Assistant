# Knowledge Base Testing – Intelligent Financial Advice Assistant

## Purpose
These five fictional student budgets are manual test cases for evaluating financial calculations and knowledge-driven reasoning. Expected outcomes are based on constant monthly income and expenses, with no interest or additional income. The repository is still under development; actual outputs and pass/fail statuses must be recorded after execution. These are proposed tests, not verified system rules or exact output messages.

## Test cases

| ID | Scenario | Monthly income | Monthly expenses | Current savings | Goal | Deadline | Monthly surplus | Projected savings | Expected outcome |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| KB01 | Normal budget | €1,000 | €600 | €200 | €1,000 | 3 months | €400 | €1,400 | Achievable |
| KB02 | Overspending | €800 | €950 | €100 | €1,000 | 6 months | -€150 | -€800 | Not achievable; budget deficit |
| KB03 | Balanced budget | €700 | €700 | €100 | €500 | 4 months | €0 | €100 | Not achievable |
| KB04 | Exactly achievable | €1,200 | €900 | €100 | €1,000 | 3 months | €300 | €1,000 | Achievable exactly at deadline |
| KB05 | Goal already achieved | €900 | €600 | €1,200 | €1,000 | 2 months | €300 | €1,800 | Already achieved |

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

## Actual results

| ID | Actual system output | Pass/fail | Notes |
|---|---|---|---|
| KB01 | Pending | Not run | |
| KB02 | Pending | Not run | |
| KB03 | Pending | Not run | |
| KB04 | Pending | Not run | |
| KB05 | Pending | Not run | |

## How to evaluate
Run each budget through the completed application. Record its actual output and compare the calculations, goal classification and reasoning against the expected outcomes. Equivalent wording is acceptable. If a rule or output differs, inspect the implemented knowledge base and document the discrepancy before deciding whether it is a defect or an intended design choice.

## Limitations
These five scenarios do not establish correctness for all budgets. They do not test variable income, interest, unexpected expenses or every possible rule interaction. The exact implemented knowledge base has not been inspected for this draft.

## AI acknowledgement
Generative AI assisted with drafting fictional test scenarios and documentation. The student should verify the expected outcomes, execute the tests and record the actual results.
