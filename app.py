
import sqlite3
import sys
from pathlib import Path

import pandas as pd
import streamlit as st


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "src"))

from ecowatch.database import initialise_database
from ecowatch.importer import import_csv

DB_PATH = BASE_DIR / "database" / "ecowatch.sqlite"

st.set_page_config(
    page_title="EcoWatch | Environmental Monitoring",
    page_icon="🌳",
    layout="wide",
)

# --------------------------------------------------
# DATABASE
# --------------------------------------------------

def ensure_database():
    if DB_PATH.exists():
        return

    initialise_database()

    csv_files = [
        BASE_DIR / "data" / "raw" / "tree_observations.csv",
        BASE_DIR / "data" / "raw" / "synthetic_demo_observations.csv",
    ]

    for csv_path in csv_files:
        if not csv_path.is_file():
            raise FileNotFoundError(
                f"Required demonstration data not found: {csv_path}"
            )

        result = import_csv(csv_path)

        print(
            f"Imported {result['imported']} records from "
            f"{csv_path.name}; rejected {len(result['rejected'])}."
        )


ensure_database()


@st.cache_data
def load_observations():
    with sqlite3.connect(DB_PATH) as conn:
        data = pd.read_sql_query(
            """
            SELECT *
            FROM observations
            ORDER BY survey_date DESC, tree_id
            """,
            conn,
        )

    data["survey_date"] = pd.to_datetime(
        data["survey_date"], errors="coerce"
    )

    return data


df = load_observations()

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🌳 EcoWatch")
st.subheader("Ecological Field Monitoring Dashboard")

st.write(
    "Explore vegetation observations, species health, "
    "monitoring priorities and geographic distribution."
)

st.info(
    "Data notice: This project currently uses demonstration records. "
    "Synthetic records and manually entered sample records are not "
    "verified field-survey measurements."
)


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Monitoring Filters")

health_options = sorted(df["health_status"].dropna().unique())

selected_health = st.sidebar.multiselect(
    "Health status",
    health_options,
    default=health_options,
)

species_options = sorted(df["common_name"].dropna().unique())

selected_species = st.sidebar.multiselect(
    "Tree species",
    species_options,
    default=species_options,
)

source_options = sorted(df["source_type"].dropna().unique())

selected_sources = st.sidebar.multiselect(
    "Data source",
    source_options,
    default=source_options,
)

date_values = df["survey_date"].dropna()

if not date_values.empty:
    min_date = date_values.min().date()
    max_date = date_values.max().date()

    selected_dates = st.sidebar.date_input(
        "Survey date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
else:
    selected_dates = None


# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------

filtered = df[
    df["health_status"].isin(selected_health)
    & df["common_name"].isin(selected_species)
    & df["source_type"].isin(selected_sources)
].copy()

if selected_dates and len(selected_dates) == 2:
    start_date, end_date = selected_dates

    filtered = filtered[
        filtered["survey_date"].dt.date.between(
            start_date, end_date
        )
    ]


# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

st.divider()
st.header("Monitoring Overview")

total = len(filtered)

species_count = filtered["scientific_name"].nunique()

healthy = (filtered["health_status"] == "healthy").sum()
moderate = (filtered["health_status"] == "moderate").sum()
poor = (filtered["health_status"] == "poor").sum()
unknown = (filtered["health_status"] == "unknown").sum()

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Observations", total)
col2.metric("Species", species_count)
col3.metric("Healthy", int(healthy))
col4.metric("Needs attention", int(moderate + poor))
col5.metric("Unknown", int(unknown))


# --------------------------------------------------
# HEALTH ANALYTICS
# --------------------------------------------------

st.divider()
st.header("Tree Health Analytics")

left, right = st.columns(2)

with left:
    st.subheader("Health Distribution")

    health_order = ["healthy", "moderate", "poor", "unknown"]

    health_data = (
        filtered["health_status"]
        .value_counts()
        .reindex(health_order, fill_value=0)
        .rename_axis("Health")
        .reset_index(name="Observations")
    )

    if total:
        st.bar_chart(
            health_data.set_index("Health")
        )

        health_data["Percentage"] = (
            health_data["Observations"] / total * 100
        ).round(2)

        st.dataframe(
            health_data,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No observations for these filters.")


with right:
    st.subheader("Species-wise Health")

    species_health = pd.crosstab(
        filtered["common_name"],
        filtered["health_status"],
    )

    species_health = species_health.reindex(
        columns=health_order,
        fill_value=0,
    )

    if not species_health.empty:
        st.bar_chart(species_health)
        st.dataframe(
            species_health,
            use_container_width=True,
        )
    else:
        st.info("No species data available.")


# --------------------------------------------------
# SPECIES CHARACTERISTICS
# --------------------------------------------------

st.divider()
st.header("Species Characteristics")

if not filtered.empty:
    species_stats = (
        filtered.groupby("common_name")
        .agg(
            Observations=("tree_id", "count"),
            Average_Height_m=("height_m", "mean"),
            Average_Canopy_m=("canopy_diameter_m", "mean"),
        )
        .round(2)
        .sort_values("Observations", ascending=False)
    )

    st.dataframe(
        species_stats,
        use_container_width=True,
    )
else:
    st.info("No data available for species statistics.")


# --------------------------------------------------
# FOLLOW-UP MONITORING
# --------------------------------------------------

st.divider()
st.header("Follow-up Monitoring")

follow_up = filtered[
    filtered["health_status"].isin(["moderate", "poor"])
].copy()

if not follow_up.empty:
    st.warning(
        f"{len(follow_up)} observation(s) flagged for follow-up."
    )

    st.dataframe(
        follow_up[
            [
                "tree_id",
                "common_name",
                "scientific_name",
                "health_status",
                "survey_date",
                "notes",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.success("No moderate or poor observations in this selection.")


# --------------------------------------------------
# GEOGRAPHIC MONITORING
# --------------------------------------------------

st.divider()
st.header("Geographic Monitoring")

map_data = filtered.dropna(
    subset=["latitude", "longitude"]
).copy()

if not map_data.empty:
    st.map(
        map_data,
        latitude="latitude",
        longitude="longitude",
        size=80,
    )

    st.caption(
        "Map positions represent recorded coordinates. "
        "Demonstration coordinates are not verified survey locations."
    )

    st.dataframe(
        map_data[
            [
                "tree_id",
                "common_name",
                "health_status",
                "latitude",
                "longitude",
                "source_type",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No geographic coordinates available.")


# --------------------------------------------------
# COMPLETE DATA
# --------------------------------------------------

st.divider()
st.header("Observation Records")

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True,
)

st.caption(
    f"Showing {len(filtered)} of {len(df)} database observations."
)

st.caption(
    "EcoWatch | Ecological Monitoring & GIS Portfolio Project"
)
