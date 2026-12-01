"""
budget_tool.py
--------------
BudgetBuddy: a function tool that gives a rough trip budget.

It is plain arithmetic, so the result is easy to check. The daily costs below are
ROUGH EXAMPLE VALUES in US dollars per person per day (excluding flights). Change them to suit.
"""

DAILY_COST_USD = {        # rough per-person daily cost (food, local transport, stay, activities)
    "budget": 80,
    "mid-range": 180,
    "luxury": 450,
}


def estimate_budget(days: int, level: str = "mid-range", travelers: int = 1) -> str:
    """
    Estimate the total cost of a trip (excluding flights).

    Args:
        days (int): Number of nights or days of the trip.
        level (str): "budget", "mid-range", or "luxury".
        travelers (int): Number of people travelling.

    Returns:
        str: The estimated total in USD, or a message about an invalid input.
    """
    level = level.strip().lower()                              # make the input case-insensitive
    if level not in DAILY_COST_USD:                            # reject unknown levels
        return f"Unknown level '{level}'. Use one of: {', '.join(DAILY_COST_USD)}."
    if days < 1 or travelers < 1:                              # need at least one day and one person
        return "Days and travelers must be at least 1."

    per_day = DAILY_COST_USD[level]                            # cost per person per day
    total = days * travelers * per_day                         # total for everyone and every day
    return (
        f"Estimated total for {travelers} traveler(s), {days} day(s), {level}: "
        f"about USD {total:,} (USD {per_day} per person per day, excluding flights)."
    )
