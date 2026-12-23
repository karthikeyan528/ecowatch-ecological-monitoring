
from datetime import date


VALID_HEALTH_STATUSES = {
    "healthy",
    "moderate",
    "poor",
    "unknown",
}


def validate_observation(record):
    errors = []

    if not record.get("tree_id"):
        errors.append("Missing tree ID")

    if not record.get("survey_date"):
        errors.append("Missing survey date")
    else:
        try:
            date.fromisoformat(record["survey_date"])
        except ValueError:
            errors.append("Invalid survey date")

    if record.get("health_status") not in VALID_HEALTH_STATUSES:
        errors.append("Invalid health status")

    for field in ("height_m", "canopy_diameter_m"):
        try:
            value = float(record[field])
            if value <= 0:
                errors.append(f"{field} must be positive")
        except (ValueError, TypeError, KeyError):
            errors.append(f"Invalid {field}")

    try:
        latitude = float(record["latitude"])
        longitude = float(record["longitude"])

        if not -90 <= latitude <= 90:
            errors.append("Invalid latitude")

        if not -180 <= longitude <= 180:
            errors.append("Invalid longitude")

    except (ValueError, TypeError, KeyError):
        errors.append("Invalid coordinates")

    return errors
