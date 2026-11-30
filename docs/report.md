# Group Report: Intelligent Financial Advice Assistant

AINL3001 Knowledge-Driven AI, TU Dublin

## Overview

The Intelligent Financial Advice Assistant is a rule-based system that helps a student work out whether they can reach a savings goal by a deadline, and what to change if they can't. The user enters six figures (income, essential expenses, optional spending, current savings, target and deadline in months). These become starting facts, a calculations step adds the monthly figures, and a forward chaining engine runs 23 rules over them to reach a conclusion. Every conclusion and tip is shown with the chain of rules that produced it, so the advice can be explained and checked.

The system is split into separate parts so each person could own one:

| Part | File(s) | Owner |
|---|---|---|
| Proposal, repo setup, calculations | `proposal/proposal.md`, `src/Calculations.py` | Oluwadamise Adeniran |
| Knowledge base (rules) | `src/knowledge_base.py`, `tests/test_knowledge_base.py` | Darling Mota |
| Inference engine and explanations | `src/inference_engine.py`, `src/reasoning.py` | Nischal Rana |
| Command-line interface | `main.py`, `src/cli.py`, `tests/test_cli.py` | Titas Utyra |
| Testing and evaluation | `tests/*.md`, `docs/evaluation_report.md` | Prosper Umeh |

## Individual contributions

### Oluwadamise Adeniran: project setup, proposal and calculations

Damise created the GitHub repository and its folder structure (`src`, `tests`, `docs`, `data`, `assets`, `presentation`), wrote the project proposal and kept the team table up to date with names, student numbers and GitHub usernames. He split the work between the team in the proposal, assigning the knowledge base, engine, interface and testing roles. He wrote `src/Calculations.py`, which turns the raw budget into the figures the rules need (remaining target, monthly savings and the amount needed per month), and removed the old `assess` function from the CLI once the engine replaced it. He also added the AI acknowledgements section to the README.

### Darling Mota: knowledge base

Darling designed and wrote the knowledge base in `src/knowledge_base.py`. The first version had five rules (R0 to R4). After proposal feedback it was rebuilt into 23 rules in four layers that build on each other:

- **Situation (S1 to S7)** decides where the user stands: goal already met, deficit, on track, shortfall, and flags such as optional spending over 20% of income or essentials over 70%.
- **Diagnosis (D1 to D5)** explains why, for example whether cutting optional spending would close a shortfall (D1) or whether the problem is structural because essentials are higher than optional cuts can fix (D4).
- **Advice (A1 to A9)** turns the diagnosis into a recommendation, such as cutting optional spending by a set amount, extending the deadline, reducing essentials or increasing income.
- **Tips (T1 and T2)** add extra warnings that can appear alongside the main advice.

The rules are stored as data separate from the engine, so a rule can be added or changed without touching engine code. Rule order sets priority, which was tuned so the more specific rules win. Darling also wrote the knowledge base tests, updated the CLI to display tips, fixed a bug where only one tip could show at a time, rounded the shortfall up to the nearest cent so the advice never under-reports what's needed, and updated the README sections describing the rules.

### Nischal Rana: inference engine and explanations

Nischal implemented the forward chaining engine in `src/inference_engine.py`. It repeatedly checks every rule against the current facts, fires any rule whose conditions hold, adds its conclusion as a new fact and records a trace, stopping when nothing new can be added. Facts are never overwritten and each rule fires at most once. He later added `src/reasoning.py` with an `explain()` function that rebuilds the chain of rules behind each conclusion and tip, which the CLI prints as the "why". He wrote the automated tests for the engine and for the reasoning chains (`tests/test_inference_engine.py`, `tests/test_reasoning.py`), added a `.gitignore` and removed tracked cache files, and updated the README test count.

### Titas Utyra: command-line interface and presentation

Titas built the command-line interface in `main.py` and `src/cli.py`. It asks for the six budget figures, validates the input, lets the user re-enter a single field with `choose_field`, passes the figures to the engine as starting facts and prints the results, calculations, conclusion and tips. He wrote and repeatedly extended the CLI tests in `tests/test_cli.py`, and he made the group presentation in `presentation/`, built around the running example of saving €600 for a laptop in four months.

### Prosper Umeh: testing and evaluation

Prosper planned and carried out the testing. He wrote the fixed test budgets and recorded the actual results in `tests/knowledge_base_testing.md`, wrote the acceptance criteria in `tests/acceptance_criteria.md` and wrote `docs/evaluation_report.md`. The evaluation reports the automated and manual pass rates, rule and chain coverage, a defect found and retested (a stale CLI import), and a critical look at the system's limits. The final evaluation covers all 52 automated tests and every rule.

## Results

The final version has 23 rules and 52 automated tests across four test files, all of which pass. Two example runs show how the rules chain:

- **Laptop goal** (income €1,000, essentials €700, optional €200, savings €0, €600 in 4 months): S5 finds a €50 monthly shortfall, D1 sees that optional spending can cover it and A2 recommends cutting optional spending by €50 a month.
- **Structural deficit** (income €800, essentials €900, optional €50, savings €100, €1,000 in 6 months): S2 finds a €150 deficit, S7 flags essentials over 70% of income, D4 decides optional cuts can't close the gap and A5 advises raising income or lowering essentials, with tip T2 about building an emergency fund.

## Reflection on teamwork

Splitting the system into separate parts (calculations, rules, engine, interface and testing) let us work at the same time with few clashes, because each part only depends on the facts passed between them. The main problems came from integration. When the knowledge base moved from five rules to 23, the CLI, tests and testing documents all had to catch up, and some testing documents still use the original R0 to R4 names as historical records. Earlier agreement on fact names and on when the rules were frozen would have saved rework.
