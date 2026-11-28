"""Tests for the reasoning module using the real knowledge base:
each output gets only the chain of rules that led to it, and
several tips can be given in one run."""

from src.Calculations import calculate
from src.inference_engine import Rule
from src.reasoning import NO_CONCLUSION, run_reasoning


def reason(income, essentials, optional, saved, target, months):
    budget = {"income": income, "essential_expenses": essentials,
                "optional_spending": optional, "current_savings": saved,
                "target": target, "deadline_months": months}
    return run_reasoning({**budget, **calculate(budget)})


def chain(result):
    return [line.split()[0] for line in result["rules_fired"]]


def test_shortfall_fixed_by_cutting_optional_is_a_three_step_chain():
    # Proposal laptop example: save 100/month, need 150, optional is 200
    result = reason(1000, 700, 200, 0, 600, 4)
    assert "Cutting your optional spending by EUR 50.00" in result["conclusion"]
    assert chain(result) == ["S5", "D1", "A2"]


def test_explanation_leaves_out_rules_that_did_not_lead_to_conclusion():
    # Essentials are 75% of income, so S7 fires, but it plays no part
    # in the advice to cut optional spending.
    result = reason(1000, 750, 150, 0, 600, 4)
    fired = [line.split()[0] for line in result["trace"]]
    assert "S7" in fired
    assert chain(result) == ["S5", "D1", "A2"]


def test_structural_deficit_is_a_four_step_chain():
    # Essentials alone exceed income, optional cuts cannot close the gap
    result = reason(800, 900, 50, 0, 600, 4)
    assert "too high for your income" in result["conclusion"]
    assert chain(result) == ["S2", "S7", "D4", "A5"]


def test_both_tips_are_shown_each_with_its_own_chain():
    # Optional is over 20% of income AND essentials over 70%
    result = reason(1000, 750, 250, 0, 600, 4)
    chains = [tip["chain"] for tip in result["tips"]]
    assert len(chains) == 2
    assert "S6" in chains[0] and chains[0][-1] == "T1"
    assert "S7" in chains[1] and chains[1][-1] == "T2"
    assert "S7" not in chains[0]  # each tip only shows its own reasons


def test_no_tips_for_a_balanced_budget():
    result = reason(2000, 1000, 100, 0, 600, 6)
    assert result["tips"] == []
    assert "achievable" in result["conclusion"]


def test_every_budget_gets_one_conclusion_with_an_explanation():
    for budget in [(1000, 700, 200, 0, 600, 4), (800, 900, 50, 0, 600, 4),
                    (900, 600, 300, 0, 600, 4), (900, 900, 0, 0, 600, 4),
                    (900, 600, 100, 700, 600, 2), (3000, 1000, 100, 0, 600, 12)]:
        result = reason(*budget)
        assert result["conclusion"] != NO_CONCLUSION
        assert result["rules_fired"]


def test_missing_conclusion_is_handled_instead_of_crashing():
    rules = [Rule("X", "never fires", ["missing_fact"], lambda f: {"conclusion": "x"})]
    result = run_reasoning({"a": 1}, rules)
    assert result["conclusion"] == NO_CONCLUSION
    assert result["tips"] == []