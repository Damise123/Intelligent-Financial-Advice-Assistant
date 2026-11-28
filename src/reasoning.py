"""Reasoning module: runs forward chaining and builds the explanation.

The knowledge base produces two kinds of output fact:
    conclusion    the main advice (exactly one per run)
    tip...        extra tips (any fact whose name starts with "tip",
                    e.g. tip_optional, tip_essentials); there can be several

For each output, explain() walks back through the trace and keeps only the
rules that led to it. Rules that fired but did not contribute are left out
of that explanation, but still appear in the full trace.
"""

from src.inference_engine import describe_firing, explain, forward_chain
from src.knowledge_base import RULES

NO_CONCLUSION = "The assistant could not reach a conclusion for these figures."


def chain_of(result, fact_name):
    """Rule names that led to a fact, in firing order, e.g. ['S5', 'D1', 'A2']."""
    return [firing.rule.name for firing in explain(result, fact_name)]


def run_reasoning(facts, rules=RULES):
    result = forward_chain(facts, rules)

    # Facts keep the order they were added in, so tips appear in the
    # order the rules reached them.
    tip_keys = [key for key in result.facts if key.startswith("tip")]

    return {
        "conclusion": result.facts.get("conclusion", NO_CONCLUSION),
        "rules_fired": [
            describe_firing(firing) for firing in explain(result, "conclusion")
        ],
        "tips": [
            {"text": result.facts[key], "chain": chain_of(result, key)}
            for key in tip_keys
        ],
        "trace": [describe_firing(firing) for firing in result.trace],
        "facts": result.facts,
    }