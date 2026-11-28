# Knowledge Base Testing – Intelligent Financial Advice Assistant

## Purpose
These five fictional student budgets are manual test cases for evaluating financial calculations and knowledge-driven reasoning. Expected outcomes are based on constant monthly income and expenses, with no interest or additional income. The five scenarios were executed manually on 28 November 2026. Optional monthly spending was set to €0 in every scenario. Projected savings in the table are independently calculated expectations, not displayed application outputs.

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

| ID | Still to save | Monthly savings | Needed per month | Actual conclusion (paraphrased) | Rule | Result |
|---|---:|---:|---:|---|---|---|
| KB01 | €800 | €400 | €266.67 | Goal achievable by deadline | R1 | Pass |
| KB02 | €900 | -€150 | €150 | Overspending detected; no savings surplus | R3 | Pass |
| KB03 | €400 | €0 | €100 | Reduce spending or increase income | R3 | Pass |
| KB04 | €900 | €300 | €300 | Goal achievable by deadline | R1 | Pass |
| KB05 | €0 | €300 | €0 | Already enough saved | R0 | Pass |

## Evaluation summary
All five manual scenarios passed. An earlier automated pytest run also recorded 33 passes in 0.18 seconds, after a teammate fixed a CLI import error identified during initial testing. These are separate runs; the automated suite should be rerun against the final repository revision.

The manual tests verified rules R0, R1 and R3. The overspending screenshot showed the warning, calculations and rule but truncated part of the conclusion. No claim is made that every knowledge base rule was tested.

## How to evaluate
Run each budget through the completed application. Record its actual output and compare the calculations, goal classification and reasoning against the expected outcomes. Equivalent wording is acceptable. If a rule or output differs, inspect the implemented knowledge base and document the discrepancy before deciding whether it is a defect or an intended design choice.

## Limitations
These five scenarios do not establish correctness for all budgets. They do not test variable income, interest, unexpected expenses or every possible rule interaction. Nonzero optional spending and positive but insufficient monthly savings were not covered by these five scenarios.

## AI acknowledgement
Generative AI assisted with drafting fictional test scenarios and documentation. The student executed the five scenarios and supplied terminal screenshots used to record the actual results.
