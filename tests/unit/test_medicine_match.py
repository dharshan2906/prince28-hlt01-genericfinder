from genericfinder.retrieval.medicine_match import (
    match_medicine,
    parse_medicine_query,
)


def test_parse_atorvastatin_query():
    result = parse_medicine_query("Atorvastatin 10 mg tablet")
    assert result.ingredient == "atorvastatin"
    assert result.strength == "10mg"
    assert result.form == "tablet"


def test_exact_match():
    result = match_medicine(
        "Atorvastatin 10 mg tablet",
        "Atorvastatin Tablet 10 mg",
    )
    assert result["status"] == "exact_match"


def test_wrong_strength_is_not_exact():
    result = match_medicine(
        "Atorvastatin 10 mg tablet",
        "Atorvastatin Tablet 20 mg",
    )
    assert result["status"] == "partial_match"
    assert result["checks"]["strength"] is False


def test_wrong_ingredient_is_no_match():
    result = match_medicine(
        "Atorvastatin 10 mg tablet",
        "Rosuvastatin Tablet 10 mg",
    )
    assert result["status"] == "no_verified_match"


def test_missing_strength_is_not_exact():
    result = match_medicine(
        "Atorvastatin 10 mg tablet",
        "Atorvastatin Tablet",
    )
    assert result["status"] == "partial_match"
