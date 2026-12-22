
from logic import computeRange


def test_three_members():
    result = computeRange([100, 200, 500])

    assert result["min_budget"] == 150
    assert result["max_budget"] == 200


def test_two_members():
    result = computeRange([100, 300])

    assert result["min_budget"] == 150
    assert result["max_budget"] == 200


def test_one_member():
    result = computeRange([100])

    assert result["min_budget"] is None


def test_empty_budgets():
    result = computeRange([])

    assert result["max_budget"] is None


def test_invalid_budgets():
    result = computeRange([0, -50, 100])

    assert result["min_budget"] is None
