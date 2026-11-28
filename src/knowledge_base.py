import math

from src.inference_engine import Rule


# The knowledge base works in three layers that chain together:
#   1. situation rules turn the numbers into facts about the budget
#   2. diagnosis rules use those facts to work out what is causing the problem
#   3. advice rules use the diagnosis to give a recommendation (the conclusion)

# Rules are tried top to bottom, so more specific rules come before general ones.

# Layer 1: situation

# the target is already covered by current savings
s1 = Rule(
    name="S1",
    description="Current savings cover the target",
    premises=["remaining_target"],
    condition=lambda f: f["remaining_target"] == 0,
    conclude=lambda f: {"goal_met": True},
)

# spending more than you earn each month
s2 = Rule(
    name="S2",
    description="Spending is higher than income",
    premises=["monthly_savings"],
    condition=lambda f: f["monthly_savings"] < 0,
    conclude=lambda f: {"deficit": -f["monthly_savings"]},
)

# spending exactly what you earn, nothing left to save
s3 = Rule(
    name="S3",
    description="Spending equals income",
    premises=["monthly_savings", "remaining_target"],
    condition=lambda f: f["monthly_savings"] == 0 and f["remaining_target"] > 0,
    conclude=lambda f: {"break_even": True},
)

# saving at least what is needed each month
s4 = Rule(
    name="S4",
    description="Monthly savings cover the amount needed",
    premises=["monthly_savings", "needed_per_month", "remaining_target"],
    condition=lambda f: f["remaining_target"] > 0
    and f["monthly_savings"] > 0
    and f["monthly_savings"] >= f["needed_per_month"],
    conclude=lambda f: {"on_track": True},
)

# saving something but not enough
s5 = Rule(
    name="S5",
    description="Monthly shortfall identified",
    premises=["monthly_savings", "needed_per_month"],
    condition=lambda f: 0 < f["monthly_savings"] < f["needed_per_month"],
    # round up to the nearest cent so tiny gaps show as EUR 0.01 not EUR 0.00
    conclude=lambda f: {
        "shortfall": math.ceil(round((f["needed_per_month"] - f["monthly_savings"]) * 100, 6)) / 100
    },
)

# optional spending takes more than 20% of income
s6 = Rule(
    name="S6",
    description="Optional spending is high (over 20% of income)",
    premises=["optional_spending", "income"],
    condition=lambda f: f["optional_spending"] > 0.2 * f["income"],
    conclude=lambda f: {"high_optional_spending": True},
)

# essentials take more than 70% of income
s7 = Rule(
    name="S7",
    description="Essential expenses are heavy (over 70% of income)",
    premises=["essential_expenses", "income"],
    condition=lambda f: f["essential_expenses"] > 0.7 * f["income"],
    conclude=lambda f: {"essentials_heavy": True},
)

# Layer 2: diagnosis

# short each month but optional spending is big enough to cover the gap
d1 = Rule(
    name="D1",
    description="Cutting optional spending would close the shortfall",
    premises=["shortfall", "optional_spending"],
    condition=lambda f: f["optional_spending"] >= f["shortfall"],
    conclude=lambda f: {"cutting_optional_fixes_it": True},
)

# short each month, and even cutting all optional spending wouldn't be enough
d2 = Rule(
    name="D2",
    description="Cutting optional spending alone is not enough",
    premises=["shortfall", "optional_spending"],
    condition=lambda f: f["optional_spending"] < f["shortfall"],
    conclude=lambda f: {
        "cutting_optional_not_enough": True,
        "best_monthly_savings": f["monthly_savings"] + f["optional_spending"],
    },
)

# losing money, but it's down to optional spending
d3 = Rule(
    name="D3",
    description="Deficit is caused by optional spending",
    premises=["deficit", "optional_spending"],
    condition=lambda f: f["optional_spending"] >= f["deficit"],
    conclude=lambda f: {"deficit_caused_by_lifestyle": True},
)

# losing money, essentials are heavy and optional cuts can't fix it
d4 = Rule(
    name="D4",
    description="Deficit is structural (essentials too high for income)",
    premises=["deficit", "essentials_heavy", "optional_spending"],
    condition=lambda f: f["optional_spending"] < f["deficit"],
    conclude=lambda f: {"structural_deficit": True},
)

# on track and would finish before the deadline at the current rate
d5 = Rule(
    name="D5",
    description="Ahead of schedule",
    premises=["on_track", "remaining_target", "monthly_savings", "deadline_months"],
    condition=lambda f: math.ceil(f["remaining_target"] / f["monthly_savings"])
    < f["deadline_months"],
    conclude=lambda f: {
        "early_months": math.ceil(f["remaining_target"] / f["monthly_savings"])
    },
)

# Layer 3: advice

a1 = Rule(
    name="A1",
    description="Advise that the goal is already met",
    premises=["goal_met"],
    conclude=lambda f: {"conclusion": "You already have enough saved for this goal."},
)

a2 = Rule(
    name="A2",
    description="Advise cutting optional spending",
    premises=["cutting_optional_fixes_it", "shortfall"],
    conclude=lambda f: {
        "conclusion": f"You are short by EUR {f['shortfall']:.2f} per month. "
                      f"Cutting your optional spending by EUR {f['shortfall']:.2f} "
                      f"a month would get you there on time."
    },
)

a3 = Rule(
    name="A3",
    description="Advise a longer deadline",
    premises=["cutting_optional_not_enough", "shortfall", "best_monthly_savings",
              "remaining_target"],
    conclude=lambda f: {
        "suggested_months": math.ceil(f["remaining_target"] / f["best_monthly_savings"]),
        "conclusion": f"You are short by EUR {f['shortfall']:.2f} per month, and cutting "
                      f"optional spending alone won't cover it. If you cut it completely "
                      f"you could reach the goal in "
                      f"{math.ceil(f['remaining_target'] / f['best_monthly_savings'])} "
                      f"months, so consider a longer deadline or more income.",
    },
)

a4 = Rule(
    name="A4",
    description="Advise cutting optional spending to stop the deficit",
    premises=["deficit_caused_by_lifestyle", "deficit"],
    conclude=lambda f: {
        "conclusion": f"You are spending EUR {f['deficit']:.2f} more than you earn each "
                      f"month. Cutting optional spending by at least that much would stop "
                      f"the losses so you can start saving."
    },
)

a5 = Rule(
    name="A5",
    description="Advise increasing income or reducing essentials",
    premises=["structural_deficit", "deficit"],
    conclude=lambda f: {
        "conclusion": f"Your essential expenses are too high for your income, leaving a gap "
                      f"of EUR {f['deficit']:.2f} a month that optional cuts can't close. "
                      f"You need more income or lower essential costs before saving is possible."
    },
)

a6 = Rule(
    name="A6",
    description="Advise freeing up money from optional spending",
    premises=["break_even", "optional_spending", "remaining_target"],
    condition=lambda f: f["optional_spending"] > 0,
    conclude=lambda f: {
        "conclusion": f"Your expenses use up all of your income, so extending the deadline "
                      f"alone will not help. Cutting optional spending would free up to "
                      f"EUR {f['optional_spending']:.2f} a month, enough to reach the goal in "
                      f"{math.ceil(f['remaining_target'] / f['optional_spending'])} months."
    },
)

a7 = Rule(
    name="A7",
    description="Advise increasing income",
    premises=["break_even"],
    conclude=lambda f: {
        "conclusion": "Your expenses use up all of your income, so extending the deadline "
                      "alone will not help. You need to cut spending or increase income."
    },
)

a8 = Rule(
    name="A8",
    description="Advise that the goal will be reached early",
    premises=["early_months", "deadline_months"],
    conclude=lambda f: {
        "conclusion": f"Your goal is achievable by the deadline. At your current rate you "
                      f"would reach it in {f['early_months']} months, "
                      f"{f['deadline_months'] - f['early_months']} ahead of schedule."
    },
)

a9 = Rule(
    name="A9",
    description="Advise that the goal is achievable",
    premises=["on_track"],
    conclude=lambda f: {"conclusion": "Your goal is achievable by the deadline."},
)

# Tips: each one writes its own fact so both can show at once

t1 = Rule(
    name="T1",
    description="Tip about high optional spending",
    premises=["high_optional_spending", "conclusion"],
    conclude=lambda f: {
        "tip_optional": "Optional spending is over 20% of your income, so trimming it is "
                        "the quickest way to save faster."
    },
)

t2 = Rule(
    name="T2",
    description="Tip about heavy essential costs",
    premises=["essentials_heavy", "conclusion"],
    conclude=lambda f: {
        "tip_essentials": "Essentials take over 70% of your income, which leaves little "
                          "room for unexpected costs. An emergency fund is worth building."
    },
)


# order matters: the engine checks rules top to bottom
RULES = [
    s1, s2, s3, s4, s5, s6, s7,
    d1, d2, d3, d4, d5,
    a1, a2, a3, a4, a5, a6, a7, a8, a9,
    t1, t2,
]