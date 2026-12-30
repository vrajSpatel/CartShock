import pandas as pd
import pytest

from cartshock.analysis import basket_cost, query


def test_no_duplicate_rows():
    dupes = query("SELECT product, geo, month FROM prices GROUP BY ALL HAVING count(*) > 1")
    assert dupes.empty


def test_prices_are_positive_dollars():
    assert query("SELECT * FROM prices WHERE price <= 0").empty
    assert query("SELECT DISTINCT currency FROM price_units")["currency"].tolist() == ["Dollars"]


def test_every_product_has_a_known_unit():
    units = query("SELECT DISTINCT unit FROM prices")["unit"]
    assert set(units) == {"kg", "g", "L", "mL", "each", "dozen", "bags"}
    assert query("SELECT * FROM prices WHERE size IS NULL OR size <= 0").empty


def test_no_missing_months():
    gaps = query(
        """
        SELECT geo, product FROM prices GROUP BY ALL
        HAVING count(*) <> date_diff('month', min(month), max(month)) + 1
        """
    )
    assert gaps.empty


def test_basket_matches_hand_calculation():
    # Nova Scotia, January 2019, added up from the StatCan table
    by_hand = (
        5.63 + 3.53 + 5.61 + 4.24 * 0.5 + 2.81 * 2 + 2.27 + 9.14 * 0.5 + 11.85
        + 7.94 * 0.5 + 4.78 * 0.5 + 2.52 + 3.34 * 0.5 + 5.58 + 1.97 + 1.45
    )
    cost = query("SELECT cost FROM basket_cost WHERE geo = 'Nova Scotia' AND month = '2019-01-01'")
    assert cost["cost"][0] == pytest.approx(by_hand)


def test_basket_is_complete_every_month():
    assert query("SELECT DISTINCT items FROM basket_cost")["items"].tolist() == [15]


def test_cpi_starts_at_100():
    base = query("SELECT index_2019 FROM cpi WHERE month = '2019-01-01'")["index_2019"]
    assert (base == 100).all()


def test_basket_cost_uses_quantities():
    prices = pd.DataFrame({
        "geo": ["Canada"] * 3,
        "month": pd.to_datetime(["2019-01-01"] * 3),
        "product": ["Milk", "Eggs", "Tea"],
        "price": [5.0, 3.0, 4.0],
    })
    result = basket_cost(prices, {"Milk": 2, "Eggs": 0.5})
    assert result["cost"].tolist() == [11.5]


def test_basket_cost_skips_places_missing_an_item():
    prices = query("SELECT geo, month, product, price FROM prices WHERE month = '2019-01-01'")
    result = basket_cost(prices, {"Milk, 4 litres": 1, "Eggs, 1 dozen": 1})
    assert "Newfoundland and Labrador" not in set(result["geo"])
    assert len(result) == 10
