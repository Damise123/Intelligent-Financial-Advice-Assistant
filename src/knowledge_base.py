import math

from src.inference_engine import Rule


# The knowledge base works in three layers that chain together:
#   1. situation rules turn the numbers into facts about the budget
#   2. diagnosis rules use those facts to work out what is causing the problem
#   3. advice rules use the diagnosis to give a recommendation (the conclusion)

# Rules are tried top to bottom, so more specific rules come before general ones.


RULES = [r0, r3, r1, r2, r4]