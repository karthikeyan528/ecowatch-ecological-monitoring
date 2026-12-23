
from ecowatch.database import get_connection


def get_total_trees():
    with get_connection() as connection:
        result = connection.execute(
            "SELECT COUNT(*) FROM observations"
        ).fetchone()

    return result[0]


def get_health_distribution():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT health_status, COUNT(*)
            FROM observations
            GROUP BY health_status
        """).fetchall()

    return dict(rows)


def get_poor_health_trees():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT tree_id, common_name, scientific_name,
                   health_status, height_m
            FROM observations
            WHERE health_status = 'poor'
        """).fetchall()

    return rows

def get_tree_by_id(tree_id):
    with get_connection() as connection:
        row = connection.execute("""
            SELECT tree_id, common_name, scientific_name,
                   health_status, height_m, canopy_diameter_m,
                   latitude, longitude
            FROM observations
            WHERE tree_id = ?
        """, (tree_id,)).fetchone()

    return row


def get_tallest_trees(limit=5):
    limit = max(1, min(int(limit), 20))

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT tree_id, common_name, scientific_name,
                   height_m, health_status
            FROM observations
            ORDER BY height_m DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return rows


def get_species_health_distribution():
    """Return tree observation counts grouped by species and health status."""

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                common_name,
                scientific_name,
                health_status,
                COUNT(*) AS observation_count
            FROM observations
            GROUP BY
                common_name,
                scientific_name,
                health_status
            ORDER BY
                common_name,
                health_status
        """).fetchall()

        return [
            {
                "common_name": row[0],
                "scientific_name": row[1],
                "health_status": row[2],
                "observation_count": row[3],
            }
            for row in rows
        ]

    finally:
        conn.close()

def get_ecological_risk_summary():
    """Summarise tree observation health and flag follow-up observations."""

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                health_status,
                COUNT(*) AS observation_count
            FROM observations
            GROUP BY health_status
        """).fetchall()

        total = sum(row[1] for row in rows)

        counts = {
            "healthy": 0,
            "moderate": 0,
            "poor": 0,
        }

        for status, count in rows:
            if status in counts:
                counts[status] = count

        percentages = {
            status: round((count / total) * 100, 2) if total else 0
            for status, count in counts.items()
        }

        follow_up_rows = conn.execute("""
            SELECT
                tree_id,
                survey_date,
                common_name,
                scientific_name,
                health_status,
                notes
            FROM observations
            WHERE health_status IN ('moderate', 'poor')
            ORDER BY
                CASE health_status
                    WHEN 'poor' THEN 1
                    WHEN 'moderate' THEN 2
                END,
                tree_id
        """).fetchall()

        follow_up = [
            {
                "tree_id": row[0],
                "survey_date": row[1],
                "common_name": row[2],
                "scientific_name": row[3],
                "health_status": row[4],
                "notes": row[5],
            }
            for row in follow_up_rows
        ]

        return {
            "total_observations": total,
            "health_counts": counts,
            "health_percentages": percentages,
            "follow_up_observations": follow_up,
        }

    finally:
        conn.close()
