
from src.ecowatch.validator import validate_observation


def test_valid_observation():
    record = {
        "tree_id": "T001",
        "survey_date": "2026-12-23",
        "health_status": "healthy",
        "height_m": "5.2",
        "canopy_diameter_m": "3.4",
        "latitude": "12.9716",
        "longitude": "77.5946",
    }

    assert validate_observation(record) == []


def test_invalid_coordinates():
    record = {
        "tree_id": "T002",
        "survey_date": "2026-12-23",
        "health_status": "healthy",
        "height_m": "5.2",
        "canopy_diameter_m": "3.4",
        "latitude": "120",
        "longitude": "200",
    }

    errors = validate_observation(record)

    assert "Invalid latitude" in errors
    assert "Invalid longitude" in errors
