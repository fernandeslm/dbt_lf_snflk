# Import python packages
import streamlit as st
import os

# Write directly to the app
st.title(f"Ronaldo Dataset analysis :soccer: {st.__version__}")
st.write(
  """
  Analysis and performance of Ronaldo overtime!
  """
)

# Create a database connection to Snowflake
conn = st.connection("snowflake", ttl=os.getenv("SNOWFLAKE_CONNECTION_TTL"))
session = conn.session()

TABLE = "ANALYTICS.DBT_DEV.STG_YDS_DATA"
st.title("Shot Analysis Dashboard")
st.caption("Explore shot volume, accuracy, and location.")

# Filter
season_values = session.sql(f"""
    SELECT DISTINCT "GAME_SEASON"
    FROM {TABLE}
    WHERE "GAME_SEASON" IS NOT NULL
    ORDER BY "GAME_SEASON"
""").to_pandas()["GAME_SEASON"].tolist()

selected_season = st.selectbox(
    "Season",
    ["All seasons"] + [str(s) for s in season_values],
)

season_filter = "" if selected_season == "All seasons" else "AND GAME_SEASON = ?"
params = [] if selected_season == "All seasons" else [selected_season]

# Summary metrics
kpi = session.sql(f"""
    SELECT
        COUNT(*) AS SHOTS,
        AVG("IS_GOAL") * 100 AS ACCURACY_PCT,
        AVG("DISTANCE_OF_SHOT") AS AVG_DISTANCE
    FROM {TABLE}
    WHERE "IS_GOAL" IS NOT NULL
    {season_filter}
""", params=params).to_pandas().iloc[0]

c1, c2, c3 = st.columns(3)
c1.metric("Shots with known outcome", f"{int(kpi['SHOTS']):,}")
c2.metric("Shot accuracy", f"{kpi['ACCURACY_PCT']:.1f}%")
c3.metric("Average shot distance", f"{kpi['AVG_DISTANCE']:.1f}")


queried_data = session.sql(f"""
    SELECT "GAME_SEASON", COUNT(*) AS SHOT_ATTEMPTS,
           AVG("IS_GOAL") * 100 AS GOAL_PCT
    FROM {TABLE}
    WHERE "IS_GOAL" IS NOT NULL
    GROUP BY "GAME_SEASON"
    ORDER BY "GAME_SEASON"
""").to_pandas()

st.subheader("Goal percentage by season")
st.bar_chart(data=queried_data, x="GAME_SEASON", y="GOAL_PCT")

st.subheader("Underlying data")
st.dataframe(queried_data, use_container_width=True)

# Seasonal volume and accuracy
season_df = session.sql(f"""
    SELECT
        "GAME_SEASON",
        COUNT(*) AS SHOTS,
        AVG("IS_GOAL") * 100 AS ACCURACY_PCT
    FROM {TABLE}
    WHERE "IS_GOAL" IS NOT NULL 
    AND "GAME_SEASON" IS NOT NULL
    {season_filter}
    GROUP BY "GAME_SEASON"
    ORDER BY "GAME_SEASON"
""", params=params).to_pandas()

left, right = st.columns(2)
with left:
    st.subheader("Shot attempts by season")
    st.bar_chart(season_df, x="GAME_SEASON", y="SHOTS")

with right:
    st.subheader("Accuracy by season")
    st.line_chart(season_df, x="GAME_SEASON", y="ACCURACY_PCT")

# Accuracy by court area
area_df = session.sql(f"""
    SELECT
        COALESCE("AREA_OF_SHOT", 'Unknown') AS AREA,
        COUNT(*) AS SHOTS,
        AVG("IS_GOAL") * 100 AS ACCURACY_PCT
    FROM {TABLE}
    WHERE "IS_GOAL" IS NOT NULL
    {season_filter}
    GROUP BY AREA
    ORDER BY SHOTS DESC
""", params=params).to_pandas()

st.subheader("Accuracy by shot area")
st.bar_chart(area_df, x="AREA", y="ACCURACY_PCT")


# Accuracy by distance band
distance_df = session.sql(f"""
    SELECT
        CASE
            WHEN "DISTANCE_OF_SHOT" < 8 THEN 'Under 8 ft'
            WHEN "DISTANCE_OF_SHOT" < 16 THEN '8–15 ft'
            WHEN "DISTANCE_OF_SHOT" < 24 THEN '16–23 ft'
            ELSE '24+ ft'
        END AS DISTANCE_BAND,
        COUNT(*) AS SHOTS,
        AVG("IS_GOAL") * 100 AS ACCURACY_PCT
    FROM {TABLE}
    WHERE "IS_GOAL" IS NOT NULL
      AND "DISTANCE_OF_SHOT" IS NOT NULL
    {season_filter}
    GROUP BY "DISTANCE_BAND"
    ORDER BY MIN("DISTANCE_OF_SHOT")
""", params=params).to_pandas()

left, right = st.columns(2)
with left:
    st.subheader("Shot volume by distance")
    st.bar_chart(distance_df, x="DISTANCE_BAND", y="SHOTS")

with right:
    st.subheader("Accuracy by distance")
    st.bar_chart(distance_df, x="DISTANCE_BAND", y="ACCURACY_PCT")

# A sample of shot coordinates keeps the plot responsive
location_df = session.sql(f"""
    SELECT
        "LOCATION_X",
        "LOCATION_Y",
        CASE WHEN "IS_GOAL" = 1 THEN 'Made' ELSE 'Missed' END AS RESULT
    FROM {TABLE}
    WHERE "LOCATION_X" IS NOT NULL
      AND "LOCATION_Y" IS NOT NULL
      AND "IS_GOAL" IS NOT NULL
    {season_filter}
    ORDER BY RANDOM()
    LIMIT 3000
""", params=params).to_pandas()

st.subheader("Shot locations")
st.scatter_chart(
    location_df,
    x="LOCATION_X",
    y="LOCATION_Y",
    color="RESULT",
    height=500,
)

with st.expander("Show distance breakdown"):
    st.dataframe(distance_df, use_container_width=True)











