
import sqlite3
from pathlib import Path

import geopandas as gpd
import pandas as pd

DB_PATH = Path("database/ecowatch.sqlite")
OUTPUT_PATH = Path("maps/ecowatch_trees.gpkg")


def main():
    connection = sqlite3.connect(DB_PATH)

    try:
        df = pd.read_sql_query(
            "SELECT * FROM observations",
            connection
        )
    finally:
        connection.close()

    if df.empty:
        print("No observations available.")
        return

    gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(
            df["longitude"],
            df["latitude"]
        ),
        crs="EPSG:4326"
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    gdf.to_file(
        OUTPUT_PATH,
        layer="tree_observations",
        driver="GPKG"
    )

    print(f"GIS export successful: {OUTPUT_PATH}")
    print(f"Exported observations: {len(gdf)}")


if __name__ == "__main__":
    main()
