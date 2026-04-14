import re
from planner_config import PLANNING_PATTERNS, PLANNING_TEMPLATE


def is_planning_query(user_query):
    text = user_query.strip()
    return any(re.search(pattern, text) for pattern in PLANNING_PATTERNS)


def build_planning_note(user_query):
    if not is_planning_query(user_query):
        return ""

    return PLANNING_TEMPLATE.format(user_query=user_query)
