import streamlit as st, folium, plotly.express as px
from streamlit_folium import st_folium
from core.loader import load_data
from core.config import COLORS, FACTORS, BRAND

st.set_page_config(page_title="ROADSHIELD", layout="wide", page_icon="🛡️")
st.markdown(f"<style>h1,h2,h3{{color:{BRAND}}}</style>", unsafe_allow_html=True)

@st.cache_data
def get_data():
    return load_data()
gj, df = get_data()

page = st.sidebar.radio("Navigate", ["Dashboard", "Risk Overview", "About"])

if page == "Dashboard":
    st.title("ROADSHIELD")
    c = st.columns(4)
    c[0].metric("Segments", len(df))
    for col, cls in zip(c[1:], ["High", "Medium", "Low"]):
        col.metric(f"{cls} risk", int((df.risk_class == cls).sum()))

    left, right = st.columns([3, 2])
    with left:
        m = folium.Map(location=[30.03, 31.47], zoom_start=13, tiles="CartoDB dark_matter")
        folium.GeoJson(
            gj,
            style_function=lambda f: {"color": COLORS[f["properties"]["risk_class"]], "weight": 5},
            tooltip=folium.GeoJsonTooltip(fields=["segment_id", "risk_score", "risk_class"]),
        ).add_to(m)
        out = st_folium(m, height=550, use_container_width=True,
                        returned_objects=["last_active_drawing"])
    with right:
        sel = (out or {}).get("last_active_drawing")
        if not sel:
            st.info("Click a road segment on the map.")
        else:
            p = sel["properties"]
            st.subheader(f"{p['name']} ({p['segment_id']})")
            st.metric("Risk score", p["risk_score"], p["risk_class"])
            fdf = {FACTORS[k]: v for k, v in p["factors"].items()}
            st.plotly_chart(px.bar(x=list(fdf.values()), y=list(fdf.keys()), orientation="h",
                                   labels={"x": "Factor level (0-1)", "y": ""}),
                            use_container_width=True)
            st.markdown("**Recommended interventions**")
            for r in p["recommendations"]:
                st.write(f"- {r}")

elif page == "Risk Overview":
    st.title("Risk Overview")
    st.plotly_chart(px.histogram(df, x="risk_class", color="risk_class",
                                 color_discrete_map=COLORS))
    st.dataframe(df.sort_values("risk_score", ascending=False)
                   [["segment_id", "name", "risk_score", "risk_class"]].head(10))
else:
    st.title("About ROADSHIELD")
    st.write("Relative road-risk scores, not accident probabilities. See methodology and limitations.")