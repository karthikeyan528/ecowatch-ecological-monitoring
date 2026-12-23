
import csv
import sqlite3

from pathlib import Path

from ecowatch.validator import validate_observation
from ecowatch.database import get_connection


def import_csv(csv_path):
    imported = 0
    rejected = []

    with open(csv_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row_number, row in enumerate(reader, start=2):
            # Provide a default when the source is not specified.
            row["source_type"] = row.get("source_type") or "manual"

            errors = validate_observation(row)

            if errors:
                rejected.append({
                    "row": row_number,
                    "tree_id": row.get("tree_id", ""),
                    "errors": errors
                })
                continue

            try:
                with get_connection() as connection:
                    connection.execute(
                        """
                        INSERT INTO observations (
                            tree_id, survey_date, common_name,
                            scientific_name, health_status,
                            height_m, canopy_diameter_m,
                            latitude, longitude, notes,
                            observer, source_type
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            row["tree_id"],
                            row["survey_date"],
                            row.get("common_name"),
                            row.get("scientific_name"),
                            row["health_status"],
                            float(row["height_m"]),
                            float(row["canopy_diameter_m"]),
                            float(row["latitude"]),
                            float(row["longitude"]),
                            row.get("notes"),
                            row.get("observer"),
                            row["source_type"]
                        )
                    )

                imported += 1

            except sqlite3.IntegrityError as error:
                rejected.append({
                    "row": row_number,
                    "tree_id": row.get("tree_id", ""),
                    "errors": [f"Database error: {error}"]
                })

    return {
        "imported": imported,
        "rejected": rejected
    }
