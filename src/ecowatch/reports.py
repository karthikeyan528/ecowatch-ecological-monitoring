
from ecowatch.database import get_connection


def get_tree_summary():
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_trees,
                COUNT(DISTINCT scientific_name) AS species_count,
                ROUND(AVG(height_m), 2) AS average_height,
                ROUND(AVG(canopy_diameter_m), 2) AS average_canopy
            FROM observations
        """)

        summary_row = cursor.fetchone()

        cursor.execute("""
            SELECT health_status, COUNT(*)
            FROM observations
            GROUP BY health_status
            ORDER BY health_status
        """)

        health_rows = cursor.fetchall()

    return {
        "total_trees": summary_row[0],
        "species_count": summary_row[1],
        "average_height": summary_row[2],
        "average_canopy": summary_row[3],
        "health_distribution": dict(health_rows)
    }
