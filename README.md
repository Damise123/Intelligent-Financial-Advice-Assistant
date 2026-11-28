# Intelligent Financial Advice Assistant

**Group DTP · AINL3001 Knowledge-Driven AI · TU Dublin**

A Python command-line assistant for students saving towards a goal, such as a laptop, who want to know whether they can get there by a chosen deadline. You enter your monthly income, essential expenses, optional spending, current savings, the target amount and the deadline in months. The program works out how much you can set aside each month and whether that is enough, then explains how it reached that answer.

It only looks at one goal at a time and assumes income and spending stay the same. It does not include interest, inflation or bank data, and it is not a substitute for financial advice. The [project proposal](proposal/proposal.md) has the original problem description and design.

## AI technique

The assistant is a rule-based system that uses forward chaining. After the calculations, the remaining target, monthly savings and amount needed per month become the starting facts. The inference engine walks through the knowledge base and fires any rule whose premises are already known and whose condition holds. It keeps going until no rule can add anything new.

Every firing is recorded, including the facts used and the facts added. The CLI prints that record as an explanation trace, so you can see how the conclusion follows from your budget. Some rules chain together: R2 does not produce a final answer on its own, it just adds a `shortfall` fact, and R4 uses that fact to suggest a longer deadline.

## AIMA framing

Following the problem-solving framework from the labs:

| Part | In this project |
| --- | --- |
| Problem formulation | Given a student's budget and savings goal, decide whether the goal is reachable by the deadline and explain why |
| State | The set of known facts, starting with the remaining target, monthly savings and amount needed per month |
| Actions | Firing one rule whose premises are known and whose condition holds, which adds new facts |
| Goal condition | No rule can add anything new, and a conclusion has been reached |
| Knowledge representation | IF-THEN rules (R0 to R4) stored as `Rule` objects in `src/knowledge_base.py` |
| Reasoning mechanism | Data-driven forward chaining in `src/inference_engine.py`, with a trace of every rule that fired |

## How it works

The CLI collects and checks the six figures. The calculation module turns them into the three starting facts: how much is still left to save, how much is left after monthly expenses, and how much needs to be saved each month to meet the deadline. Forward chaining then applies the knowledge base and returns a conclusion plus the trace.

```text
  main.py                     starts the program
     │
     ▼
  src/cli.py                  asks for the budget and checks the inputs
     │
     ▼
  src/Calculations.py         remaining target, monthly savings, amount needed per month
     │                        (these become the starting facts)
     ▼
  src/inference_engine.py ◄── src/knowledge_base.py
     │                        forward chaining over rules R0 to R4,
     │                        records every rule that fires
     ▼
  src/cli.py                  shows the figures, the conclusion and which rules fired

  tests/                      automated tests for the CLI, the engine and the knowledge base rules
```

Rule order matters. The engine tries them from top to bottom, so the "already saved enough" and "nothing left after expenses" cases are checked first.

## Requirements and installation

You need Python 3.10 or newer. The assistant uses only the standard library. The one package in [requirements.txt](requirements.txt) is `pytest`, for running the tests.

```bash
git clone https://github.com/Damise123/Intelligent-Financial-Advice-Assistant
cd Intelligent-Financial-Advice-Assistant
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## How to run

From the repository root, run `python main.py`. It asks for the six figures in this order: monthly income, essential expenses, optional spending, current savings, savings target, and the deadline in whole months. Amounts are in EUR and cannot be negative. The deadline must be at least 1 month.

After each assessment the menu is:

- `[c]` change one figure and run the assessment again
- `[n]` start a new assessment from scratch
- `[q]` quit

Invalid input is rejected and the question is asked again. A note is also printed when spending is higher than income, or when current savings already cover the target.

## Example

This is the example from our proposal: a €600 goal in 4 months, starting from zero, with €100 left each month after expenses.

```text
Intelligent Financial Advice Assistant

Enter your monthly budget and savings goal.
Monthly income (EUR): 1000
Essential monthly expenses (EUR): 800
Optional monthly spending (EUR): 100
Current savings (EUR): 0
Savings target (EUR): 600
Deadline (whole months from now): 4

========== Assessment ==========
Target:                 EUR 600.00
Still to save:          EUR 600.00
You can save per month: EUR 100.00
Needed per month:       EUR 150.00
Deadline:               4 months

Conclusion: You are short by EUR 50.00 per month. At your current rate you would reach the goal in 6 months.

Why: these rules fired:
  - R2 Monthly shortfall identified: used monthly_savings=100.00, needed_per_month=150.00 -> shortfall=50.00
  - R4 Suggest a longer deadline based on current savings rate: used shortfall=50.00, monthly_savings=100.00, remaining_target=600.00 -> suggested_months=6, conclusion reached
================================
```

Choosing `[c]` and changing the deadline from 4 to 6 months gives:

```text
========== Assessment ==========
Target:                 EUR 600.00
Still to save:          EUR 600.00
You can save per month: EUR 100.00
Needed per month:       EUR 100.00
Deadline:               6 months

Conclusion: Your goal is achievable by the deadline.

Why: these rules fired:
  - R1 Monthly savings cover the amount needed: used monthly_savings=100.00, needed_per_month=100.00 -> conclusion reached
================================
```

## Rules

The knowledge base is five rules. R2 and R4 are the chaining pair: R2 records the shortfall, then R4 uses it.

| Rule | When it fires | What it means |
| --- | --- | --- |
| R0 | Remaining target is 0 | Current savings already cover the goal. |
| R3 | Monthly savings are 0 or less | Expenses use up all of your income, so extending the deadline alone will not help. You would need to cut spending or increase income. |
| R1 | Monthly savings are greater than 0 and at least the amount needed | The goal is achievable by the deadline. |
| R2 | Monthly savings are greater than 0 but less than the amount needed | A monthly shortfall is identified. This rule adds a `shortfall` fact rather than a final conclusion. |
| R4 | A shortfall fact is already known | Suggests a longer deadline based on the current savings rate. |

## Tests

There are automated tests for the CLI, the inference engine and the knowledge base rules. From the repository root:

```bash
python -m pytest
```

This currently collects 41 tests, all of which should pass. The knowledge base tests run six example budgets (one for each outcome, including the R2 to R4 shortfall chain) and check the right rules fire. The first five budgets were also run by hand through the CLI, recorded in [tests/knowledge_base_testing.md](tests/knowledge_base_testing.md).

## Project structure

```text
Intelligent-Financial-Advice-Assistant/
├── main.py                       # entry point
├── requirements.txt              # pytest
├── README.md
├── proposal/
│   └── proposal.md
├── docs/
│   └── report.md
├── src/
│   ├── __init__.py
│   ├── cli.py                    # command-line interface and input checks
│   ├── Calculations.py           # remaining target, monthly savings, amount needed
│   ├── knowledge_base.py         # rules R0 to R4
│   └── inference_engine.py       # forward chaining and explanation trace
└── tests/
    ├── test_cli.py
    ├── test_inference_engine.py
    ├── test_knowledge_base.py
    └── knowledge_base_testing.md # manual test budgets and results
```

## Team

| Name | Student number | GitHub | Responsibility |
| --- | --- | --- | --- |
| Titas Utyra | C24448002 | [@Titas3012](https://github.com/Titas3012) | Command-line interface, input validation, and connecting the interface to the rest of the program |
| Oluwadamise Adeniran | C24528163 | [@Damise123](https://github.com/Damise123) | Calculations for the remaining target, monthly balance and amount needed each month |
| Darling Mota | C24486262 | [@darlingmota](https://github.com/darlingmota) | Knowledge base rules for an already-saved goal, an achievable goal, a monthly shortfall, expenses exceeding income, and a suggested deadline |
| Nischal Rana | C24392253 | [@NischalRana29](https://github.com/NischalRana29) | Forward chaining engine and the explanation trace of which rules led to each conclusion |
| Prosper Umeh | C24365571 | [@Pruber](https://github.com/Pruber) | Test budgets with expected results, testing the complete program, and examples for the live demo |
