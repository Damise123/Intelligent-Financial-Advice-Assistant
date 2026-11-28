"""Tests for the knowledge base rules, using the budgets from knowledge_base_testing.md."""
import pytest

from src.Calculations import calculate
from src.inference_engine import forward_chain
from src.knowledge_base import RULES


def run(income, expenses, savings, target, months, optional=0):
    budget = {
        "income": income,
        "essential_expenses": expenses,
        "optional_spending": optional,
        "current_savings": savings,
        "target": target,
        "deadline_months": months,
    }
    return forward_chain({**budget, **calculate(budget)}, RULES)


# id, budget (income, expenses, savings, target, months), rules expected to fire
CASES = [
    ("KB01 normal budget", (1000, 600, 200, 1000, 3), ["S4", "D5", "A8"]),
    ("KB02 overspending", (800, 950, 100, 1000, 6), ["S2", "S7", "D4", "A5", "T2"]),
    ("KB03 balanced budget", (700, 700, 100, 500, 4), ["S3", "S7", "A7", "T2"]),
    ("KB04 exactly achievable", (1200, 900, 100, 1000, 3), ["S4", "S7", "A9", "T2"]),
    ("KB05 already achieved", (900, 600, 1200, 1000, 2), ["S1", "A1"]),
    ("KB06 shortfall, no optional spending", (1000, 900, 0, 600, 4), ["S5", "S7", "D2", "A3", "T2"]),
]


@pytest.mark.parametrize("name, budget, expected", CASES, ids=[c[0] for c in CASES])
def test_correct_rules_fire(name, budget, expected):
    assert run(*budget).fired_rule_names() == expected


def test_shortfall_chains_into_suggested_deadline():
    # same example as the proposal: save 100 a month, need 150, no optional spending
    result = run(1000, 900, 0, 600, 4)
    assert result.facts["shortfall"] == 50
    assert result.facts["suggested_months"] == 6
    assert "6 months" in result.facts["conclusion"]


def test_shortfall_fixed_by_cutting_optional_spending():
    # laptop example: 100 left after 700 essentials and 200 optional, need 150
    result = run(1000, 700, 0, 600, 4, optional=200)
    assert result.fired_rule_names() == ["S5", "D1", "A2"]
    assert "Cutting your optional spending by EUR 50.00" in result.facts["conclusion"]


def test_deficit_caused_by_optional_spending():
    result = run(1000, 700, 0, 600, 4, optional=400)
    assert result.fired_rule_names() == ["S2", "S6", "D3", "A4", "T1"]
    assert "EUR 100.00 more than you earn" in result.facts["conclusion"]


def test_break_even_with_optional_spending_to_cut():
    result = run(1000, 800, 0, 600, 4, optional=200)
    assert result.fired_rule_names() == ["S3", "S7", "A6", "T2"]
    assert "reach the goal in 3 months" in result.facts["conclusion"]


def test_diagnosis_uses_situation_facts():
    # layer 2 rules only fire when a layer 1 fact exists
    result = run(1000, 700, 0, 600, 4, optional=200)
    assert "shortfall" in result.facts
    assert result.facts["cutting_optional_fixes_it"] is True
    assert "deficit" not in result.facts


def test_every_budget_gets_a_conclusion():
    for _, budget, _ in CASES:
        assert "conclusion" in run(*budget).facts