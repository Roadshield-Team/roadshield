import json
import textwrap
from pathlib import Path

import streamlit as st
import pandas as pd
import folium
import plotly.express as px
from streamlit_folium import st_folium

ROOT = Path(__file__).resolve().parent

BG = "#0B1519"
PANEL = "#15282D"
MINT = "#A8DCC6"
IVORY = "#F4F1E9"
MUTED = "#C0D0CC"
CORAL = "#EF786B"
AMBER = "#E5B66D"

COLORS = {
    "High": CORAL,
    "Medium": AMBER,
    "Low": MINT,
    "Not rated": "#849395"
}

MAP_COLORS = {
    "High": "#D00000", 
    "Medium": "#FF8800", 
    "Low": "#1B9E4B", 
    "Not rated": "#5B6770"
}

st.set_page_config(
    page_title="ROADSHIELD | Road Safety Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:ital,wght@0,500;0,600;1,500&display=swap');

.stApp {
    background: #0B1519;
    color: #F4F1E9;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

h1, h2, h3, h4, p {
    color: #F4F1E9;
}

h2, h3 {
    font-weight: 500;
    letter-spacing: -0.6px;
}

[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
    color: #C0D0CC !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(
        145deg, #192E32, #112126
    );
    border: 1px solid #30464A;
    padding: 22px;
    border-radius: 18px;
    min-height: 125px;
    transition: transform 0.2s ease,
                border-color 0.2s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: #A8DCC6;
}

[data-testid="stMetricValue"] {
    color: #F4F1E9;
    font-weight: 500;
    letter-spacing: -1px;
}

[data-testid="stMetricLabel"] p {
    color: #A8DCC6;
    font-size: 13px;
}

[data-testid="stTabs"] button {
    font-size: 15px;
    padding: 15px 25px;
    color: #C0D0CC;
}

[data-testid="stTabs"] button[aria-selected="true"] {
    color: #A8DCC6;
}

[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    background-color: #A8DCC6;
}

[data-baseweb="select"] > div {
    background-color: #15282D;
    border-color: #30464A;
    border-radius: 10px;
    color: #F4F1E9;
}

.stDownloadButton button {
    background: #A8DCC6;
    color: #0B1519;
    border: none;
    border-radius: 30px;
    padding: 12px 25px;
    font-weight: 600;
}

.stDownloadButton button:hover {
    background: #D1EEE1;
    color: #0B1519;
}

iframe {
    border-radius: 16px;
}

hr {
    border-color: #30464A;
    margin: 2rem 0;
}

.brand {
    font-size: 25px;
    font-weight: 700;
    letter-spacing: -1.2px;
    color: #F4F1E9;
}

.brand-dot {
    color: #A8DCC6;
}

.brand-subtitle {
    font-size: 10px;
    letter-spacing: 3px;
    color: #C0D0CC;
    margin-top: 5px;
}

.location {
    text-align: right;
    font-size: 11px;
    letter-spacing: 2px;
    color: #A8DCC6;
    padding-top: 12px;
}

.hero {
    position: relative;
    overflow: hidden;
    padding: 65px 48px;
    border-radius: 24px;
    border: 1px solid #30464A;
    margin: 25px 0;
    background:
        radial-gradient(
            ellipse at 90% 10%,
            #385E55 0%,
            transparent 55%
        ),
        repeating-linear-gradient(
            115deg,
            transparent 0px,
            transparent 48px,
            rgba(168,220,198,0.035) 49px,
            transparent 51px
        ),
        repeating-linear-gradient(
            25deg,
            transparent 0px,
            transparent 70px,
            rgba(168,220,198,0.035) 71px,
            transparent 73px
        ),
        linear-gradient(
            120deg, #102125, #203D3D
        );
}

.eyebrow {
    color: #A8DCC6;
    font-size: 11px;
    letter-spacing: 3px;
    font-weight: 600;
    text-transform: uppercase;
    margin-bottom: 18px;
}

.hero-title {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: clamp(40px, 5.5vw, 80px);
    line-height: 1.08;
    font-weight: 500;
    letter-spacing: -2px;
    color: #F4F1E9;
    margin: 0;
}

.hero-accent {
    color: #A8DCC6;
    font-style: italic;
}

.hero-description {
    color: #C0D0CC;
    font-size: 16px;
    line-height: 1.8;
    max-width: 650px;
    margin-top: 24px;
}

.hero-tag {
    display: inline-block;
    color: #A8DCC6;
    border: 1px solid #648A7D;
    border-radius: 30px;
    padding: 9px 18px;
    font-size: 11px;
    letter-spacing: 1.5px;
    margin-top: 22px;
}

.section-number {
    color: #A8DCC6;
    font-size: 11px;
    letter-spacing: 2.5px;
    margin-top: 20px;
    margin-bottom: 7px;
}

.section-heading {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 34px;
    color: #F4F1E9;
    line-height: 1.2;
    margin-bottom: 12px;
}

.score-panel {
    background: linear-gradient(
        135deg, #192F32, #112126
    );
    border: 1px solid #30464A;
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 18px;
}

.score-number {
    font-size: 60px;
    line-height: 1.1;
    letter-spacing: -3px;
    font-weight: 500;
}

.small-label {
    color: #C0D0CC;
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.footer {
    color: #C0D0CC;
    font-size: 11px;
    letter-spacing: 1.5px;
    border-top: 1px solid #30464A;
    padding-top: 25px;
    margin-top: 50px;
}

@media (max-width: 700px) {
    .hero {
        padding: 35px 22px;
    }

    .hero-title {
        font-size: 42px;
    }

    .section-heading {
        font-size: 28px;
    }

    .location {
        text-align: left;
    }
}

</style>
""")

def render_html(content):
    st.html(" ".join(line.strip() for line in content.splitlines() if line.strip()))
@st.cache_data
def load_data(modified_time):
    with open(
        ROOT / "data" / "segments_scored.geojson",
        encoding="utf-8"
    ) as f:
        geojson = json.load(f)

    df = pd.DataFrame([
        feature["properties"]
        for feature in geojson["features"]
    ])

    return geojson, df


data_path = ROOT / "data" / "segments_scored.geojson"

if not data_path.exists():
    st.error("Run scripts/build_dashboard_data.py first.")
    st.stop()

geojson, df = load_data(data_path.stat().st_mtime)


def section(number, heading):
    render_html(f"""
        <div class="section-number">{number}</div>
        <div class="section-heading">{heading}</div>
        """)


def show_chart(fig, height=320):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        font=dict(
            family="DM Sans, Arial",
            color=IVORY,
            size=12
        ),
        margin=dict(l=15, r=20, t=30, b=20),
        height=height,
        legend=dict(
            orientation="h",
            y=-0.2
        )
    )

    fig.update_xaxes(
        gridcolor="#263B3E",
        zeroline=False
    )

    fig.update_yaxes(
        gridcolor="#263B3E",
        zeroline=False
    )

    st.plotly_chart(
        fig,
        width="stretch",
        theme=None
    )


def make_map(selected, mode, focus):
    m = folium.Map(
        tiles=None,
        control_scale=True,
        prefer_canvas=True
    )

    folium.TileLayer(
        tiles="OpenStreetMap",
        name="Street map"
    ).add_to(m)

    maximum = max(
        float(df["historical_incidents"].max()), 1
    )

    def style(feature):
        p = feature["properties"]

        if mode == "Hybrid priority":
            color = MAP_COLORS.get(
                p["risk_class"], "#849395"
            )

        elif mode == "Geospatial risk":
            color = MAP_COLORS.get(
                p["geospatial_class"], "#849395"
            )

        else:
            ratio = p["historical_incidents"] / maximum

            if ratio >= 0.7:
                color = MAP_COLORS["High"]
            elif ratio >= 0.4:
                color = MAP_COLORS["Medium"]
            else:
                color = MAP_COLORS["Low"]

        return {
            "color": color,
            "weight": 14 if p["segment_id"] == selected else 8,
            "opacity": 1 if p["segment_id"] == selected else 0.5
        }

    layer = folium.GeoJson(
        geojson,
        style_function=style,
        highlight_function=lambda f: {
            "weight": 12,
            "opacity": 1
        },
        tooltip=folium.GeoJsonTooltip(
            fields=[
                "segment_id",
                "name",
                "risk_class",
                "historical_incidents"
            ],
            aliases=[
                "Segment:",
                "Road:",
                "Hybrid priority:",
                "Reported incidents:"
            ],
            style="""
                background-color: #15282D;
                color: #F4F1E9;
                border: 1px solid #A8DCC6;
                border-radius: 8px;
                padding: 10px;
            """
        )
    ).add_to(m)

    if focus:
        selected_feature = next(
            f for f in geojson["features"]
            if f["properties"]["segment_id"] == selected
        )

        bounds = folium.GeoJson(
            selected_feature
        ).get_bounds()

    else:
        bounds = layer.get_bounds()

    m.fit_bounds(
        bounds,
        padding=(30, 30),
        max_zoom=17
    )

    folium.LayerControl(
        collapsed=True
    ).add_to(m)

    return m


def coverage(label, value):
    value = float(value)

    st.markdown(f"**{label} — {value:.1f}%**")

    st.progress(
        max(0.0, min(value / 100, 1.0))
    )


def historical_actions(p):
    actions = list(p["inspection_priorities"])

    return list(dict.fromkeys(actions))


left, right = st.columns([3, 2])

with left:
    render_html("""
    <div class="brand">
        ROADSHIELD<span class="brand-dot">.</span>
    </div>
    <div class="brand-subtitle">
        ROAD SAFETY INTELLIGENCE
    </div>
    """)

with right:
    render_html("""
    <div class="location">
        NASR CITY &nbsp; / &nbsp; CAIRO, EGYPT
    </div>
    """)


dashboard, analytics, methodology = st.tabs([
    "01   Dashboard",
    "02   Risk Analytics",
    "03   Methodology"
])


with dashboard:

    render_html("""
    <div class="hero">
        <div class="eyebrow">
            Geospatial Intelligence / Urban Safety
        </div>

        <div class="hero-title">
            Safer roads.<br>
            <span class="hero-accent">
                Smarter decisions.
            </span>
        </div>

        <div class="hero-description">
            Transforming geospatial evidence and historical
            incident reports into actionable road safety
            inspection priorities.
        </div>

        <div class="hero-tag">
            MOSTAFA EL NAHAS CORRIDOR
        </div>
    </div>
    """)

    a, b, c, d = st.columns(4)

    a.metric(
        "Road segments",
        f"{len(df):02d}"
    )

    b.metric(
        "Reported crashes",
        int(df["historical_crashes"].sum())
    )

    c.metric(
        "Reported near misses",
        int(df["historical_near_misses"].sum())
    )

    d.metric(
        "Hybrid weighted coverage",
        f"{df['hybrid_coverage'].mean():.1f}%"
    )

    a, b = st.columns(2)
    a.metric("Recorded injuries", int(df["reported_injuries"].sum()))
    b.metric("Recorded fatalities", int(df["reported_fatalities"].sum()))
    st.caption("Recorded totals only; some severity records are incomplete.")

    st.divider()

    section(
        "01 / CORRIDOR INTELLIGENCE",
        "Understanding the road ahead."
    )

    st.caption(
        "Explore the corridor and compare individual road segments."
    )

    a, b = st.columns([3, 2])

    with a:
        mode = st.radio(
            "Map layer",
            [
                "Hybrid priority",
                "Historical incidents",
                "Geospatial risk"
            ],
            horizontal=True
        )

    with b:
        segments = df["segment_id"].tolist()

        rated = df[
            df["risk_class"].isin(
                ["High", "Medium", "Low"]
            )
        ]

        if rated.empty:
            default_segment = segments[0]
        else:
            default_segment = rated.sort_values(
                "risk_score",
                ascending=False
            ).iloc[0]["segment_id"]

        selected = st.selectbox(
            "Explore road segment",
            segments,
            index=segments.index(default_segment)
        )

    focus = st.checkbox(
        "Zoom to selected segment",
        value=False
    )

    p = df[df["segment_id"] == selected].iloc[0]

    left, right = st.columns([3, 2])

    with left:
        st_folium(
            make_map(selected, mode, focus),
            height=520,
            use_container_width=True,
            returned_objects=[],
            key=f"map_{selected}_{mode}_{focus}"
        )

        if mode == "Historical incidents":
            st.markdown(
                "🔴 Higher count · 🟠 Intermediate count "
                "· 🟢 Lower count"
            )

            st.caption(
                "Relative incident counts, not accident probabilities."
            )

        else:
            st.markdown(
                "🔴 High · 🟠 Medium · 🟢 Low · ⚪ Not rated"
            )

    with right:
        risk_class = p["risk_class"]

        color = COLORS.get(
            risk_class, "#849395"
        )

        st.subheader(selected)
        st.caption(p["name"])

        if risk_class == "Not rated":
            score = "—"
            rank = "Unavailable"
        else:
            score = f"{p['risk_score']:.2f}"

            rank = (
                f"#{int(p['risk_rank'])}"
                if pd.notna(p["risk_rank"])
                else "Unavailable"
            )

        render_html(f"""
            <div class="score-panel">
                <div class="small-label">
                    Hybrid priority score
                </div>

                <div class="score-number"
                     style="color:{color}">
                    {score}
                </div>

                <div style="color:{color};
                            font-size:16px;
                            margin-top:8px">
                    {risk_class} priority
                </div>

                <div style="color:#C0D0CC;
                            margin-top:12px;
                            font-size:13px">
                    Corridor rank: {rank}
                </div>
            </div>
            """)

        a, b = st.columns(2)

        a.metric(
            "Reported incidents",
            int(p["historical_incidents"])
        )

        b.metric(
            "Segment length",
            f"{p['segment_length_m']:.0f} m"
        )

        a, b = st.columns(2)
        a.metric("Recorded injuries", int(p["reported_injuries"]))
        b.metric("Recorded fatalities", int(p["reported_fatalities"]))
        st.caption(f"Injury records: {int(p['injury_records_available'])}/{int(p['historical_incidents'])}; fatality records: {int(p['fatality_records_available'])}/{int(p['historical_incidents'])}.")

        st.caption(
            "Reported incidents/km: n/a (segment under 100 m)"
            if p["incidents_per_km"] is None else
            f"Reported incidents/km: {p['incidents_per_km']:.2f}"
        )

        coverage(
            "Hybrid weighted coverage",
            p["hybrid_coverage"]
        )

        coverage(
            "Geospatial factor coverage",
            p["geospatial_coverage"]
        )

        st.caption(
            "Preliminary relative prioritization. "
            "Coverage is not model accuracy."
        )

    st.divider()

    section(
        "02 / SEGMENT EVIDENCE",
        "What shapes the priority?"
    )

    left, right = st.columns(2)

    with left:
        st.subheader("Geospatial risk factors")

        factors = {
            key.replace("_", " ").title(): value
            for key, value in p["factors"].items()
            if value is not None and pd.notna(value)
        }

        if factors:
            factor_df = pd.DataFrame({
                "Factor": list(factors.keys()),
                "Score": list(factors.values())
            }).sort_values("Score")

            fig = px.bar(
                factor_df,
                x="Score",
                y="Factor",
                orientation="h",
                color_discrete_sequence=[MINT],
                labels={
                    "Score": "Normalized factor level",
                    "Factor": ""
                }
            )

            fig.update_xaxes(range=[0, 1])

            show_chart(fig)

        else:
            st.info("No available geospatial factors.")

        st.caption(
            "Original geospatial engine factors. "
            "This is not the complete hybrid score breakdown."
        )

    with right:
        st.subheader("Historical incident breakdown")

        breakdown = pd.DataFrame({
            "Type": ["Crashes", "Near misses"],
            "Count": [
                p["historical_crashes"],
                p["historical_near_misses"]
            ]
        })

        fig = px.bar(
            breakdown,
            x="Type",
            y="Count",
            color="Type",
            text="Count",
            color_discrete_map={
                "Crashes": CORAL,
                "Near misses": AMBER
            }
        )

        fig.update_layout(showlegend=False)

        show_chart(fig)

    st.subheader("How the assessment score is formed")
    a, b, c, d = st.columns(4)
    a.metric("Geospatial score", f"{p['geospatial_score']:.2f}")
    b.metric("Historical score", f"{p['historical_score']:.2f}")
    c.metric("Frequency score", f"{p['frequency_score']:.2f}")
    d.metric("Severity score", f"{p['severity_score']:.2f}")
    gw = 0.6 * p["geospatial_coverage"] / 100
    hw = 0.4 * p["historical_coverage"] / 100
    if gw + hw > 0:
        contributions = pd.DataFrame({
            "Evidence": ["Geospatial", "Historical"],
            "Points": [p["geospatial_score"] * gw / (gw + hw),
                       p["historical_score"] * hw / (gw + hw)]
        })
        fig = px.bar(contributions, x="Points", y="Evidence", orientation="h",
                     color_discrete_sequence=[MINT], text_auto=".2f")
        fig.update_xaxes(range=[0, 100])
        show_chart(fig, height=230)
        st.caption("Score contributions use coverage-adjusted weights; nominal weights are 60% geospatial and 40% historical.")
    st.write("**Reported contributing factors:**", p.get("dominant_reported_factors", "Unavailable"))

    st.divider()

    section(
        "03 / PREVENTIVE ACTION",
        "From evidence to intervention."
    )

    left, right = st.columns(2)

    with left:
        st.subheader("Surrounding urban activity")

        activity = pd.DataFrame({
            "Feature": [
                "Buildings",
                "Shops",
                "Schools",
                "Healthcare facilities",
                "Offices",
                "Amenities"
            ],
            "Mapped count": [
                p["nearby_buildings"],
                p["nearby_shops"],
                p["nearby_schools"],
                p["nearby_healthcare"],
                p["nearby_offices"],
                p["nearby_amenities"]
            ]
        })

        fig = px.bar(
            activity.sort_values("Mapped count"),
            x="Mapped count",
            y="Feature",
            orientation="h",
            color_discrete_sequence=[MINT]
        )

        show_chart(fig, height=350)

        st.caption(
            "Mapped features within 100 m of the segment. "
            "OSM coverage may be incomplete."
        )

    with right:
        st.subheader("Safety inspection priorities")

        actions = historical_actions(p)

        if actions:
            groups = {"Historical evidence and severity": [], "Infrastructure verification": [], "Local access and traffic management": []}
            for action in actions:
                if action in [x.strip() for x in str(p.get("historical_recommendations", "")).split("|")] or any(x in action.lower() for x in ["reported", "injury-related", "conflict points"]):
                    groups["Historical evidence and severity"].append(action)
                elif any(x in action.lower() for x in ["lighting", "sidewalk", "verify posted"]):
                    groups["Infrastructure verification"].append(action)
                else:
                    groups["Local access and traffic management"].append(action)
            for heading, items in groups.items():
                if items:
                    st.markdown(f"**{heading}**")
                    for action in items:
                        st.markdown(f"- {action}")
        else:
            st.info("Further data collection required.")

        st.caption(
            "Evidence-informed inspection suggestions, "
            "not confirmed infrastructure defects."
        )

        recommendations = p.get("recommendations", [])

        if (
            p["geospatial_class"] != "Not rated"
            and isinstance(recommendations, list)
            and recommendations
        ):
            st.subheader("Geospatial recommendations")

            for recommendation in recommendations:
                st.write(f"• {recommendation}")


with analytics:

    section(
        "01 / RISK ANALYTICS",
        "Prioritizing the corridor."
    )

    st.caption(
        "Compare hybrid priorities, historical incidents "
        "and weighted factor availability."
    )

    rated = df[
        df["risk_class"].isin(
            ["High", "Medium", "Low"]
        )
    ].copy()

    a, b, c, d = st.columns(4)

    a.metric(
        "High priority",
        int((df["risk_class"] == "High").sum())
    )

    b.metric(
        "Medium priority",
        int((df["risk_class"] == "Medium").sum())
    )

    c.metric(
        "Low priority",
        int((df["risk_class"] == "Low").sum())
    )

    d.metric(
        "Not rated",
        int((df["risk_class"] == "Not rated").sum())
    )

    st.divider()

    left, right = st.columns([3, 2])

    with left:
        st.subheader("Hybrid priority ranking")

        if not rated.empty:
            fig = px.bar(
                rated.sort_values("risk_score"),
                x="risk_score",
                y="segment_id",
                color="risk_class",
                orientation="h",
                text="risk_score",
                color_discrete_map=COLORS,
                labels={
                    "risk_score": "Hybrid score / 100",
                    "segment_id": "Road segment",
                    "risk_class": "Priority"
                }
            )

            fig.update_traces(
                texttemplate="%{text:.1f}"
            )

            fig.update_xaxes(range=[0, 100])

            show_chart(fig, height=400)

        else:
            st.info("No classified segments.")

    with right:
        st.subheader("Priority distribution")

        distribution = (
            df["risk_class"]
            .value_counts()
            .rename_axis("Priority")
            .reset_index(name="Segments")
        )

        fig = px.pie(
            distribution,
            names="Priority",
            values="Segments",
            hole=0.72,
            color="Priority",
            color_discrete_map=COLORS
        )

        fig.update_traces(
            textinfo="value+percent"
        )

        show_chart(fig, height=400)

    st.divider()

    section(
        "02 / HISTORICAL EVIDENCE",
        "Understanding reported incidents."
    )

    highest = df.loc[
        df["historical_incidents"].idxmax()
    ]

    densest = df.loc[
        df["incidents_per_km"].idxmax()
    ]

    a, b, c = st.columns(3)

    a.metric(
        "Total reported incidents",
        int(df["historical_incidents"].sum())
    )

    b.metric(
        "Highest incident count",
        highest["segment_id"],
        f"{highest['historical_incidents']} reports",
        delta_color="off"
    )

    c.metric(
        "Highest incidents/km",
        densest["segment_id"],
        f"{densest['incidents_per_km']:.2f}/km",
        delta_color="off"
    )

    left, right = st.columns(2)

    with left:
        st.subheader("Incident distribution")

        fig = px.bar(
            df,
            x="segment_id",
            y=[
                "historical_crashes",
                "historical_near_misses"
            ],
            labels={
                "segment_id": "Road segment",
                "value": "Reported incidents",
                "variable": "Incident type"
            },
            color_discrete_sequence=[
                CORAL, AMBER
            ]
        )

        show_chart(fig, height=350)

    with right:
        st.subheader("Incident concentration")

        fig = px.bar(
            df.sort_values("incidents_per_km"),
            x="incidents_per_km",
            y="segment_id",
            orientation="h",
            labels={
                "incidents_per_km": "Reported incidents/km",
                "segment_id": "Road segment"
            },
            color_discrete_sequence=[MINT]
        )

        show_chart(fig, height=350)

    st.subheader("Recorded incident severity")
    a, b = st.columns(2)
    a.metric("Recorded injuries", int(df["reported_injuries"].sum()))
    b.metric("Recorded fatalities", int(df["reported_fatalities"].sum()))
    fig = px.bar(df, x="segment_id", y=["reported_injuries", "reported_fatalities"],
                 barmode="group", color_discrete_sequence=[AMBER, CORAL],
                 labels={"segment_id": "Segment", "value": "Recorded people", "variable": "Severity"})
    show_chart(fig)
    st.caption("Recorded counts may understate severity where records are incomplete.")

    st.info(
        "Short segments can have disproportionately high "
        "incidents/km. This indicator does not account "
        "for traffic volume or observation duration."
    )

    st.divider()

    section(
        "03 / DATA TRANSPARENCY",
        "Confidence starts with evidence."
    )

    a, b = st.columns(2)

    a.metric(
        "Average geospatial coverage",
        f"{df['geospatial_coverage'].mean():.1f}%"
    )

    b.metric(
        "Average hybrid coverage",
        f"{df['hybrid_coverage'].mean():.1f}%"
    )

    coverage_df = df[[
        "segment_id",
        "geospatial_coverage",
        "hybrid_coverage"
    ]].rename(columns={
        "geospatial_coverage": "Geospatial",
        "hybrid_coverage": "Hybrid"
    })

    fig = px.bar(
        coverage_df,
        x="segment_id",
        y=["Geospatial", "Hybrid"],
        barmode="group",
        color_discrete_sequence=[
            "#527C80", MINT
        ],
        labels={
            "segment_id": "Road segment",
            "value": "Weighted coverage (%)",
            "variable": "Model"
        }
    )

    fig.update_yaxes(range=[0, 100])

    show_chart(fig, height=350)

    st.caption(
        "The models use different factor sets and weights. "
        "Higher hybrid coverage does not mean missing "
        "infrastructure attributes have been recovered."
    )

    st.divider()

    section(
        "04 / DECISION SUPPORT",
        "Corridor inspection priorities."
    )

    table = df.sort_values(
        "risk_rank",
        na_position="last"
    )[
        [
            "risk_rank",
            "segment_id",
            "risk_score",
            "risk_class",
            "historical_crashes",
            "historical_near_misses",
            "historical_incidents",
            "reported_injuries",
            "reported_fatalities",
            "incidents_per_km",
            "geospatial_coverage",
            "hybrid_coverage"
        ]
    ].copy()

    table.loc[
        table["risk_class"] == "Not rated",
        "risk_score"
    ] = None

    table = table.rename(columns={
        "risk_rank": "Rank",
        "segment_id": "Segment",
        "risk_score": "Hybrid score",
        "risk_class": "Priority",
        "historical_crashes": "Crashes",
        "historical_near_misses": "Near misses",
        "historical_incidents": "Total incidents",
        "reported_injuries": "Recorded injuries",
        "reported_fatalities": "Recorded fatalities",
        "incidents_per_km": "Incidents/km",
        "geospatial_coverage": "GIS coverage (%)",
        "hybrid_coverage": "Hybrid coverage (%)"
    })

    st.dataframe(
        table,
        hide_index=True,
        width="stretch"
    )

    st.download_button(
        "Download corridor safety analysis",
        table.to_csv(index=False),
        file_name="roadshield_safety_analysis.csv",
        mime="text/csv"
    )


with methodology:

    render_html("""
    <div class="hero">
        <div class="eyebrow">
            The science behind ROADSHIELD
        </div>

        <div class="hero-title">
            Evidence first.<br>
            <span class="hero-accent">
                Prevention always.
            </span>
        </div>

        <div class="hero-description">
            A transparent approach to identifying potentially
            hazardous road segments through geospatial
            analysis and historical incident evidence.
        </div>
    </div>
    """)

    section(
        "01 / OUR PURPOSE",
        "A proactive approach to road safety."
    )

    st.write(
        "ROADSHIELD is a geospatial decision support "
        "prototype designed to assist urban planners, "
        "transportation engineers and road safety authorities "
        "in prioritizing preventive safety inspections."
    )

    st.divider()

    section(
        "02 / METHODOLOGY",
        "From raw data to decisions."
    )

    steps = [
        (
            "01",
            "Road network extraction",
            "Extract road segment geometries and available "
            "infrastructure attributes from GIS and OSM data."
        ),
        (
            "02",
            "Spatial analysis",
            "Calculate mapped junction density and analyze "
            "surrounding urban activity within 100 m."
        ),
        (
            "03",
            "Population exposure",
            "Estimate surrounding population density "
            "using WorldPop 2024 raster data."
        ),
        (
            "04",
            "Historical incident matching",
            "Associate reported crashes and near misses "
            "with the nearest road segment within 50 m."
        ),
        (
            "05",
            "Hybrid priority",
            "Combine available geospatial factors with length-adjusted historical frequency and recorded severity using coverage-adjusted weights."
        ),
        (
            "06",
            "Preventive inspection",
            "Present ranked segments, available evidence, "
            "coverage indicators and inspection suggestions."
        )
    ]

    for number, heading, description in steps:
        a, b = st.columns([1, 8])

        with a:
            render_html(f"""
                <div style="font-size:32px;
                            color:#A8DCC6">
                    {number}
                </div>
                """)

        with b:
            st.subheader(heading)
            st.write(description)

        st.divider()

    st.subheader("Assessment formula")
    st.markdown("""
    - Historical frequency: (2 × crashes + near misses) divided by effective segment length.
    - Historical severity: (injuries + 5 × fatalities) divided by effective segment length.
    - Effective length is at least 0.25 km to limit short-segment amplification.
    - Each historical indicator is normalized to its maximum across the study segments, on a 0–100 scale.
    - Historical score combines frequency (60%) and severity (40%), adjusted for record availability. Severity availability weights injury and fatality record fractions 1:5.
    - Final assessment combines geospatial (60%) and historical (40%) scores, adjusted for their respective coverage.
    - Priority thresholds: Low below 34; Medium 34 to below 67; High 67 and above. Coverage below 40% is not rated.
    """)
    st.latex(r"S=\frac{0.6c_gG+0.4c_hH}{0.6c_g+0.4c_h}")
    st.caption("G and H are component scores out of 100; coverage fractions are c_g and c_h. All weights, thresholds and length floor are prototype assumptions, not calibrated parameters.")
    st.divider()

    section(
        "03 / DATA SOURCES",
        "Built on geospatial evidence."
    )

    a, b = st.columns(2)

    with a:
        st.subheader("OpenStreetMap")

        st.write(
            "Road networks, junctions, buildings and "
            "surrounding urban features."
        )

        st.markdown(
            "[OpenStreetMap](https://www.openstreetmap.org/)"
        )

        st.subheader("WorldPop")

        st.write(
            "2024 gridded population estimates used "
            "to estimate residential population density."
        )

        st.markdown(
            "[WorldPop](https://www.worldpop.org/)"
        )

    with b:
        st.subheader("Historical research dataset")

        st.write(
            "Historical crash and near-miss records provided by Dr. Mahmoud Farrag, Department of Civil Engineering, Faculty of Engineering, Ain Shams University. Records are spatially matched to the selected segments and used for frequency, severity and reported contributing-factor assessment."
        )

        st.subheader("GIS road geometries")

        st.write(
            "Seven selected road segments in the "
            "Mostafa El Nahas study area."
        )

    st.divider()

    section(
        "04 / SCIENTIFIC TRANSPARENCY",
        "Understanding the limitations."
    )

    st.markdown("""
    - Hybrid scores are preliminary relative priority
      indicators, not accident probabilities.

    - Hybrid model weights and classification thresholds
      require further calibration and independent validation.

    - Historical incidents are inputs to the hybrid model,
      so agreement with the same incidents is not independent
      validation.

    - Missing geospatial attributes are not treated as zero.

    - Hybrid coverage represents weighted input availability,
      not prediction accuracy or complete infrastructure data.

    - Population density is an exposure proxy, not a direct
      measurement of pedestrian activity or traffic volume.

    - Historical incident matching may be uncertain near
      parallel roads, junctions and bridges.

    - Reported incidents may not represent all incidents.

    - Inspection priorities require field verification.
    """)

    st.divider()

    section(
        "05 / INTENDED USERS",
        "Designed for better decisions."
    )

    st.write(
        "Urban planners · Transportation engineers · "
        "Road safety authorities · GIS analysts"
    )


render_html("""
<div class="footer">
    ROADSHIELD. &nbsp; / &nbsp;
    GEOSPATIAL HACKATHON PROTOTYPE
    &nbsp; / &nbsp; HISTORICAL DATA: DR. MAHMOUD FARRAG, AIN SHAMS UNIVERSITY
    &nbsp; / &nbsp; CAIRO, EGYPT
</div>
""")