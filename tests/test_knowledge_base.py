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
    return forward_chain(calculate(budget), RULES)
# id, budget (income, expenses, savings, target, months), rules expected to fire
CASES = [
    ("KB01 normal budget", (1000, 600, 200, 1000, 3), ["R1"]),
    ("KB02 overspending", (800, 950, 100, 1000, 6), ["R3"]),
    ("KB03 balanced budget", (700, 700, 100, 500, 4), ["R3"]),
    ("KB04 exactly achievable", (1200, 900, 100, 1000, 3), ["R1"]),
    ("KB05 already achieved", (900, 600, 1200, 1000, 2), ["R0"]),
    ("KB06 shortfall", (1000, 900, 0, 600, 4), ["R2", "R4"]),
]
@pytest.mark.parametrize("name, budget, expected", CASES, ids=[c[0] for c in CASES])
def test_correct_rules_fire(name, budget, expected):
    assert run(*budget).fired_rule_names() == expected
def test_shortfall_chains_into_suggested_deadline():
    # same example as the proposal: save 100 a month, need 150
    result = run(1000, 900, 0, 600, 4)
    assert result.facts["shortfall"] == 50
    assert result.facts["suggested_months"] == 6
    assert "6 months" in result.facts["conclusion"]
def test_every_budget_gets_a_conclusion():
    for _, budget, _ in CASES:
        assert "conclusion" in run(*budget).facts
