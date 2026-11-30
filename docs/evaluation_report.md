# Intelligent Financial Advice Assistant — System Evaluation Report

**Group DTP | AINL3001 Knowledge-Driven AI | TU Dublin**  
**Evaluation date:** 29 November 2026  
**Basis:** Uploaded main-branch repository ZIP, source inspection and fresh automated test execution.

## 1. Purpose and scope

The assistant helps students assess a single savings goal using monthly income, essential expenses, optional spending, current savings, target and deadline. This evaluation covers the entire group's implementation, including numerical accuracy, input validation, knowledge representation, forward chaining, recommendations, explanations and regression testing.

## 2. Team contributions

The following responsibilities are documented in the repository README. The ZIP does not contain Git commit history, so individual commit authorship has not been independently audited.

| Member | Contribution |
|---|---|
| Titas Utyra | Command-line interface, input validation and integration of the application components. |
| Oluwadamise Adeniran | Financial calculation module: remaining target, monthly balance and required monthly savings. |
| Darling Mota | Expanded knowledge base with situation, diagnosis and advice layers plus financial tips. |
| Nischal Rana | Forward chaining inference engine and explanation traces linking facts to conclusions. |
| Prosper Umeh | Test design, acceptance criteria, automated and manual evaluation, defect reporting and live demonstration scenarios. |

## 3. Evaluation of system components

| Component | Implementation and evaluation |
|---|---|
| `main.py`, `src/cli.py` | Collect six inputs, validate amounts and whole-month deadlines, present results and support repeated assessments. CLI tests cover input handling, warnings and end-to-end execution. |
| `src/Calculations.py` | Computes remaining target as max(target − savings, 0), monthly savings as income − essential expenses − optional spending, and required monthly savings as remaining target / deadline. These supply numerical facts rather than deciding the advice. |
| `src/knowledge_base.py` | 23 IF-THEN rules, including seven situation rules, five diagnosis rules, nine advice rules and two tip rules. |
| `src/inference_engine.py` | Generic forward chaining over a dictionary of facts. Rules are checked in order, fire at most once and cannot overwrite existing facts. The engine records used and added facts and stops at a fixed point. |
| `src/reasoning.py` | Separates the full firing trace from the dependency chain for each output. Returns one main conclusion and independently explained tips; handles a missing conclusion gracefully. |

## 4. Knowledge representation and reasoning

The initial state combines six user inputs with three calculated facts. Rule objects specify a name, description, required premises, condition and conclusion function. Situation rules infer symbolic facts, diagnosis rules interpret those facts and advice rules produce recommendations. Tip rules add supporting guidance after a conclusion exists.

For example, income of EUR 1,000, essentials of EUR 600, optional spending of EUR 300, savings of EUR 100, a target of EUR 1,000 and a three-month deadline yield a monthly surplus of EUR 100 and required savings of EUR 300. S5 infers a EUR 200 shortfall; D1 establishes that optional spending can cover it; A2 recommends cutting optional spending by EUR 200. S6 and T1 support the separate optional-spending tip. This demonstrates dependency-based reasoning rather than a single calculation followed by a fixed message.

The inference engine is independent of financial knowledge. The explanation mechanism walks backwards through the recorded dependencies to identify the rules responsible for each output, excluding irrelevant firings from its explanation while retaining them in the full trace.

## 5. Automated testing and regression results

A fresh run of `python -m pytest -q` against the supplied ZIP produced **52 passed in 0.12 seconds**. A second instrumented run also passed all 52 tests in 0.06 seconds. Timings are environment-dependent.

| Test file | Passed | Focus |
|---|---:|---|
| `tests/test_cli.py` | 24 | Valid and invalid inputs, deadlines, warnings and interface integration |
| `tests/test_inference_engine.py` | 9 | Rule activation, chaining, fact preservation, termination behaviour and explanation dependencies |
| `tests/test_knowledge_base.py` | 12 | Financial scenarios, expected rule sequences, diagnoses and recommendations |
| `tests/test_reasoning.py` | 7 | Output-specific chains, irrelevant-rule exclusion, independent tips, conclusion availability and fallback behaviour |
| **Total** | **52** | **No failures reported** |

Earlier recorded automated runs passed 33, 41 and 45 tests at different development stages. The current count supersedes those historical counts. One earlier CLI import defect involving a deleted module was reported and corrected; subsequent runs passed.

## 6. Rule firing coverage

Coverage was measured by wrapping the actual `forward_chain` function during a separate pytest run, collecting rule names from returned traces whenever the real financial RULES list was used. No repository source was modified. Toy inference-engine rules were excluded. All 23 financial rules appeared in the observed traces.

| Category | Observed rules | Coverage |
|---|---|---:|
| Situation | S1, S2, S3, S4, S5, S6, S7 | 7/7 |
| Diagnosis | D1, D2, D3, D4, D5 | 5/5 |
| Advice | A1, A2, A3, A4, A5, A6, A7, A8, A9 | 9/9 |
| Tips | T1, T2 | 2/2 |
| **Total** | **23 distinct rules** | **23/23 (100%)** |

This is observed rule firing coverage, not Python statement or branch coverage. It does not mean every rule condition, combination or output has been exhaustively tested.

## 7. Reasoning chain evaluation

Nine distinct main-conclusion dependency sequences were observed during the instrumented automated suite:

| Scenario | Conclusion chain |
|---|---|
| Goal already met | S1 → A1 |
| Deficit caused by optional spending | S2 → D3 → A4 |
| Structural deficit | S2, S7 → D4 → A5 |
| Break-even with optional spending | S3 → A6 |
| Break-even fallback | S3 → A7 |
| Goal achievable on time | S4 → A9 |
| Goal achievable early | S4 → D5 → A8 |
| Shortfall fixable by optional cuts | S5 → D1 → A2 |
| Shortfall requiring longer deadline or more income | S5 → D2 → A3 |

These sequences cover all nine advice rules. Some conclusions legitimately do not require a separate diagnosis rule. Tip dependencies are separate from main-conclusion dependencies: T1 requires high optional spending and a conclusion, and T2 requires heavy essential costs and a conclusion. The reasoning tests verify that both tips can appear together with their own explanations. Nine observed chains should not be interpreted as exhaustive coverage of every possible trace.

## 8. Manual testing history

The testing documentation records nine successful manual scenarios across two implementation stages.

| Test | Scenario | Version | Recorded result |
|---|---|---|---|
| 1 | Normal budget | Original | Pass |
| 2 | Overspending | Original | Pass |
| 3 | Balanced budget | Original | Pass |
| 4 | Exactly achievable goal | Original | Pass |
| 5 | Goal already achieved | Original | Pass |
| 6 | Shortfall and extended deadline, R2 → R4 | Original | Pass |
| 7 | Early achievement, S4 → D5 → A8 | Expanded | Pass |
| 8 | Optional spending reduction, S5 → D1 → A2, with S6/T1 tip | Expanded | Pass |
| 9 | Structural deficit, S2/S7 → D4 → A5, with T2 tip | Expanded | Pass |

The original six manual scenarios covered the five original rules. The three expanded-version scenarios exercised 13 distinct rules out of 23 (56.52%), based on their recorded traces. These manual results are historical records, not fresh manual executions on the supplied ZIP. The latest automated measurement establishes 23/23 rule firing coverage independently.

## 9. Final evaluation metrics

| Metric | Result |
|---|---|
| Latest automated tests | 52/52 passed |
| Automated pass rate | 100% |
| Automated failures | 0 |
| Fresh baseline runtime | 0.12 seconds |
| Financial rule firing coverage | 23/23 (100%) |
| Advice rules observed | 9/9 |
| Distinct main-conclusion chains observed | 9 |
| Reasoning layers exercised | 3/3 |
| Original manual tests (historical) | 6/6 |
| Expanded manual tests (historical) | 3/3 |
| Expanded manual rule coverage (historical) | 13/23 (56.52%) |

Automated and historical manual results are reported separately because they cover different revisions and overlapping scenarios.

## 10. Acceptance criteria and lecturer feedback

The testing documents define acceptance criteria for numerical accuracy, valid inputs, appropriate recommendations, rule dependencies and trace accuracy. The latest automated results support acceptance of the tested behaviours. The original proposal feedback has been addressed through a larger knowledge base, explicit intermediate facts, deeper reasoning chains, output-specific explanations and expanded testing responsibilities. The evaluation demonstrates that knowledge representation contributes to the solution rather than merely restating numerical results.

## 11. Limitations and remaining work

- The model assumes stable monthly income and expenses, one savings goal and no interest, inflation or unexpected costs.
- The 20% optional spending and 70% essential expense thresholds are simplified heuristics, not personalised financial advice.
- Full rule firing coverage does not establish exhaustive condition, boundary or interaction coverage. Further tests should examine exact threshold equality, zero income, conflicting situations and unusual monetary precision.
- The README still describes a single `tip` fact in places, whereas the current implementation supports separate `tip_optional` and `tip_essentials` facts. Align documentation with the code.
- The existing acceptance criteria and manual testing documents retain historical five-rule and 41/45-test references. Label these as historical and update current metrics to avoid contradictions.
- The uploaded `docs/report.md` is empty; this evaluation report does not replace the required main group report. The presentation folder also contains only a placeholder in this snapshot.
- Git commit history is not included in the ZIP; team responsibilities are taken from the README rather than inferred from filenames.

## 12. Conclusion

The supplied implementation passed all 52 automated tests. Instrumented execution demonstrated all 23 financial rules firing and nine distinct main-conclusion dependency chains. The expanded knowledge base distinguishes different financial situations, diagnoses their causes and generates explainable recommendations and tips. These results provide strong evidence for the tested scope, while the limitations above remain relevant to final acceptance.

## 13. Evidence and AI acknowledgement

Sources: repository `README.md`, `proposal/proposal.md`, `src/` modules, `tests/` modules and testing documentation; fresh pytest runs and trace instrumentation performed during this evaluation. ChatGPT assisted with test analysis, report drafting and documentation. Group members should review this report and retain an accurate acknowledgement of their own AI use.
