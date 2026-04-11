from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.backend import AQIPredictionService, PredictionLogger


AQI_COLORS = {
    "Good": "#2a9d8f",
    "Satisfactory": "#6cc06b",
    "Moderate": "#f4a261",
    "Poor": "#f77f00",
    "Very Poor": "#e76f51",
    "Severe": "#b00020",
}

POLLUTANT_COLORS = {
    "SO2": "#ff6b6b",
    "NO2": "#43c6b9",
    "PM2.5": "#3cb4d8",
    "PM10": "#4d96ff",
    "OZONE": "#7a77ff",
    "CO": "#9b5de5",
    "NH3": "#00b894",
}

MONTH_OPTIONS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]

NAV_OPTIONS = ["Home", "Map Explorer", "Visualization", "Prediction", "About"]


st.set_page_config(page_title="AirQuality AI", page_icon="AQI", layout="wide")

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=DM+Sans:wght@400;500;700&display=swap');

        :root {
            --navy: #264d73;
            --teal: #43c6b9;
            --bg: #f5f7fb;
            --panel: rgba(255, 255, 255, 0.94);
            --text: #20354b;
            --muted: #6b7d8f;
            --border: rgba(38, 77, 115, 0.10);
            --shadow: 0 18px 50px rgba(35, 59, 84, 0.10);
        }

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at top left, rgba(67, 198, 185, 0.10), transparent 20%),
                linear-gradient(180deg, #f6f8fb 0%, #eef3f8 100%);
            color: var(--text);
        }

        .block-container {
            max-width: 1220px;
            padding-top: 1.2rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3, h4 {
            font-family: 'Space Grotesk', sans-serif;
            color: var(--text);
            letter-spacing: -0.03em;
        }

        .topbar {
            background: linear-gradient(135deg, #24496d, #2f5c87);
            border-radius: 24px;
            padding: 1.15rem 1.4rem;
            color: white;
            box-shadow: var(--shadow);
            margin-bottom: 1rem;
        }

        .brand {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2rem;
            font-weight: 700;
            color: white;
        }

        .brand-sub {
            color: rgba(255,255,255,0.76);
            margin-top: 0.15rem;
        }

        .hero {
            background: linear-gradient(135deg, #2c5a87, #2d6ea3);
            border-radius: 28px;
            padding: 3.5rem 2rem;
            text-align: center;
            color: white;
            box-shadow: var(--shadow);
            margin-bottom: 1.4rem;
        }

        .hero h1 {
            color: white;
            font-size: 4rem;
            margin: 0;
        }

        .hero p {
            color: rgba(255,255,255,0.88);
            font-size: 1.2rem;
            margin-top: 0.85rem;
        }

        .glass-card {
            background: var(--panel);
            border: 1px solid var(--border);
            border-radius: 24px;
            padding: 1.4rem;
            box-shadow: var(--shadow);
        }

        .mini-stat {
            background: white;
            border-radius: 22px;
            border: 1px solid var(--border);
            box-shadow: var(--shadow);
            padding: 1.25rem;
            min-height: 132px;
        }

        .mini-stat-title {
            font-size: 0.95rem;
            color: var(--muted);
            margin-bottom: 0.2rem;
        }

        .mini-stat-value {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2.2rem;
            color: var(--text);
            font-weight: 700;
            line-height: 1.1;
        }

        .section-head {
            font-size: 2.45rem;
            margin-bottom: 0.25rem;
        }

        .section-copy {
            color: var(--muted);
            margin-bottom: 1rem;
        }

        .chart-card {
            background: white;
            border-radius: 26px;
            border: 1px solid var(--border);
            padding: 1.1rem 1.1rem 0.4rem 1.1rem;
            box-shadow: var(--shadow);
            margin-top: 1rem;
        }

        .map-legend-card {
            background: linear-gradient(180deg, #f8fbfe 0%, #ffffff 100%);
            border: 1px solid rgba(38, 77, 115, 0.10);
            border-radius: 20px;
            padding: 0.95rem 1rem;
            margin-top: 0.85rem;
        }

        .map-legend-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.05rem;
            color: var(--text);
            margin-bottom: 0.65rem;
        }

        .map-legend-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.65rem 1rem;
        }

        .map-legend-item {
            display: flex;
            align-items: center;
            gap: 0.55rem;
            color: var(--text);
            font-size: 0.94rem;
            background: rgba(255,255,255,0.88);
            border: 1px solid rgba(38, 77, 115, 0.08);
            border-radius: 999px;
            padding: 0.42rem 0.72rem;
        }

        .map-legend-dot {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            display: inline-block;
            box-shadow: 0 0 0 3px rgba(255,255,255,0.9);
        }

        .chart-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.8rem;
            color: var(--text);
            margin-bottom: 0.15rem;
        }

        .chart-subtitle {
            color: var(--muted);
            margin-bottom: 0.65rem;
        }

        .pill-note {
            display: inline-block;
            background: rgba(67, 198, 185, 0.14);
            color: #245c66;
            border-radius: 999px;
            padding: 0.42rem 0.8rem;
            font-size: 0.9rem;
            margin-bottom: 0.6rem;
        }

        .stRadio > div {
            background: rgba(255,255,255,0.86);
            border-radius: 14px;
            padding: 0.3rem;
        }

        div[role="radiogroup"] {
            gap: 0.35rem;
        }

        div[role="radiogroup"] label {
            background: rgba(255,255,255,0.72);
            border-radius: 12px;
            padding: 0.55rem 0.9rem;
            color: #111827 !important;
            border: 1px solid rgba(38, 77, 115, 0.10);
        }

        div[role="radiogroup"] label p {
            color: #111827 !important;
            font-weight: 600;
        }

        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div {
            border-radius: 16px !important;
            background: white !important;
            border: 1px solid var(--border) !important;
        }

        div[data-baseweb="select"] *,
        div[data-baseweb="input"] *,
        div[data-baseweb="select"] span,
        div[data-baseweb="input"] input {
            color: #111827 !important;
            opacity: 1 !important;
        }

        div[data-baseweb="select"] svg {
            fill: #111827 !important;
        }

        div[data-baseweb="input"] input::placeholder {
            color: #4b5563 !important;
            opacity: 1 !important;
        }

        div[data-testid="stNumberInput"] button {
            background: #1f2937 !important;
            color: white !important;
            border-color: #1f2937 !important;
        }

        div[data-testid="stNumberInput"] button svg {
            fill: white !important;
        }

        label[data-testid="stWidgetLabel"] p {
            color: var(--text);
            font-weight: 700;
        }

        div[data-testid="stMetric"],
        div[data-testid="stMetric"] *,
        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricLabel"] *,
        div[data-testid="stMetricValue"],
        div[data-testid="stMetricValue"] * {
            color: #111827 !important;
            opacity: 1 !important;
        }

        div[data-testid="stMetric"] {
            background: white !important;
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.7rem;
            box-shadow: 0 10px 26px rgba(35, 59, 84, 0.08);
        }

        .js-plotly-plot .legend text,
        .js-plotly-plot .gtitle,
        .js-plotly-plot .xtick text,
        .js-plotly-plot .ytick text {
            fill: #111827 !important;
            color: #111827 !important;
            opacity: 1 !important;
        }

        .stButton > button,
        .stDownloadButton > button,
        div[data-testid="stFormSubmitButton"] button {
            border-radius: 16px !important;
            border: 0 !important;
            min-height: 52px;
            background: linear-gradient(135deg, #2f5c87, #43c6b9) !important;
            color: white !important;
            font-weight: 700 !important;
            box-shadow: 0 14px 28px rgba(47, 92, 135, 0.22);
        }

        .prediction-shell {
            display: grid;
            grid-template-columns: 1.02fr 0.98fr;
            gap: 1.35rem;
            align-items: start;
        }

        .prediction-panel {
            background: white;
            border-radius: 26px;
            border: 1px solid var(--border);
            padding: 1.55rem;
            box-shadow: var(--shadow);
        }

        .prediction-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2rem;
            color: var(--text);
            margin-bottom: 0.15rem;
        }

        .prediction-subtitle {
            color: var(--muted);
            margin-bottom: 1rem;
        }

        .result-empty {
            min-height: 340px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            color: #8d99a6;
            border: 2px dashed rgba(38, 77, 115, 0.12);
            border-radius: 22px;
            background: linear-gradient(180deg, rgba(245, 249, 252, 0.95), rgba(255,255,255,0.95));
        }

        .result-empty-icon {
            font-size: 4rem;
            margin-bottom: 0.75rem;
            color: #c5d0da;
        }

        .result-main-card {
            background: linear-gradient(135deg, #234a71, #2d6ea3);
            border-radius: 24px;
            padding: 2rem 1.3rem;
            text-align: center;
            color: white;
            box-shadow: 0 16px 40px rgba(35, 74, 113, 0.22);
        }

        .result-kicker {
            color: rgba(255,255,255,0.82);
            font-size: 1rem;
            margin-bottom: 0.55rem;
        }

        .result-number {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 4.2rem;
            line-height: 1;
            font-weight: 700;
            margin: 0.2rem 0 0.55rem;
        }

        .result-unit {
            font-size: 1.15rem;
            color: rgba(255,255,255,0.88);
            margin-bottom: 1.2rem;
        }

        .result-badge {
            display: inline-block;
            padding: 0.8rem 1.6rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 1rem;
            letter-spacing: 0.04em;
        }

        .info-box {
            background: #f7fbff;
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 1rem 1.05rem;
            margin-top: 1rem;
        }

        .info-box-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.2rem;
            color: var(--text);
            margin-bottom: 0.35rem;
        }

        .summary-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.75rem;
            margin-top: 1rem;
        }

        .summary-item {
            background: #f8fbfd;
            border: 1px solid rgba(38, 77, 115, 0.08);
            border-radius: 16px;
            padding: 0.8rem 0.9rem;
        }

        .summary-label {
            color: var(--muted);
            font-size: 0.84rem;
            margin-bottom: 0.15rem;
        }

        .summary-value {
            color: var(--text);
            font-weight: 700;
            font-size: 1.02rem;
        }

        .field-hint {
            color: var(--muted);
            font-size: 0.86rem;
            margin-top: -0.35rem;
            margin-bottom: 0.85rem;
        }

        @media (max-width: 980px) {
            .prediction-shell {
                grid-template-columns: 1fr;
            }

            .summary-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource(show_spinner=False)
def get_services() -> tuple[AQIPredictionService, PredictionLogger]:
    return AQIPredictionService(), PredictionLogger()


def build_source_frame(service: AQIPredictionService) -> pd.DataFrame:
    frame = service.training_frame.copy()
    frame["last_update"] = pd.to_datetime(frame["last_update"], errors="coerce", dayfirst=True)
    frame["month_name"] = frame["last_update"].dt.strftime("%b")
    frame["year"] = frame["last_update"].dt.year
    return frame


def prettify_state_name(value: str) -> str:
    return str(value).replace("_", " ")


def get_prediction_defaults(frame: pd.DataFrame, state: str, pollutant_id: str) -> dict[str, float]:
    filtered = frame.copy()
    if state:
        state_frame = filtered[filtered["state"] == state]
        if not state_frame.empty:
            filtered = state_frame
    pollutant_frame = filtered[filtered["pollutant_id"] == pollutant_id]
    if not pollutant_frame.empty:
        filtered = pollutant_frame
    elif not filtered.empty and pollutant_id:
        global_pollutant = frame[frame["pollutant_id"] == pollutant_id]
        if not global_pollutant.empty:
            filtered = global_pollutant

    if filtered.empty:
        filtered = frame

    return {
        "pollutant_min": float(round(filtered["pollutant_min"].median(), 2)),
        "pollutant_max": float(round(filtered["pollutant_max"].median(), 2)),
        "latitude": float(round(filtered["latitude"].median(), 6)),
        "longitude": float(round(filtered["longitude"].median(), 6)),
        "temp_c": float(round(filtered["temp_c"].median(), 2)),
        "humidity": float(round(filtered["humidity"].median(), 2)),
        "wind_speed": float(round(filtered["wind_speed"].median(), 2)),
    }


def plotly_base(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color="#30485f"),
        margin=dict(l=20, r=20, t=30, b=20),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            font=dict(color="#111827", size=13),
        ),
        hoverlabel=dict(bgcolor="#1e293b", font_size=14),
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(48,72,95,0.08)", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="rgba(48,72,95,0.08)", zeroline=False)
    return fig


def top_states_chart(frame: pd.DataFrame) -> go.Figure:
    focus = frame[frame["pollutant_id"].isin(["SO2", "NO2", "PM2.5"])].copy()
    pivot = (
        focus.groupby(["state", "pollutant_id"], as_index=False)["pollutant_avg"]
        .mean()
        .pivot(index="state", columns="pollutant_id", values="pollutant_avg")
        .fillna(0)
    )
    pivot["overall"] = pivot.mean(axis=1)
    top = pivot.sort_values("overall", ascending=False).head(10).drop(columns="overall").reset_index()
    long = top.melt(id_vars="state", var_name="pollutant_id", value_name="pollutant_avg")

    fig = px.bar(
        long,
        x="state",
        y="pollutant_avg",
        color="pollutant_id",
        barmode="group",
        color_discrete_map=POLLUTANT_COLORS,
        labels={"state": "States", "pollutant_avg": "Concentration (ug/m3)", "pollutant_id": ""},
    )
    fig.update_traces(marker_line_width=1.5, opacity=0.82)
    return plotly_base(fig)


def pollutant_stats_radar(frame: pd.DataFrame) -> go.Figure:
    focus = frame[frame["pollutant_id"].isin(["SO2", "NO2", "PM2.5"])].copy()
    stats = (
        focus.groupby("pollutant_id")["pollutant_avg"]
        .agg(["mean", "median", "min", "max"])
        .round(2)
        .reset_index()
    )

    fig = go.Figure()
    axes = ["Mean", "Median", "Min", "Max", "Mean"]

    for _, row in stats.iterrows():
        values = [row["mean"], row["median"], row["min"], row["max"], row["mean"]]
        fig.add_trace(
            go.Scatterpolar(
                r=values,
                theta=axes,
                fill="toself",
                name=row["pollutant_id"],
                line=dict(color=POLLUTANT_COLORS.get(row["pollutant_id"], "#43c6b9"), width=3),
                opacity=0.35,
            )
        )

    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, gridcolor="rgba(48,72,95,0.10)"),
            angularaxis=dict(gridcolor="rgba(48,72,95,0.08)"),
        )
    )
    return plotly_base(fig)


def top_cities_chart(frame: pd.DataFrame) -> go.Figure:
    city_df = (
        frame.groupby("city", as_index=False)["pollutant_avg"]
        .mean()
        .sort_values("pollutant_avg", ascending=False)
        .head(12)
    )
    fig = px.bar(
        city_df,
        x="pollutant_avg",
        y="city",
        orientation="h",
        color="pollutant_avg",
        color_continuous_scale=["#bde9f7", "#43c6b9", "#2f5c87"],
        labels={"pollutant_avg": "Average concentration (ug/m3)", "city": "City"},
    )
    fig.update_layout(coloraxis_showscale=False)
    return plotly_base(fig)


def india_aqi_map(frame: pd.DataFrame) -> go.Figure:
    map_df = frame.copy()
    map_df["state_label"] = map_df["state"].map(prettify_state_name)
    map_df["city_label"] = map_df["city"].astype(str).str.replace("_", " ", regex=False)
    map_df["station"] = map_df["station"].fillna("Unknown station")
    map_df["aqi_category"] = map_df["aqi_category"].fillna("Unknown")
    map_df["last_update_label"] = map_df["last_update"].dt.strftime("%d-%m-%Y %H:%M:%S").fillna("Not available")
    map_df["range_label"] = map_df["pollutant_min"].round(2).astype(str) + " - " + map_df["pollutant_max"].round(2).astype(str)
    map_df["marker_size"] = map_df["pollutant_avg"].clip(lower=10).fillna(10)

    fig = px.scatter_geo(
        map_df,
        lat="latitude",
        lon="longitude",
        color="aqi_category",
        size="marker_size",
        size_max=22,
        hover_name="city_label",
        hover_data={
            "state_label": True,
            "pollutant_id": True,
            "pollutant_avg": ":.2f",
            "range_label": True,
            "station": True,
            "last_update_label": True,
            "latitude": False,
            "longitude": False,
            "marker_size": False,
            "aqi_category": False,
            "city_label": False,
        },
        color_discrete_map=AQI_COLORS,
        projection="mercator",
    )
    lat_min = float(map_df["latitude"].min()) - 2.5
    lat_max = float(map_df["latitude"].max()) + 2.5
    lon_min = float(map_df["longitude"].min()) - 3.5
    lon_max = float(map_df["longitude"].max()) + 3.5

    fig.update_geos(
        fitbounds="locations",
        showcountries=True,
        countrycolor="rgba(48,72,95,0.25)",
        showland=True,
        landcolor="#eef3f8",
        showocean=True,
        oceancolor="#dceaf6",
        showlakes=True,
        lakecolor="#dceaf6",
        coastlinecolor="rgba(48,72,95,0.18)",
        bgcolor="#ffffff",
        domain=dict(x=[0, 1], y=[0, 1]),
        lataxis=dict(range=[lat_min, lat_max]),
        lonaxis=dict(range=[lon_min, lon_max]),
    )
    fig.update_traces(
        marker=dict(line=dict(color="white", width=1.1), opacity=0.9),
        hovertemplate=(
            "<b>%{hovertext}</b><br>"
            "State: %{customdata[0]}<br>"
            "Pollutant: %{customdata[1]}<br>"
            "Current AQI: %{customdata[2]}<br>"
            "Range: %{customdata[3]}<br>"
            "Station: %{customdata[4]}<br>"
            "Updated: %{customdata[5]}<extra></extra>"
        ),
    )
    fig.update_layout(
        height=560,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        showlegend=False,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01,
            bgcolor="rgba(255,255,255,0.82)",
            borderwidth=0,
        ),
    )
    return fig


def category_donut(frame: pd.DataFrame) -> go.Figure:
    cat_df = frame["aqi_category"].value_counts().rename_axis("aqi_category").reset_index(name="count")
    fig = px.pie(
        cat_df,
        names="aqi_category",
        values="count",
        hole=0.58,
        color="aqi_category",
        color_discrete_map=AQI_COLORS,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return plotly_base(fig)


def live_trend_chart(log_df: pd.DataFrame) -> go.Figure:
    trend_df = log_df.copy()
    if "prediction_source" in trend_df.columns:
        trend_df = trend_df[trend_df["prediction_source"] == "streamlit_prediction"].copy()
    trend_df = trend_df.dropna(subset=["prediction_timestamp", "pollutant_avg"])
    trend_df["prediction_timestamp"] = pd.to_datetime(trend_df["prediction_timestamp"])
    trend_df = trend_df.sort_values("prediction_timestamp")
    fig = px.line(
        trend_df,
        x="prediction_timestamp",
        y="pollutant_avg",
        color="predicted_aqi_category",
        color_discrete_map=AQI_COLORS,
        markers=True,
        labels={
            "prediction_timestamp": "Prediction time",
            "pollutant_avg": "Predicted Avg",
            "predicted_aqi_category": "AQI Category",
        },
    )
    fig.update_traces(line_width=3)
    return plotly_base(fig)


service, logger = get_services()
source_df = build_source_frame(service)
log_df = logger.load()
defaults = service.feature_defaults
st.session_state.setdefault("latest_result", None)

raw_timestamp_count = source_df["last_update"].nunique(dropna=True)
is_snapshot_data = raw_timestamp_count <= 1

st.markdown(
    """
    <div class="topbar">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap;">
            <div>
                <div class="brand">AirQuality AI</div>
                <div class="brand-sub">Interactive AQI dashboard and prediction workspace</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

nav = st.radio("Navigate", NAV_OPTIONS, horizontal=True, label_visibility="collapsed")


def render_home() -> None:
    top_states = source_df["state"].nunique()
    total_records = len(source_df)
    pollutant_focus = source_df[source_df["pollutant_id"].isin(["SO2", "NO2", "PM2.5"])]

    metric_cols = st.columns(3, gap="large")
    metrics = [
        ("SO2 Average (ug/m3)", round(float(pollutant_focus.loc[pollutant_focus["pollutant_id"] == "SO2", "pollutant_avg"].mean()), 2), "#ff6b6b"),
        ("NO2 Average (ug/m3)", round(float(pollutant_focus.loc[pollutant_focus["pollutant_id"] == "NO2", "pollutant_avg"].mean()), 2), "#43c6b9"),
        ("PM2.5 Average (ug/m3)", round(float(pollutant_focus.loc[pollutant_focus["pollutant_id"] == "PM2.5", "pollutant_avg"].mean()), 2), "#3cb4d8"),
    ]
    for col, (label, value, color) in zip(metric_cols, metrics):
        with col:
            st.markdown(
                f"""
                <div class="mini-stat" style="border-left: 6px solid {color};">
                    <div class="mini-stat-title">{label}</div>
                    <div class="mini-stat-value">{value}</div>
                    <div style="color:#6b7d8f;margin-top:0.45rem;">Snapshot records: {total_records:,} | States covered: {top_states}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div class="chart-card">
            <div class="chart-title">Top Cities by Average Pollution</div>
            <div class="chart-subtitle">Highest mean pollutant concentration across monitored cities in the dataset snapshot.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.plotly_chart(top_cities_chart(source_df), use_container_width=True)

    col1, col2 = st.columns([0.62, 0.38], gap="large")
    with col1:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">AQI Category Distribution</div>
                <div class="chart-subtitle">How the source data spreads across AQI quality bands.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(category_donut(source_df), use_container_width=True)
    with col2:
        st.markdown(
            """
            <div class="glass-card">
                <div class="chart-title" style="font-size:1.55rem;">Dataset Snapshot</div>
                <div class="section-copy">The source CSV contains one observation timestamp, so historical trend charts from the raw file would be misleading. Live trend visualizations below use the prediction log as it grows.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.dataframe(
            source_df[["state", "city", "pollutant_id", "pollutant_avg"]].head(12),
            use_container_width=True,
            hide_index=True,
        )


def render_visualization() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>Data Visualization</h1>
            <p>Interactive charts and analytics for air quality data</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cards = st.columns(3, gap="large")
    summary_values = [
        ("SO2 Average (ug/m3)", "SO2", "#ff6b6b"),
        ("NO2 Average (ug/m3)", "NO2", "#43c6b9"),
        ("PM2.5 Average (ug/m3)", "PM2.5", "#3cb4d8"),
    ]
    for card, (label, pollutant, color) in zip(cards, summary_values):
        pollutant_series = source_df.loc[source_df["pollutant_id"] == pollutant, "pollutant_avg"]
        with card:
            st.markdown(
                f"""
                <div class="mini-stat" style="border-left: 6px solid {color};">
                    <div class="mini-stat-title">{label}</div>
                    <div class="mini-stat-value">{round(float(pollutant_series.mean()), 2)}</div>
                    <div style="color:#6b7d8f;margin-top:0.45rem;">Max: {round(float(pollutant_series.max()), 2)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div class="chart-card">
            <div class="chart-title">Top 10 States by Pollution Levels</div>
            <div class="chart-subtitle">Average pollutant concentrations across Indian states for SO2, NO2, and PM2.5.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.plotly_chart(top_states_chart(source_df), use_container_width=True)

    left, right = st.columns(2, gap="large")
    with left:
        title = "Live Prediction Trend" if not log_df.empty else "Trend Visualization Placeholder"
        subtitle = (
            "This trend becomes richer as users submit predictions and the Power BI log grows."
            if not log_df.empty
            else "No prediction history yet. Submit a few predictions to turn this into a true time-series chart."
        )
        st.markdown(
            f"""
            <div class="chart-card">
                <div class="chart-title">{title}</div>
                <div class="chart-subtitle">{subtitle}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if not log_df.empty:
            st.plotly_chart(live_trend_chart(log_df), use_container_width=True)
        else:
            placeholder = pd.DataFrame(
                {
                    "Stage": ["Run 1", "Run 2", "Run 3"],
                    "Predicted Avg": [0, 0, 0],
                }
            )
            fig = px.line(placeholder, x="Stage", y="Predicted Avg", markers=True)
            st.plotly_chart(plotly_base(fig), use_container_width=True)

    with right:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">Pollutant Distribution Comparison</div>
                <div class="chart-subtitle">Statistical comparison of different pollutants across mean, median, min, and max.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(pollutant_stats_radar(source_df), use_container_width=True)

    second_left, second_right = st.columns(2, gap="large")
    with second_left:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">Top 12 Cities by Average Pollution</div>
                <div class="chart-subtitle">City-wise comparison for the strongest pollution hotspots in the current dataset.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(top_cities_chart(source_df), use_container_width=True)

    with second_right:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">AQI Category Comparison</div>
                <div class="chart-subtitle">Category balance in the source data, useful for Power BI category comparison visuals.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(category_donut(source_df), use_container_width=True)

    if is_snapshot_data:
        st.markdown(
            """
            <div class="glass-card" style="margin-top:1rem;">
                <div class="pill-note">Visualization note</div>
                <div class="section-copy" style="margin-bottom:0;">
                    The source CSV is a one-time snapshot captured on a single date and hour, so true monthly or yearly historical charts are not available from the raw data alone.
                    The app therefore shows state, city, and pollutant comparisons from the dataset, and uses the prediction log for real time trend analysis as new predictions are made.
                </div>
                </div>
            """,
            unsafe_allow_html=True,
        )


def render_map_explorer() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>India AQI Map Explorer</h1>
            <p>Open a dedicated map view for state, city, and pollutant-wise AQI exploration.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    map_filter_col, map_chart_col = st.columns([0.34, 0.66], gap="large")
    state_options = ["All States"] + sorted(source_df["state"].dropna().astype(str).unique().tolist())

    with map_filter_col:
        selected_map_state = st.selectbox(
            "Map State",
            state_options,
            format_func=lambda value: "All States" if value == "All States" else prettify_state_name(value),
        )

        state_filtered_df = source_df if selected_map_state == "All States" else source_df[source_df["state"] == selected_map_state]
        city_options = ["All Cities"] + sorted(state_filtered_df["city"].dropna().astype(str).unique().tolist())
        selected_map_city = st.selectbox(
            "Map City",
            city_options,
            format_func=lambda value: "All Cities" if value == "All Cities" else value.replace("_", " "),
        )

        pollutant_options = ["All Pollutants"] + sorted(source_df["pollutant_id"].dropna().astype(str).unique().tolist())
        selected_map_pollutant = st.selectbox("Map Pollutant", pollutant_options)

        map_df = source_df.copy()
        if selected_map_state != "All States":
            map_df = map_df[map_df["state"] == selected_map_state]
        if selected_map_city != "All Cities":
            map_df = map_df[map_df["city"] == selected_map_city]
        if selected_map_pollutant != "All Pollutants":
            map_df = map_df[map_df["pollutant_id"] == selected_map_pollutant]

        location_count = int(len(map_df))
        mean_aqi = round(float(map_df["pollutant_avg"].mean()), 2) if not map_df.empty else 0.0
        dominant_category = (
            str(map_df["aqi_category"].mode().iloc[0])
            if not map_df.empty and not map_df["aqi_category"].mode().empty
            else "No data"
        )

        st.metric("Visible Locations", location_count)
        st.metric("Average AQI", mean_aqi if location_count else "No data")
        st.metric("Dominant Category", dominant_category)

        if not map_df.empty:
            st.markdown(
                f"""
                <div class="glass-card" style="margin-top:0.8rem;">
                    <div class="pill-note">Map details</div>
                    <div class="section-copy" style="margin-bottom:0;">
                        Showing <b>{location_count}</b> monitored locations for
                        <b>{'all pollutants' if selected_map_pollutant == 'All Pollutants' else selected_map_pollutant}</b>.
                        Hover over any marker to see city, station, current AQI, range, and update time.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with map_chart_col:
        if map_df.empty:
            st.info("No map data matches the selected filters.")
        else:
            st.plotly_chart(india_aqi_map(map_df), use_container_width=True)
            st.markdown(
                f"""
                <div class="map-legend-card">
                    <div class="map-legend-title">AQI Category Points</div>
                    <div class="map-legend-row">
                        <div class="map-legend-item"><span class="map-legend-dot" style="background:{AQI_COLORS['Good']};"></span>Good: clean air and low health risk</div>
                        <div class="map-legend-item"><span class="map-legend-dot" style="background:{AQI_COLORS['Satisfactory']};"></span>Satisfactory: acceptable with mild effects for some people</div>
                        <div class="map-legend-item"><span class="map-legend-dot" style="background:{AQI_COLORS['Moderate']};"></span>Moderate: sensitive groups should be careful</div>
                        <div class="map-legend-item"><span class="map-legend-dot" style="background:{AQI_COLORS['Poor']};"></span>Poor: breathing discomfort may begin</div>
                        <div class="map-legend-item"><span class="map-legend-dot" style="background:{AQI_COLORS['Very Poor']};"></span>Very Poor: health effects become more likely</div>
                        <div class="map-legend-item"><span class="map-legend-dot" style="background:{AQI_COLORS['Severe']};"></span>Severe: serious health impact, avoid exposure</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_prediction() -> None:
    state_options = sorted(source_df["state"].dropna().astype(str).unique().tolist())
    year_options = sorted({int(year) for year in source_df["year"].dropna().astype(int).tolist()} | {2024, 2025, 2026, 2027})

    left_col, right_col = st.columns([0.5, 0.5], gap="large")

    with left_col:
        st.markdown(
            """
            <div class="prediction-panel">
                <div class="prediction-title">Input Parameters</div>
                <div class="prediction-subtitle">Enter AQI model values to generate a prediction.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        top_left, top_right = st.columns(2, gap="medium")
        with top_left:
            selected_year = st.selectbox("Year", year_options, index=year_options.index(2026) if 2026 in year_options else 0)
        with top_right:
            selected_month = st.selectbox("Month", MONTH_OPTIONS, index=0)

        selected_state = st.selectbox(
            "State",
            state_options,
            index=state_options.index("Delhi") if "Delhi" in state_options else 0,
            format_func=prettify_state_name,
        )
        st.markdown('<div class="field-hint">Choose the state so the app can suggest location-aware defaults.</div>', unsafe_allow_html=True)

        pollutant_id = st.selectbox("Pollutant Type", service.pollutant_options, index=0)
        st.markdown('<div class="field-hint">Select the pollutant family used by the prediction model.</div>', unsafe_allow_html=True)

        suggested_defaults = get_prediction_defaults(source_df, selected_state, pollutant_id)
        selection_signature = (selected_year, selected_month, selected_state, pollutant_id)
        if st.session_state.get("prediction_signature") != selection_signature:
            st.session_state["prediction_signature"] = selection_signature
            st.session_state["pred_pollutant_min"] = suggested_defaults["pollutant_min"]
            st.session_state["pred_pollutant_max"] = suggested_defaults["pollutant_max"]
            st.session_state["pred_latitude"] = suggested_defaults["latitude"]
            st.session_state["pred_longitude"] = suggested_defaults["longitude"]
            st.session_state["pred_temp_c"] = suggested_defaults["temp_c"]
            st.session_state["pred_humidity"] = suggested_defaults["humidity"]
            st.session_state["pred_wind_speed"] = suggested_defaults["wind_speed"]

        pollutant_min = st.number_input("Pollutant Min", min_value=0.0, step=1.0, key="pred_pollutant_min")
        st.markdown('<div class="field-hint">Suggested from selected state and pollutant history.</div>', unsafe_allow_html=True)
        pollutant_max = st.number_input("Pollutant Max", min_value=0.0, step=1.0, key="pred_pollutant_max")
        st.markdown('<div class="field-hint">Suggested from selected state and pollutant history.</div>', unsafe_allow_html=True)
        latitude = st.number_input("Latitude", format="%.6f", key="pred_latitude")
        st.markdown('<div class="field-hint">Auto-filled from the selected state median location.</div>', unsafe_allow_html=True)
        longitude = st.number_input("Longitude", format="%.6f", key="pred_longitude")
        st.markdown('<div class="field-hint">Auto-filled from the selected state median location.</div>', unsafe_allow_html=True)
        temp_c = st.number_input("Temperature (C)", min_value=0.0, max_value=50.0, step=0.5, key="pred_temp_c")
        st.markdown('<div class="field-hint">Suggested environmental value based on the selected profile.</div>', unsafe_allow_html=True)
        humidity = st.number_input("Humidity (%)", min_value=0.0, max_value=100.0, step=1.0, key="pred_humidity")
        st.markdown('<div class="field-hint">Suggested environmental value based on the selected profile.</div>', unsafe_allow_html=True)
        wind_speed = st.number_input("Wind Speed", min_value=0.0, max_value=20.0, step=0.5, key="pred_wind_speed")
        st.markdown('<div class="field-hint">Suggested environmental value based on the selected profile.</div>', unsafe_allow_html=True)

        submitted = st.button("Predict AQI", use_container_width=True)

    if submitted:
        try:
            result = service.predict(
                {
                    "pollutant_id": pollutant_id,
                    "pollutant_min": pollutant_min,
                    "pollutant_max": pollutant_max,
                    "latitude": latitude,
                    "longitude": longitude,
                    "temp_c": temp_c,
                    "humidity": humidity,
                    "wind_speed": wind_speed,
                }
            )
            logger.append(
                {
                    "state": selected_state,
                    "city": prettify_state_name(selected_state),
                    "station": f"{prettify_state_name(selected_state)} prediction",
                    "selected_year": selected_year,
                    "selected_month": selected_month,
                    "selected_month_number": MONTH_OPTIONS.index(selected_month) + 1,
                    "pollutant_id": result.model_inputs["pollutant_id"],
                    "pollutant_min": result.model_inputs["pollutant_min"],
                    "pollutant_max": result.model_inputs["pollutant_max"],
                    "pollutant_range": result.model_inputs["pollutant_range"],
                    "latitude": result.model_inputs["latitude"],
                    "longitude": result.model_inputs["longitude"],
                    "temp_c": result.model_inputs["temp_c"],
                    "humidity": result.model_inputs["humidity"],
                    "wind_speed": result.model_inputs["wind_speed"],
                    "predicted_pollutant_avg": result.predicted_pollutant_avg,
                    "predicted_aqi_category": result.predicted_aqi_category,
                    "derived_aqi_category": result.model_inputs["derived_aqi_category"],
                }
            )
            st.session_state["latest_result"] = result
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

    latest_result = st.session_state.get("latest_result")

    with right_col:
        st.markdown(
            """
            <div class="prediction-panel">
                <div class="prediction-title">Prediction Results</div>
                <div class="prediction-subtitle">The predicted output appears here after you submit the form.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if latest_result is None:
            st.markdown(
                """
                <div class="result-empty">
                    <div class="result-empty-icon">⌁</div>
                    <div style="font-family:'Space Grotesk',sans-serif;font-size:2rem;font-weight:700;">No Predictions Yet</div>
                    <div style="max-width:430px;font-size:1.05rem;margin-top:0.45rem;">
                        Fill out the form on the left and click <b>Predict AQI</b> to view the result here.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            category_color = AQI_COLORS.get(latest_result.predicted_aqi_category, "#43c6b9")
            health_notes = {
                "Good": "Air quality is considered satisfactory and poses little or no risk.",
                "Satisfactory": "Air quality is acceptable, though a few sensitive people may notice mild effects.",
                "Moderate": "Sensitive groups should reduce long exposure and strenuous outdoor activity.",
                "Poor": "Breathing discomfort may appear, especially for children and people with respiratory conditions.",
                "Very Poor": "Health effects are more likely for the general public and sensitive groups.",
                "Severe": "Serious health impact is possible. Outdoor exposure should be minimized.",
            }
            st.markdown(
                f"""
                <div class="result-main-card">
                    <div class="result-kicker">Predicted Pollutant Average</div>
                    <div class="result-number">{latest_result.predicted_pollutant_avg}</div>
                    <div class="result-unit">ug/m3</div>
                    <div class="result-badge" style="background:{category_color};color:white;">{latest_result.predicted_aqi_category.upper()}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div class="info-box">
                    <div class="info-box-title">Health Impact</div>
                    <div style="color:#5f7182;">{health_notes.get(latest_result.predicted_aqi_category, "AQI category predicted successfully.")}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div class="summary-grid">
                    <div class="summary-item"><div class="summary-label">Year</div><div class="summary-value">{selected_year}</div></div>
                    <div class="summary-item"><div class="summary-label">Month</div><div class="summary-value">{selected_month}</div></div>
                    <div class="summary-item"><div class="summary-label">State</div><div class="summary-value">{prettify_state_name(selected_state)}</div></div>
                    <div class="summary-item"><div class="summary-label">Pollutant Type</div><div class="summary-value">{latest_result.inputs["pollutant_id"]}</div></div>
                    <div class="summary-item"><div class="summary-label">Predicted Category</div><div class="summary-value">{latest_result.predicted_aqi_category}</div></div>
                    <div class="summary-item"><div class="summary-label">Pollutant Min</div><div class="summary-value">{latest_result.inputs["pollutant_min"]}</div></div>
                    <div class="summary-item"><div class="summary-label">Pollutant Max</div><div class="summary-value">{latest_result.inputs["pollutant_max"]}</div></div>
                    <div class="summary-item"><div class="summary-label">Latitude</div><div class="summary-value">{latest_result.inputs["latitude"]}</div></div>
                    <div class="summary-item"><div class="summary-label">Longitude</div><div class="summary-value">{latest_result.inputs["longitude"]}</div></div>
                    <div class="summary-item"><div class="summary-label">Temperature</div><div class="summary-value">{latest_result.inputs["temp_c"]} C</div></div>
                    <div class="summary-item"><div class="summary-label">Humidity</div><div class="summary-value">{latest_result.inputs["humidity"]}%</div></div>
                    <div class="summary-item"><div class="summary-label">Wind Speed</div><div class="summary-value">{latest_result.inputs["wind_speed"]}</div></div>
                    <div class="summary-item"><div class="summary-label">Pollutant Range</div><div class="summary-value">{latest_result.model_inputs["pollutant_range"]}</div></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            composition_df = pd.DataFrame(
                {
                    "component": ["Pollutant Min", "Pollutant Max", "Temperature", "Humidity", "Wind Speed"],
                    "value": [
                        latest_result.inputs["pollutant_min"],
                        latest_result.inputs["pollutant_max"],
                        latest_result.inputs["temp_c"],
                        latest_result.inputs["humidity"],
                        latest_result.inputs["wind_speed"],
                    ],
                }
            )
            composition_fig = px.pie(
                composition_df,
                names="component",
                values="value",
                hole=0.58,
                color="component",
                color_discrete_sequence=["#ff6b6b", "#43c6b9", "#3cb4d8", "#f4a261", "#8ecae6"],
            )
            composition_fig.update_traces(textinfo="label+percent")
            st.plotly_chart(plotly_base(composition_fig), use_container_width=True)

    prediction_rows = log_df.copy()
    if "prediction_source" in prediction_rows.columns:
        prediction_rows = prediction_rows[prediction_rows["prediction_source"] == "streamlit_prediction"].copy()

    preview_columns = [
        "prediction_timestamp",
        "selected_year",
        "selected_month",
        "state",
        "pollutant_id",
        "pollutant_min",
        "pollutant_max",
        "pollutant_avg",
        "predicted_aqi_category",
    ]
    available_preview_columns = [column for column in preview_columns if column in prediction_rows.columns]
    preview_df = prediction_rows[available_preview_columns].tail(12).copy() if available_preview_columns else prediction_rows.tail(12).copy()

    rename_map = {
        "prediction_timestamp": "Prediction Time",
        "selected_year": "Year",
        "selected_month": "Month",
        "state": "State",
        "pollutant_id": "Pollutant",
        "pollutant_min": "Min",
        "pollutant_max": "Max",
        "pollutant_avg": "Predicted Avg",
        "predicted_aqi_category": "AQI Category",
    }
    preview_df = preview_df.rename(columns=rename_map)

    st.markdown(
        """
        <div class="glass-card" style="margin-top:1.2rem;">
            <div class="prediction-title" style="font-size:1.8rem;">Dataset Feed</div>
            <div class="prediction-subtitle">Recent prediction entries saved into <b>dataset.csv</b>, formatted for quick review and Power BI import.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    feed_left, feed_right = st.columns([0.72, 0.28], gap="large")
    with feed_left:
        if preview_df.empty:
            st.info("No prediction rows have been saved into dataset.csv yet.")
        else:
            st.dataframe(preview_df, use_container_width=True, hide_index=True)

    with feed_right:
        st.markdown(
            """
            <div class="glass-card">
                <div class="info-box-title">Dataset Summary</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.metric("Saved Predictions", int(len(prediction_rows)))
        if not prediction_rows.empty and "predicted_aqi_category" in prediction_rows.columns:
            latest_category = str(prediction_rows.iloc[-1]["predicted_aqi_category"])
            st.metric("Latest Category", latest_category)
        if not prediction_rows.empty and "pollutant_avg" in prediction_rows.columns:
            st.metric("Average Prediction", round(float(pd.to_numeric(prediction_rows["pollutant_avg"], errors="coerce").dropna().mean()), 2))

    st.download_button(
        label="Download dataset.csv",
        data=logger.log_path.read_bytes(),
        file_name=logger.log_path.name,
        mime="text/csv",
        use_container_width=True,
    )


def render_about() -> None:
    st.markdown(
        """
        <div class="glass-card">
            <div class="section-head">About This App</div>
            <div class="section-copy">
                This Streamlit frontend wraps the AQI prediction workflow without changing the prediction path.
                It combines two layers of analysis:
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        1. Source dataset visuals for pollutant, city, state, and category comparisons.
        2. Prediction log visuals for trend analysis as users generate more predictions over time.
        3. R-based AQI analysis in `r/aqi_r_analysis.R` for data cleaning, charts, Random Forest modelling, and report generation.
        """
    )
    st.markdown(
        """
        <div class="glass-card" style="margin-top:1rem;">
            <div class="info-box-title">R Code Requirement</div>
            <div class="section-copy" style="margin-bottom:0;">
                Run <b>Rscript r/aqi_r_analysis.R</b> from the project root to generate cleaned data, pollutant summaries, charts, and an R model report in <b>r/outputs/</b>.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.info("Power BI can import `app/data/prediction_log.csv` directly for dashboards, filters, trend reports, and category comparisons.")


if nav == "Home":
    render_home()
elif nav == "Map Explorer":
    render_map_explorer()
elif nav == "Visualization":
    render_visualization()
elif nav == "Prediction":
    render_prediction()
else:
    render_about()
