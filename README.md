# Intelligent Financial Advice Assistant

**Group DTP · AINL3001 Knowledge-Driven AI · TU Dublin**  
TU850 BSc in Data Science and Artificial Intelligence · Dr. Bianca Schoen-Phelan

A Python command-line assistant for students saving towards a goal, such as a laptop, who want to know whether they can get there by a chosen deadline. You enter six figures: monthly income, essential expenses, optional spending, current savings, the target amount and the deadline in whole months. The program works out how much you can set aside each month and whether that is enough, then explains how it reached that answer.

The calculations only produce the numbers. A knowledge base of 23 IF-THEN rules then turns those numbers into named facts, works out what is causing the situation, and gives a recommendation. Every assessment prints a reasoning trace, so you can follow the chain of rules that led to the advice.

It only looks at one goal at a time and assumes income and spending stay the same. It does not include interest, inflation or bank data, and it is not a substitute for financial advice. The [project proposal](proposal/proposal.md) has the original problem description and design.

## Why this is knowledge-driven AI

A savings calculator can tell you that you are short by EUR 50 a month. That is arithmetic, and it is useful, but it is not yet advice. The same shortfall can mean two different things: maybe optional spending is large enough to close the gap, or maybe even cutting it completely would not be enough. Those conclusions are not sitting in the raw numbers. They come from knowledge about the budget, written as rules.

We designed the assistant around a few goals:

- The calculator should only supply figures. The knowledge base should decide what those figures mean and what to recommend.
- The system should cover a useful range of situations, not just "on track" versus "short". It should tell apart a shortfall you can fix by cutting optional spending, one you cannot fix that way, a deficit caused by lifestyle spending, a structural deficit where essentials are too high for income, breaking even with or without optional spending to cut, being on track, being ahead of schedule, and having already reached the goal.
- Knowledge should be represented as named facts with clear conditions, not buried in a long `if`/`else` tree. For example, optional spending is treated as high when it is over 20% of income, and essentials are treated as heavy when they take more than 70% of income.
- Advice should come from a chain of reasoning, not from one isolated rule. A typical path is: a situation rule records a shortfall, a diagnosis rule decides whether cutting optional spending would close it, and an advice rule writes the recommendation.
- The user should be able to see that chain. The inference engine records every rule that fires, which facts it used and which facts it added, and the CLI prints that record as an explanation.

Those choices are what make this a knowledge-driven system rather than a calculator with some printed messages attached.

## AIMA framing

The project follows the problem-solving framework used in the labs, based on AIMA (*Artificial Intelligence: A Modern Approach*):

| Part | In this project |
| --- | --- |
| Problem formulation | Given a student's budget and one savings goal, decide whether the goal is reachable by the deadline, work out why, and explain the recommendation |
| State | The set of known facts (a dictionary of name to value). This starts with the six input figures plus the three calculated figures, and grows as rules add situation, diagnosis and advice facts |
| Actions | Firing one rule whose premises are already known and whose condition holds, which adds new facts |
| Goal condition | No rule can add anything new (a fixed point is reached), and a conclusion has been produced |
| Percepts / inputs | The six figures typed in at the prompt: monthly income, essential expenses, optional spending, current savings, savings target, and deadline in whole months |
| Knowledge representation | 23 IF-THEN rules stored as `Rule` objects in `src/knowledge_base.py`, organised in three layers plus tips |
| Reasoning mechanism | Data-driven forward chaining in `src/inference_engine.py` (repeated modus ponens), with a trace of every rule that fired |

The engine itself knows nothing about money. It only knows how to apply `Rule` objects to a fact dictionary. All of the financial knowledge lives in the knowledge base, which is why we can test the engine with toy rules and the knowledge base with real budgets separately.

## Knowledge representation

Facts are just named values in a dictionary. There are five kinds, and they are built up in order.

### Input facts

These are the six figures collected by the CLI:

| Fact | Meaning |
| --- | --- |
| `income` | Monthly take-home income, in EUR |
| `essential_expenses` | Essential monthly costs, in EUR |
| `optional_spending` | Optional monthly spending, in EUR |
| `current_savings` | Amount already saved towards the goal, in EUR |
| `target` | The savings goal, in EUR |
| `deadline_months` | Deadline, as a whole number of months from now |

### Calculated facts

`src/Calculations.py` turns the inputs into three starting figures for the reasoner. These are still numbers, not advice:

| Fact | How it is worked out |
| --- | --- |
| `remaining_target` | `max(target - current_savings, 0)`, rounded to two decimal places |
| `monthly_savings` | `income - essential_expenses - optional_spending`, rounded to two decimal places. This can be negative if spending is higher than income |
| `needed_per_month` | `remaining_target / deadline_months` |

The CLI then merges the budget and these calculated figures into one dictionary, so the rules can see both the raw inputs (for the 20% and 70% checks) and the calculated values.

### Situation facts (layer 1)

Situation rules turn the numbers into symbolic facts about the budget:

| Fact | Meaning |
| --- | --- |
| `goal_met` | `remaining_target` is 0; current savings already cover the goal |
| `deficit` | The amount by which spending exceeds income each month (`-monthly_savings`) |
| `break_even` | Monthly savings are 0 and there is still something left to save |
| `on_track` | Monthly savings are greater than 0 and at least the amount needed per month |
| `shortfall` | The amount by which monthly savings fall short of what is needed (`needed_per_month - monthly_savings`) |
| `high_optional_spending` | Optional spending is more than 20% of income |
| `essentials_heavy` | Essential expenses are more than 70% of income |

`S1` to `S5` describe the main money situation and are mutually exclusive for a given budget. `S6` and `S7` can fire alongside any of those, because a budget can be both short of the goal and heavy on essentials, for example.

### Diagnosis facts (layer 2)

Diagnosis rules only fire once a situation fact exists. They work out what is causing the problem, or whether the goal will be reached early, and they can add new values as well as flags:

| Fact | Meaning |
| --- | --- |
| `cutting_optional_fixes_it` | Optional spending is at least as large as the shortfall, so cutting it would close the gap |
| `cutting_optional_not_enough` | Optional spending is smaller than the shortfall, so cutting it completely would still leave a gap |
| `best_monthly_savings` | What you could save per month if you cut all optional spending (`monthly_savings + optional_spending`) |
| `deficit_caused_by_lifestyle` | There is a deficit, but optional spending is large enough to cover it |
| `structural_deficit` | There is a deficit, essentials are heavy, and cutting optional spending cannot close the gap |
| `early_months` | How many months the goal would take at the current savings rate, when that is earlier than the deadline |

### Conclusion and tip (layer 3)

| Fact | Meaning |
| --- | --- |
| `conclusion` | The recommendation shown to the user |
| `suggested_months` | A longer deadline, added by `A3` when cutting optional spending is not enough (`ceil(remaining_target / best_monthly_savings)`) |
| `tip` | An extra remark, added once a conclusion already exists, if optional spending is high (`T1`) or essentials are heavy (`T2`) |

The CLI appends the tip under the conclusion, prefixed with `Tip:`, when one is present. Facts are never overwritten, so the first advice rule that produces a `conclusion` is the one that stands.

### Thresholds

Two thresholds are used on the input figures, not on the calculated ones:

- Optional spending is high when it is **strictly greater than 20%** of income. Equal to 20% is not treated as high. This is a simple signal that there is room to cut non-essential spending, not a claim about what a "right" budget looks like.
- Essential expenses are heavy when they are **strictly greater than 70%** of income. Equal to 70% is not treated as heavy. This is used both as a diagnosis condition for a structural deficit and as a trigger for the emergency-fund tip.

Whole months are rounded **up**, using `math.ceil`, wherever the rules suggest or report a number of months. A goal that would take 4.1 months is treated as 5. That is deliberate: a partial month still has to be lived through before the target is reached.

These cut-offs are heuristics we chose so the rules have clear, inspectable conditions. They are not personalised and they are not based on a financial-advice standard.

## The rules

The knowledge base has 23 rules, tried from top to bottom: `S1`–`S7`, then `D1`–`D5`, then `A1`–`A9`, then `T1`–`T2`. More specific advice rules are listed before more general ones, so `A6` (break even, but optional spending can be cut) is checked before `A7` (the general break-even fallback), and `A8` (ahead of schedule) is checked before `A9` (on track, but not early).

Each rule has a short name, a plain-English description, a list of premises that must already be known, an optional extra condition on the fact values, and a `conclude` function that returns the new facts to add. If a rule has no extra condition, it fires whenever its premises are present.

### Layer 1: situation

| Rule | IF | THEN |
| --- | --- | --- |
| S1 | `remaining_target == 0` | `goal_met = True` |
| S2 | `monthly_savings < 0` | `deficit = -monthly_savings` |
| S3 | `monthly_savings == 0` and `remaining_target > 0` | `break_even = True` |
| S4 | `remaining_target > 0` and `monthly_savings > 0` and `monthly_savings >= needed_per_month` | `on_track = True` |
| S5 | `0 < monthly_savings < needed_per_month` | `shortfall = needed_per_month - monthly_savings` |
| S6 | `optional_spending > 0.2 * income` | `high_optional_spending = True` |
| S7 | `essential_expenses > 0.7 * income` | `essentials_heavy = True` |

### Layer 2: diagnosis

| Rule | IF | THEN |
| --- | --- | --- |
| D1 | A `shortfall` is known and `optional_spending >= shortfall` | `cutting_optional_fixes_it = True` |
| D2 | A `shortfall` is known and `optional_spending < shortfall` | `cutting_optional_not_enough = True`, and `best_monthly_savings = monthly_savings + optional_spending` |
| D3 | A `deficit` is known and `optional_spending >= deficit` | `deficit_caused_by_lifestyle = True` |
| D4 | A `deficit` is known, `essentials_heavy` is known, and `optional_spending < deficit` | `structural_deficit = True` |
| D5 | `on_track` is known and `ceil(remaining_target / monthly_savings) < deadline_months` | `early_months = ceil(remaining_target / monthly_savings)` |

`D4` combines two situation facts: there is a deficit, and essentials are already heavy. That is the point of the diagnosis layer. It does not fire just because spending is higher than income.

### Layer 3: advice

Each of these rules sets `conclusion`. `A3` also sets `suggested_months`.

| Rule | IF | THEN (the conclusion) |
| --- | --- | --- |
| A1 | `goal_met` | "You already have enough saved for this goal." |
| A2 | `cutting_optional_fixes_it` and a `shortfall` | You are short by that amount per month; cutting optional spending by the shortfall would get you there on time |
| A3 | `cutting_optional_not_enough`, plus `shortfall`, `best_monthly_savings` and `remaining_target` | You are short, and cutting optional spending alone will not cover it; if you cut it completely you could reach the goal in `suggested_months` months, so consider a longer deadline or more income |
| A4 | `deficit_caused_by_lifestyle` and a `deficit` | You are spending more than you earn; cutting optional spending by at least the deficit would stop the losses so you can start saving |
| A5 | `structural_deficit` and a `deficit` | Essential expenses are too high for income, leaving a gap that optional cuts cannot close; you need more income or lower essential costs before saving is possible |
| A6 | `break_even`, `optional_spending > 0`, and a `remaining_target` | Extending the deadline alone will not help; cutting optional spending would free up that amount a month, enough to reach the goal in `ceil(remaining_target / optional_spending)` months |
| A7 | `break_even` | Extending the deadline alone will not help; you need to cut spending or increase income. This is the fallback when there is no optional spending to cut, so `A6` does not apply |
| A8 | `early_months` and `deadline_months` | The goal is achievable by the deadline; at the current rate you would reach it in `early_months` months, `deadline_months - early_months` ahead of schedule |
| A9 | `on_track` | "Your goal is achievable by the deadline." This is the fallback when you are on track but not early, so `D5`/`A8` do not apply |

### Tips

Tips only fire after a conclusion already exists.

| Rule | IF | THEN |
| --- | --- | --- |
| T1 | `high_optional_spending` and a `conclusion` | Tip: optional spending is over 20% of income, so trimming it is the quickest way to save faster |
| T2 | `essentials_heavy` and a `conclusion` | Tip: essentials take over 70% of income, which leaves little room for unexpected costs, and an emergency fund is worth building |

## How forward chaining works

The engine lives in `src/inference_engine.py` and is reused by the CLI and the tests. A `Rule` is a dataclass with a name, a description, a list of premise names, a condition (which defaults to always true) and a `conclude` function. `forward_chain(initial_facts, rules)` copies the starting facts and then loops:

1. Walk the rule list from the top.
2. Skip a rule if it has already fired, if any premise is missing, or if its condition is false.
3. If the rule can fire, call `conclude` and keep only the facts that are not already known. The rule is marked as fired even if it added nothing new (this is refraction: each rule fires at most once, which stops the loop running forever).
4. If new facts were added, record a `Firing` in the trace (the facts used and the facts added), update the fact dictionary, and **start again from the first rule**. That way a higher-priority rule can see the new facts before a lower-priority one does.
5. Stop when a full pass adds nothing, or raise an error if more than 100 firings occur.

Facts are never overwritten. If a later rule tries to set `conclusion` again, only genuinely new keys are added, and the original conclusion stays. Combined with list order, that is the conflict-resolution strategy: earlier advice wins.

The result is an `InferenceResult` with the final facts and the trace. `describe_firing` turns each step into one readable line for the CLI, for example:

```text
S5 Monthly shortfall identified: used monthly_savings=100.00, needed_per_month=150.00 -> shortfall=50.00
```

The engine also has an `explain` helper that can walk backwards from a fact and keep only the firings that led to it. The CLI currently prints the full forward trace, which is what you see in the examples below.

## Chain examples

Here are three chains in a bit more detail. The full terminal output for these, and for several other budgets, is in the [example outputs](#example-outputs) section.

**A shortfall you can fix (S5, then D1, then A2).** Income EUR 1000, essentials EUR 700, optional spending EUR 200, nothing saved yet, a EUR 600 target and a 4-month deadline. After expenses there is EUR 100 left each month, but EUR 150 a month is needed. `S5` records `shortfall = 50`. `D1` then compares that shortfall with optional spending: EUR 200 is enough to cover EUR 50, so it adds `cutting_optional_fixes_it`. `A2` uses both of those facts to recommend cutting optional spending by EUR 50. The calculator alone could only have said "you are short by 50". The diagnosis is what turns that into a specific, useful recommendation.

**A shortfall you cannot fix just by cutting (S5, S7, then D2, then A3, then T2).** Income EUR 1000, essentials EUR 880, optional spending EUR 20, nothing saved yet, a EUR 600 target and a 3-month deadline. There is still EUR 100 left each month, but EUR 200 is needed, so `S5` records `shortfall = 100`. `S7` also fires, because EUR 880 is more than 70% of income. `D2` sees that optional spending (EUR 20) is smaller than the shortfall, so cutting it completely is not enough; it also adds `best_monthly_savings = 120`. `A3` uses that value to suggest 5 months (`ceil(600 / 120)`), and `T2` adds the emergency-fund tip because essentials are already heavy. This is a longer chain, and it produces a new number (`suggested_months`) rather than only labelling the calculated figures.

**A lifestyle deficit (S2, S6, then D3, then A4, then T1).** Income EUR 1000, essentials EUR 700, optional spending EUR 400. Spending is higher than income, so the CLI first prints a note, then `S2` records `deficit = 100`. `S6` flags that optional spending is over 20% of income. `D3` checks that the optional spending is large enough to cover the deficit, so the problem is treated as lifestyle spending rather than essentials being too high. `A4` recommends cutting optional spending by at least EUR 100, and `T1` adds the matching tip. The contrasting case is a structural deficit, where essentials already exceed income and `D4`/`A5` fire instead: cutting optional spending cannot close that gap.

In all of these, later rules depend on facts added by earlier ones. That is the difference between a chain and a set of isolated rules that each jump straight to a message.

## System architecture

The program is a small pipeline. `main.py` starts the CLI. The CLI collects and checks the six figures, asks the calculation module for the three starting facts, merges those with the original budget, and hands the lot to the inference engine together with the knowledge base. It then prints the figures, the conclusion (and tip, if any) and the trace.

```text
  main.py                     starts the program
     |
     v
  src/cli.py                  asks for the budget and checks the inputs
     |
     v
  src/Calculations.py         remaining target, monthly savings, amount needed per month
     |                        these are merged with the original budget figures
     v
  src/inference_engine.py <-- src/knowledge_base.py
     |                        forward chaining over the 23 rules
     |                        (situation, diagnosis, advice, tips)
     |                        records every rule that fires
     v
  src/cli.py                  shows the figures, the conclusion, any tip, and the trace

  tests/                      automated tests for the CLI, the engine and the knowledge base,
                              plus testing notes and acceptance criteria
```

After each assessment the user can change one figure and run the same pipeline again, start a new budget, or quit. Changing one figure is the "what-if" path: the calculations and the reasoning both run again on the updated budget, so the trace can change as well as the conclusion.

## Installation

You need **Python 3.10 or newer**. The assistant itself uses only the Python standard library. The one package in [requirements.txt](requirements.txt) is `pytest`, which you need if you want to run the tests.

```bash
git clone https://github.com/Damise123/Intelligent-Financial-Advice-Assistant
cd Intelligent-Financial-Advice-Assistant
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The virtual environment is optional. If you already have Python 3.10+ and would rather not create one, you can install pytest with `pip install -r requirements.txt` in your current environment, or skip that step if you only want to run the assistant.

## Required packages

**To run the assistant:** none beyond the Python standard library. The code uses:

- `math` in `src/knowledge_base.py`, for `math.ceil` when a number of months is suggested or reported
- `dataclasses` (`dataclass`, `field`) in `src/inference_engine.py`, for the `Rule`, `Firing` and `InferenceResult` types
- `typing.Callable` in `src/inference_engine.py`, for type hints on a rule's condition and conclude functions

**To run the tests:** `pytest`, listed in `requirements.txt`. The test files import `pytest` for parametrisation and exception checks. You do not need pytest just to use `python main.py`.

There are no other third-party dependencies.

## How to run

From the repository root, run:

```bash
python main.py
```

Use `python3 main.py` if that is how Python 3 is named on your machine. It asks for the six figures in this order: monthly income, essential expenses, optional spending, current savings, savings target, and the deadline in whole months. Amounts are in EUR.

After each assessment the menu is:

- `[c]` change one figure and run the assessment again
- `[n]` start a new assessment from scratch
- `[q]` quit

Run the program from the repository root so the `from src...` imports work. Do not use the VS Code Run button to start `main.py`, because that often uses a different working directory and the imports fail. For the same reason, run the tests with `python -m pytest` from the repository root, not by clicking the test file.

Pressing Ctrl+C or ending the input early prints `Goodbye.` and exits.

## Input validation

Invalid input is rejected and the question is asked again until a valid value is entered. Amounts may include a euro sign or a comma (so `€600` and `1,200` are accepted), but they cannot be empty, non-numeric, infinite, `nan`, or negative. Zero is allowed for amounts, including current savings and optional spending. The deadline must be a whole number of months of at least 1; values such as `0`, `-3`, `2.5` or `six` are rejected.

These are two real rejection messages, from typing `abc` and then `-5` at the income prompt:

```text
Monthly income (EUR): abc
  Invalid input: Please enter a number, for example 250 or 99.50.
Monthly income (EUR): -5
  Invalid input: Amounts cannot be negative.
Monthly income (EUR):
```

A note is also printed when the figures are valid but unusual, so a typo is easier to spot. These are not errors: the engine still reasons about the budget.

- "Your spending is higher than your income." when essential expenses plus optional spending are greater than income
- "Your current savings already cover the target." when current savings are greater than or equal to the target

## Example outputs

The sessions below were run with `python3 main.py` from the repository root. Each block is the output of that run.

### 1. Shortfall you can fix by cutting optional spending

Figures: 1000, 700, 200, 0, 600, 4. This is the laptop-style example: EUR 100 left each month, EUR 150 needed, and enough optional spending to close the EUR 50 gap.

```text
Intelligent Financial Advice Assistant

Enter your monthly budget and savings goal.
Monthly income (EUR): 1000
Essential monthly expenses (EUR): 700
Optional monthly spending (EUR): 200
Current savings (EUR): 0
Savings target (EUR): 600
Deadline (whole months from now): 4

========== Assessment ==========
Target:                 EUR 600.00
Still to save:          EUR 600.00
You can save per month: EUR 100.00
Needed per month:       EUR 150.00
Deadline:               4 months

Conclusion: You are short by EUR 50.00 per month. Cutting your optional spending by EUR 50.00 a month would get you there on time.

Why: these rules fired:
  - S5 Monthly shortfall identified: used monthly_savings=100.00, needed_per_month=150.00 -> shortfall=50.00
  - D1 Cutting optional spending would close the shortfall: used shortfall=50.00, optional_spending=200.00 -> cutting_optional_fixes_it=yes
  - A2 Advise cutting optional spending: used cutting_optional_fixes_it=yes, shortfall=50.00 -> conclusion reached
================================
```

### 2. What-if: change the deadline

From the assessment above, choose `[c]`, pick option 6 (the deadline) and change it from 4 months to 6. The needed amount per month falls to EUR 100, which now matches what can be saved, so the chain becomes `S4` then `A9`. `D5` does not fire, because the goal would take exactly 6 months, not less.

```text
[c] change one figure   [n] new assessment   [q] quit
Choose an option: c

Which figure do you want to change?
  1. Monthly income (EUR)
  2. Essential monthly expenses (EUR)
  3. Optional monthly spending (EUR)
  4. Current savings (EUR)
  5. Savings target (EUR)
  6. Deadline (whole months from now)
Enter a number: 6
Deadline (whole months from now): 6

========== Assessment ==========
Target:                 EUR 600.00
Still to save:          EUR 600.00
You can save per month: EUR 100.00
Needed per month:       EUR 100.00
Deadline:               6 months

Conclusion: Your goal is achievable by the deadline.

Why: these rules fired:
  - S4 Monthly savings cover the amount needed: used monthly_savings=100.00, needed_per_month=100.00, remaining_target=600.00 -> on_track=yes
  - A9 Advise that the goal is achievable: used on_track=yes -> conclusion reached
================================
```

### 3. Shortfall you cannot fix just by cutting optional spending

Figures: 1000, 880, 20, 0, 600, 3. Optional spending is only EUR 20, which is less than the EUR 100 shortfall. The advice uses the best possible savings rate after cutting optional spending completely, and the essentials tip also fires.

```text
Intelligent Financial Advice Assistant

Enter your monthly budget and savings goal.
Monthly income (EUR): 1000
Essential monthly expenses (EUR): 880
Optional monthly spending (EUR): 20
Current savings (EUR): 0
Savings target (EUR): 600
Deadline (whole months from now): 3

========== Assessment ==========
Target:                 EUR 600.00
Still to save:          EUR 600.00
You can save per month: EUR 100.00
Needed per month:       EUR 200.00
Deadline:               3 months

Conclusion: You are short by EUR 100.00 per month, and cutting optional spending alone won't cover it. If you cut it completely you could reach the goal in 5 months, so consider a longer deadline or more income.
Tip: Essentials take over 70% of your income, which leaves little room for unexpected costs. An emergency fund is worth building.

Why: these rules fired:
  - S5 Monthly shortfall identified: used monthly_savings=100.00, needed_per_month=200.00 -> shortfall=100.00
  - S7 Essential expenses are heavy (over 70% of income): used essential_expenses=880.00, income=1000.00 -> essentials_heavy=yes
  - D2 Cutting optional spending alone is not enough: used shortfall=100.00, optional_spending=20.00 -> cutting_optional_not_enough=yes, best_monthly_savings=120.00
  - A3 Advise a longer deadline: used cutting_optional_not_enough=yes, shortfall=100.00, best_monthly_savings=120.00, remaining_target=600.00 -> suggested_months=5, conclusion reached
  - T2 Tip about heavy essential costs: used essentials_heavy=yes, conclusion=You are short by EUR 100.00 per month, and cutting optional spending alone won't cover it. If you cut it completely you could reach the goal in 5 months, so consider a longer deadline or more income. -> tip=Essentials take over 70% of your income, which leaves little room for unexpected costs. An emergency fund is worth building.
================================
```

### 4. Lifestyle deficit

Figures: 1000, 700, 400, 0, 600, 4. Spending is higher than income, but optional spending is large enough to cover the EUR 100 deficit.

```text
Intelligent Financial Advice Assistant

Enter your monthly budget and savings goal.
Monthly income (EUR): 1000
Essential monthly expenses (EUR): 700
Optional monthly spending (EUR): 400
Current savings (EUR): 0
Savings target (EUR): 600
Deadline (whole months from now): 4
  Note: Your spending is higher than your income.

========== Assessment ==========
Target:                 EUR 600.00
Still to save:          EUR 600.00
You can save per month: EUR -100.00
Needed per month:       EUR 150.00
Deadline:               4 months

Conclusion: You are spending EUR 100.00 more than you earn each month. Cutting optional spending by at least that much would stop the losses so you can start saving.
Tip: Optional spending is over 20% of your income, so trimming it is the quickest way to save faster.

Why: these rules fired:
  - S2 Spending is higher than income: used monthly_savings=-100.00 -> deficit=100.00
  - S6 Optional spending is high (over 20% of income): used optional_spending=400.00, income=1000.00 -> high_optional_spending=yes
  - D3 Deficit is caused by optional spending: used deficit=100.00, optional_spending=400.00 -> deficit_caused_by_lifestyle=yes
  - A4 Advise cutting optional spending to stop the deficit: used deficit_caused_by_lifestyle=yes, deficit=100.00 -> conclusion reached
  - T1 Tip about high optional spending: used high_optional_spending=yes, conclusion=You are spending EUR 100.00 more than you earn each month. Cutting optional spending by at least that much would stop the losses so you can start saving. -> tip=Optional spending is over 20% of your income, so trimming it is the quickest way to save faster.
================================
```

### 5. Structural deficit

Figures: 800, 950, 0, 100, 1000, 6. Essentials already exceed income, so cutting optional spending (here zero) cannot close the gap.

```text
Intelligent Financial Advice Assistant

Enter your monthly budget and savings goal.
Monthly income (EUR): 800
Essential monthly expenses (EUR): 950
Optional monthly spending (EUR): 0
Current savings (EUR): 100
Savings target (EUR): 1000
Deadline (whole months from now): 6
  Note: Your spending is higher than your income.

========== Assessment ==========
Target:                 EUR 1000.00
Still to save:          EUR 900.00
You can save per month: EUR -150.00
Needed per month:       EUR 150.00
Deadline:               6 months

Conclusion: Your essential expenses are too high for your income, leaving a gap of EUR 150.00 a month that optional cuts can't close. You need more income or lower essential costs before saving is possible.
Tip: Essentials take over 70% of your income, which leaves little room for unexpected costs. An emergency fund is worth building.

Why: these rules fired:
  - S2 Spending is higher than income: used monthly_savings=-150.00 -> deficit=150.00
  - S7 Essential expenses are heavy (over 70% of income): used essential_expenses=950.00, income=800.00 -> essentials_heavy=yes
  - D4 Deficit is structural (essentials too high for income): used deficit=150.00, essentials_heavy=yes, optional_spending=0.00 -> structural_deficit=yes
  - A5 Advise increasing income or reducing essentials: used structural_deficit=yes, deficit=150.00 -> conclusion reached
  - T2 Tip about heavy essential costs: used essentials_heavy=yes, conclusion=Your essential expenses are too high for your income, leaving a gap of EUR 150.00 a month that optional cuts can't close. You need more income or lower essential costs before saving is possible. -> tip=Essentials take over 70% of your income, which leaves little room for unexpected costs. An emergency fund is worth building.
================================
```

### 6. Ahead of schedule

Figures: 1000, 600, 100, 0, 600, 6. Monthly savings are EUR 300 and only EUR 100 a month is needed, so the goal would be reached in 2 months, 4 ahead of the 6-month deadline.

```text
Intelligent Financial Advice Assistant

Enter your monthly budget and savings goal.
Monthly income (EUR): 1000
Essential monthly expenses (EUR): 600
Optional monthly spending (EUR): 100
Current savings (EUR): 0
Savings target (EUR): 600
Deadline (whole months from now): 6

========== Assessment ==========
Target:                 EUR 600.00
Still to save:          EUR 600.00
You can save per month: EUR 300.00
Needed per month:       EUR 100.00
Deadline:               6 months

Conclusion: Your goal is achievable by the deadline. At your current rate you would reach it in 2 months, 4 ahead of schedule.

Why: these rules fired:
  - S4 Monthly savings cover the amount needed: used monthly_savings=300.00, needed_per_month=100.00, remaining_target=600.00 -> on_track=yes
  - D5 Ahead of schedule: used on_track=yes, remaining_target=600.00, monthly_savings=300.00, deadline_months=6 -> early_months=2
  - A8 Advise that the goal will be reached early: used early_months=2, deadline_months=6 -> conclusion reached
================================
```

### 7. Goal already met

Figures: 900, 600, 0, 1200, 1000, 2. Current savings already cover the target, so the remaining target is 0 and the only chain is `S1` then `A1`.

```text
Intelligent Financial Advice Assistant

Enter your monthly budget and savings goal.
Monthly income (EUR): 900
Essential monthly expenses (EUR): 600
Optional monthly spending (EUR): 0
Current savings (EUR): 1200
Savings target (EUR): 1000
Deadline (whole months from now): 2
  Note: Your current savings already cover the target.

========== Assessment ==========
Target:                 EUR 1000.00
Still to save:          EUR 0.00
You can save per month: EUR 300.00
Needed per month:       EUR 0.00
Deadline:               2 months

Conclusion: You already have enough saved for this goal.

Why: these rules fired:
  - S1 Current savings cover the target: used remaining_target=0 -> goal_met=yes
  - A1 Advise that the goal is already met: used goal_met=yes -> conclusion reached
================================
```

### 8. Break even, with optional spending that could be cut

Figures: 1000, 800, 200, 0, 600, 4. Expenses use up all of the income, but cutting the EUR 200 of optional spending would be enough to reach the goal in 3 months. `A6` fires rather than the more general `A7`, and the essentials tip fires as well because EUR 800 is more than 70% of income.

```text
Intelligent Financial Advice Assistant

Enter your monthly budget and savings goal.
Monthly income (EUR): 1000
Essential monthly expenses (EUR): 800
Optional monthly spending (EUR): 200
Current savings (EUR): 0
Savings target (EUR): 600
Deadline (whole months from now): 4

========== Assessment ==========
Target:                 EUR 600.00
Still to save:          EUR 600.00
You can save per month: EUR 0.00
Needed per month:       EUR 150.00
Deadline:               4 months

Conclusion: Your expenses use up all of your income, so extending the deadline alone will not help. Cutting optional spending would free up to EUR 200.00 a month, enough to reach the goal in 3 months.
Tip: Essentials take over 70% of your income, which leaves little room for unexpected costs. An emergency fund is worth building.

Why: these rules fired:
  - S3 Spending equals income: used monthly_savings=0.00, remaining_target=600.00 -> break_even=yes
  - S7 Essential expenses are heavy (over 70% of income): used essential_expenses=800.00, income=1000.00 -> essentials_heavy=yes
  - A6 Advise freeing up money from optional spending: used break_even=yes, optional_spending=200.00, remaining_target=600.00 -> conclusion reached
  - T2 Tip about heavy essential costs: used essentials_heavy=yes, conclusion=Your expenses use up all of your income, so extending the deadline alone will not help. Cutting optional spending would free up to EUR 200.00 a month, enough to reach the goal in 3 months. -> tip=Essentials take over 70% of your income, which leaves little room for unexpected costs. An emergency fund is worth building.
================================
```

## Testing

From the repository root:

```bash
python -m pytest
```

This currently collects **45 tests, all of which pass**. The tests are split across three files:

- `tests/test_cli.py` checks input parsing (valid and invalid amounts and deadlines, including euro signs and commas), re-prompting, the spending and already-saved warnings, and a full run of the laptop example that then changes the deadline from 4 months to 6.
- `tests/test_inference_engine.py` tests the engine on toy rules, not financial ones, so the engine can be checked on its own. The tests cover chaining, missing premises, false conditions, refraction (each rule fires once), the rule that existing facts are not overwritten, the rule that the input dictionary is not modified, the contents of the trace, and the backwards `explain` helper.
- `tests/test_knowledge_base.py` runs the real rules on concrete budgets. Six named cases (KB01 to KB06) check that the expected rule sequence fires. Further tests check the shortfall-to-suggested-deadline chain, a shortfall that can be fixed by cutting optional spending, a lifestyle deficit, a break-even case with optional spending to cut, the fact that diagnosis rules depend on situation facts, and that every one of those budgets still produces a `conclusion`.

There are also three testing documents, written as part of the testing role:

- [tests/acceptance_criteria.md](tests/acceptance_criteria.md) sets out acceptance checks (calculations, validation, achievable and already-met goals, shortfalls, traces, rounding, and the automated suite) and the procedure for running them.
- [tests/knowledge_base_testing.md](tests/knowledge_base_testing.md) records six manual test budgets, with independently calculated expected values, the actual CLI results, and a short evaluation summary.
- [docs/evaluation_report.md](docs/evaluation_report.md) reports the testing method, metrics (automated and manual pass rates, rule coverage, chain coverage), a defect that was found and retested (a stale CLI import), and a critical evaluation of the then-current system.

Those three documents were prepared against an earlier five-rule version of the knowledge base (rules R0 to R4) and still describe that version, including a reported automated count of 41 tests. The automated tests in `tests/test_knowledge_base.py` have since been updated for the current 23-rule knowledge base. The 45-test figure above is from a fresh `python -m pytest` run on the current code. The manual budgets and acceptance checks are still a useful record of the testing approach, but the expected rule names and some of the metrics in those documents need a pass to match the new layers.

## Design decisions and alternatives considered

**Forward chaining rather than backward chaining.** We start from a complete budget and want to see what follows from it: the situation, a diagnosis, a recommendation and any tips that apply. That is a data-driven problem, which is what forward chaining is for. The trace is also a natural record of the forward pass. Backward chaining would be a better fit if the user asked a single yes/no question, such as "can I afford this by June?", and we only needed to prove or disprove that query. We would have used it if the assistant were a goal-driven expert system of that kind. Here we usually want all of the applicable facts, not just a proof of one conclusion, so a forward engine was the more direct choice.

**A rule list interpreted by a generic engine, rather than a hardcoded decision tree.** A large `if`/`else` tree in the CLI could have produced similar messages. We avoided that because it mixes knowledge with control flow. Adding a new situation would mean editing the program logic, and it would be much harder to show a trace of intermediate facts. Keeping the knowledge in `Rule` objects means the engine can stay domain-agnostic, the rules can be read as a table, and tests can check either part on its own. The cost is a bit more machinery than a straight decision tree, which we think is worth it for a knowledge-driven project.

**Not machine learning.** We do not have a labelled dataset of good financial advice, and an opaque model would work against the brief, which asks for knowledge representation and reasoning you can inspect. Supervised learning would also be a poor fit for a small, well-structured domain where the conditions can be written down. We would consider it only if the task were something like predicting spending from history, which this project is not.

**Not a constraint solver or a search problem.** The module covers CSP and search, and we did consider whether the assistant should search for a budget that meets the deadline (for example, find a cut in optional spending that makes the goal reachable). That could be a useful extension, and the current what-if menu is a manual version of it. The core task we actually built is classification and explanation: given this budget, what is the situation and what do we recommend? Rules and forward chaining match that task more honestly than forcing it into a path-finding or constraint-satisfaction shape. If we were allocating money across several goals under limits, a CSP would have been the more natural choice.

## Limitations and future work

The assistant assesses one goal at a time and assumes income and spending stay the same until the deadline. It does not model interest, inflation, tax, debt repayments, variable income or unexpected costs, and it does not connect to bank data. The advice is only as good as the figures that are typed in, and it is not a substitute for financial advice.

The 20% and 70% thresholds are simple heuristics. They are easy to explain and to test, but they are not personalised and they are not taken from a financial standard. A student with high rent and very little optional spending is treated the same as anyone else who crosses those lines.

Some of the advice is still fairly general. When the problem is structural, the system can say that essentials are too high or that more income is needed, but it cannot say which essential cost to look at, because it only has one essentials total. It also cannot plan a path of several changes (cut a bit, then extend the deadline, then build an emergency fund) as a sequence.

The testing documents still need to be brought in line with the 23-rule knowledge base, as noted above, and the written group report in `docs/report.md` is where a fuller discussion of the AIMA framing and evaluation can go.

If we had more time, the most useful next steps would be: updating the manual test pack and evaluation metrics for the new rules; letting the user try a suggested cut or deadline automatically rather than typing it through the menu; and, if the project grew, treating "find a feasible cut that meets the deadline" as a small search or CSP problem on top of the existing reasoner.

## Project structure

```text
Intelligent-Financial-Advice-Assistant/
├── main.py                         # entry point
├── requirements.txt                # pytest
├── README.md
├── proposal/
│   └── proposal.md                 # original project proposal
├── docs/
│   ├── evaluation_report.md        # testing and evaluation write-up
│   └── report.md                   # group report
├── src/
│   ├── __init__.py
│   ├── cli.py                      # command-line interface and input checks
│   ├── Calculations.py             # remaining target, monthly savings, amount needed
│   ├── knowledge_base.py           # 23 rules in three layers, plus tips
│   └── inference_engine.py         # forward chaining and explanation trace
├── tests/
│   ├── test_cli.py
│   ├── test_inference_engine.py
│   ├── test_knowledge_base.py
│   ├── acceptance_criteria.md
│   └── knowledge_base_testing.md   # manual test budgets and results
├── assets/
├── data/
└── presentation/
```

`assets/`, `data/` and `presentation/` are reserved folders from the assignment structure (for images, data files and presentation materials). They are not used by the running program.

## Team contribution statement

| Name | Student number | GitHub | Responsibility |
| --- | --- | --- | --- |
| Titas Utyra | C24448002 | [@Titas3012](https://github.com/Titas3012) | Command-line interface, input validation, and connecting the interface to the rest of the program |
| Oluwadamise Adeniran | C24528163 | [@Damise123](https://github.com/Damise123) | Calculations for the remaining target, monthly balance and amount needed each month |
| Darling Mota | C24486262 | [@darlingmota](https://github.com/darlingmota) | Knowledge base: restructured the rules into three layers (situation, diagnosis and advice) plus tips, so each recommendation comes from a chain of reasoning rather than a single isolated rule |
| Nischal Rana | C24392253 | [@NischalRana29](https://github.com/NischalRana29) | Forward chaining engine and the explanation trace of which rules led to each conclusion |
| Prosper Umeh | C24365571 | [@Pruber](https://github.com/Pruber) | Ownership of testing: test case design, acceptance criteria, evaluation of the system, and examples for the live demo |

## Module and assignment

This repository is the group submission for **AINL3001 Knowledge-Driven AI** at TU Dublin (TU850 BSc in Data Science and Artificial Intelligence), taught by Dr. Bianca Schoen-Phelan. We are group DTP. The project is a knowledge-driven AI system, assessed on the repository, a short presentation and live demonstration, and an individual reflection. The final repository is due on Monday 30 November 2026 at 10:00 (Europe/Dublin).
