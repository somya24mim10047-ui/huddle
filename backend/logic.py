
def percentile(sorted_budgets, p):
    """Calculate a percentile using linear interpolation."""
    if not sorted_budgets:
        return None

    position = (len(sorted_budgets) - 1) * p
    lower = int(position)
    upper = min(lower + 1, len(sorted_budgets) - 1)

    fraction = position - lower

    return (
        sorted_budgets[lower] * (1 - fraction)
        + sorted_budgets[upper] * fraction
    )


def computeRange(budgets):
    """
    Return a comfortable group budget range.
    Individual budgets are never returned.
    """

    valid_budgets = sorted(
        float(b) for b in budgets
        if isinstance(b, (int, float))
        and not isinstance(b, bool)
        and 0 < b <= 100000
    )

    if len(valid_budgets) < 2:
        return {
            "min_budget": None,
            "max_budget": None,
            "message": "At least 2 willing members are required."
        }

    q1 = percentile(valid_budgets, 0.25)
    median = percentile(valid_budgets, 0.50)

    return {
        "min_budget": round(q1, 2),
        "max_budget": round(median, 2),
        "message": "Budget range calculated successfully."
    }
