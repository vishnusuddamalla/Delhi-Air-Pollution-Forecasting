
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import streamlit.components.v1 as components
import base64
import mimetypes
import json

from pathlib import Path
from html import escape


# =====================================================
# PROJECT DIRECTORIES
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "data"
MODEL_DIR = PROJECT_DIR / "models"
REPORT_DIR = PROJECT_DIR / "reports"
MAP_DIR = PROJECT_DIR / "maps"
VIS_DIR = PROJECT_DIR / "visualizations"
ASSET_DIR = PROJECT_DIR / "app" / "assets"


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Delhi Air Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# IMAGE UTILITIES
# =====================================================

def find_image(name):
    for extension in [".png", ".jpg", ".jpeg", ".webp"]:
        path = ASSET_DIR / f"{name}{extension}"

        if path.exists():
            return path

    return None


@st.cache_data
def image_uri(path):
    mime = mimetypes.guess_type(str(path))[0] or "image/png"

    encoded = base64.b64encode(
        Path(path).read_bytes()
    ).decode()

    return f"data:{mime};base64,{encoded}"


# =====================================================
# DASHBOARD STYLING
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;600;700;800&family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600;700&display=swap');

.stApp {
    background: radial-gradient(
        circle at top right, #153e46 0%, transparent 45%
    ), linear-gradient(135deg, #06151e, #0b202a, #071820);
    color: #e0f2f1;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #e0f2f1 !important;
}

p {
    color: #c5dedd;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102e36, #081820);
    border-right: 1px solid #24504f;
}

[data-testid="stSidebar"] label {
    color: #d5eeeb !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 9px;
    border-radius: 8px;
    transition: 0.25s;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #17443f;
}

.sidebar-brand {
    font-family: 'Orbitron', sans-serif;
    font-size: 23px;
    font-weight: 800;
    color: #5eead4;
    letter-spacing: 1px;
}

.sidebar-subtitle {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 11px;
    letter-spacing: 2px;
    color: #94bcb9;
    margin-top: 8px;
    margin-bottom: 20px;
}

.hero {
    background-size: cover;
    background-position: center;
    border: 1px solid #2d6865;
    border-radius: 22px;
    padding: 42px;
    min-height: 310px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 12px 40px #00000055;
    margin-bottom: 25px;
}

.hero.compact {
    min-height: 210px;
    padding: 30px;
}

.hero-tag {
    font-family: 'Orbitron', sans-serif;
    font-size: 11px;
    letter-spacing: 3px;
    color: #5eead4;
    margin-bottom: 15px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(28px, 4vw, 46px);
    font-weight: 700;
    line-height: 1.2;
    color: #ffffff;
    max-width: 850px;
}

.hero-subtitle {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 23px;
    font-weight: 600;
    color: #5eead4;
    margin-top: 12px;
}

.hero-description {
    font-size: 14px;
    color: #d0e6e4;
    max-width: 650px;
    line-height: 1.8;
    margin-top: 15px;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #14343e, #0c222d);
    border: 1px solid #24504f;
    border-top: 3px solid #2dd4bf;
    border-radius: 15px;
    padding: 20px;
    transition: 0.3s;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    box-shadow: 0 8px 25px #14b8a622;
}

[data-testid="stMetricValue"] {
    font-family: 'Orbitron', sans-serif;
    color: #5eead4;
    font-size: clamp(19px, 2.1vw, 30px);
}

[data-testid="stMetricLabel"] {
    color: #b8d6d3;
}

.nav-card {
    background: linear-gradient(145deg, #12343c, #0a222c);
    border: 1px solid #285653;
    border-radius: 16px;
    overflow: hidden;
    min-height: 275px;
    transition: 0.3s;
}

.nav-card:hover {
    transform: translateY(-5px);
    border-color: #5eead4;
    box-shadow: 0 8px 30px #14b8a633;
}

.nav-image {
    width: 100%;
    height: 165px;
    object-fit: cover;
    display: block;
}

.nav-content {
    padding: 16px;
}

.nav-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 19px;
    font-weight: 700;
    color: #5eead4;
    margin-bottom: 8px;
}

.nav-description {
    font-size: 13px;
    color: #b8d6d3;
    line-height: 1.6;
}

.section-heading {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 24px;
    font-weight: 700;
    border-left: 4px solid #2dd4bf;
    padding-left: 12px;
    margin: 28px 0 20px;
    color: #e0f2f1;
}

.source-card {
    background: #102e36;
    border: 1px solid #285653;
    border-radius: 14px;
    padding: 20px;
    min-height: 145px;
}

.source-title {
    font-family: 'Orbitron', sans-serif;
    font-size: 19px;
    color: #5eead4;
    margin-bottom: 10px;
}

.source-description {
    font-size: 13px;
    color: #b8d6d3;
    line-height: 1.7;
}

.stButton > button {
    background: linear-gradient(90deg, #0f766e, #115e59);
    color: white;
    border: 1px solid #2dd4bf;
    border-radius: 10px;
    font-weight: 600;
    transition: 0.3s;
}

.stButton > button:hover {
    background: #0d9488;
    color: white;
    box-shadow: 0 4px 20px #14b8a644;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.dashboard-footer {
    text-align: center;
    font-family: 'Orbitron', sans-serif;
    font-size: 10px;
    letter-spacing: 1px;
    color: #7ba6a3;
    border-top: 1px solid #285653;
    padding: 25px 0;
    margin-top: 40px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# REUSABLE DASHBOARD COMPONENTS
# =====================================================

def hero_banner(
    image,
    title,
    subtitle="",
    description="",
    compact=False
):

    path = find_image(image)

    background = "linear-gradient(135deg, #102f39, #124b4b)"

    if path:
        background = (
            "linear-gradient(90deg, "
            "rgba(3,18,25,0.96), "
            "rgba(3,18,25,0.70), "
            "rgba(3,18,25,0.15)), "
            f"url('{image_uri(str(path))}')"
        )

    css_class = "hero compact" if compact else "hero"

    st.markdown(f"""
    <div class="{css_class}" style="background-image:{background}">
        <div class="hero-tag">
            DELHI AIR INTELLIGENCE
        </div>
        <div class="hero-title">{escape(title)}</div>
        <div class="hero-subtitle">{escape(subtitle)}</div>
        <div class="hero-description">
            {escape(description)}
        </div>
    </div>
    """, unsafe_allow_html=True)


def section_heading(title):
    st.markdown(
        f'<div class="section-heading">{escape(title)}</div>',
        unsafe_allow_html=True
    )



# =====================================================
# BROWSER-BASED VOICE ASSISTANT
# =====================================================

def voice_summary(message, listen_label="Listen to summary"):
    # JSON encoding prevents station names or other data from becoming HTML or JS.
    speech_text = json.dumps(str(message), ensure_ascii=True).replace("<", "\\u003c")
    html = """
    <style>
        body { margin: 0; font: 14px "Segoe UI", Arial, sans-serif; color: #c4e5e3; }
        .voice-panel {
            display: flex; align-items: center; flex-wrap: wrap;
            gap: 10px; padding: 12px 14px;
            background: #102b36; border: 1px solid #27595d;
            border-radius: 12px;
        }
        .voice-title { font-weight: 650; color: #88f0dc; margin-right: 6px; }
        button { border-radius: 8px; padding: 9px 15px; cursor: pointer;
            font: inherit; font-weight: 600; white-space: nowrap; }
        #listen { background: #147d73; color: #fff; border: 1px solid #2dd4bf; }
        #stop { background: #173841; color: #d5e9e9; border: 1px solid #4d7279; }
        button:focus-visible { outline: 2px solid #a7f3d0; outline-offset: 3px; }
        button:disabled { opacity: .55; cursor: default; }
        #status { flex: 1 1 220px; font-size: 12px; color: #b5d3d5; }
    </style>
    <div class="voice-panel">
        <span class="voice-title">Voice Assistant</span>
        <button type="button" id="listen">🔊 __LISTEN_LABEL__</button>
        <button type="button" id="stop" disabled>■ Stop</button>
        <span id="status" role="status" aria-live="polite">Hear the current results in English.</span>
    </div>
    <script>
      const message = __SPEECH_TEXT__;
      const listen = document.getElementById("listen");
      const stop = document.getElementById("stop");
      const status = document.getElementById("status");
      const supported = "speechSynthesis" in window &&
                        "SpeechSynthesisUtterance" in window;
      let active = null;

      function finish(text) {
          active = null;
          stop.disabled = true;
          status.textContent = text;
      }

      function stopVoice() {
          const wasActive = active !== null;
          active = null;
          if (supported && wasActive) window.speechSynthesis.cancel();
          finish("Playback stopped.");
      }

      if (!supported) {
          listen.disabled = true;
          status.textContent = "Voice playback is unavailable in this browser.";
      } else {
          listen.addEventListener("click", () => {
              stopVoice();
              const utterance = new SpeechSynthesisUtterance(message);
              utterance.lang = "en-IN";
              utterance.rate = 0.9;
              utterance.pitch = 1;
              utterance.volume = 1;
              const voices = window.speechSynthesis.getVoices();
              const voice = voices.find(v => v.lang.toLowerCase() === "en-in")
                         || voices.find(v => v.lang.toLowerCase().startsWith("en"));
              if (voice) {
                  utterance.voice = voice;
                  utterance.lang = voice.lang;
              }
              active = utterance;
              stop.disabled = false;
              status.textContent = "Playing voice summary...";
              utterance.onend = () => {
                  if (active === utterance) finish("Playback complete.");
              };
              utterance.onerror = () => {
                  if (active === utterance) finish("Voice playback failed. Check your browser voice support.");
              };
              try {
                  window.speechSynthesis.speak(utterance);
              } catch (error) {
                  finish("Voice playback failed. Check your browser voice support.");
              }
          });
          stop.addEventListener("click", stopVoice);
          window.addEventListener("pagehide", stopVoice);
      }
    </script>
    """
    html = html.replace("__LISTEN_LABEL__", escape(listen_label))
    html = html.replace("__SPEECH_TEXT__", speech_text)
    components.html(html, height=100, scrolling=False)


def navigate(page):
    st.session_state.navigation = page


def navigation_card(image, title, description, page):

    path = find_image(image)

    image_html = ""

    if path:
        image_html = (
            f'<img class="nav-image" '
            f'src="{image_uri(str(path))}">'
        )

    st.markdown(f"""
    <div class="nav-card">
        {image_html}
        <div class="nav-content">
            <div class="nav-title">{escape(title)}</div>
            <div class="nav-description">
                {escape(description)}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.button(
        f"Explore {title} →",
        key=f"nav_{image}",
        use_container_width=True,
        on_click=navigate,
        args=(page,)
    )


def source_card(title, description):

    st.markdown(f"""
    <div class="source-card">
        <div class="source-title">{escape(title)}</div>
        <div class="source-description">
            {escape(description)}
        </div>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# HISTORICAL DATA LOADING
# =====================================================

@st.cache_data
def load_historical_data():

    file_path = (
        DATA_DIR / "processed" / "delhi_pm25_cleaned.csv"
    )

    df = pd.read_csv(
        file_path,
        parse_dates=["collected_at"]
    )

    season_mapping = {
        12: "Winter",
        1: "Winter",
        2: "Winter",
        3: "Summer",
        4: "Summer",
        5: "Summer",
        6: "Summer",
        7: "Monsoon",
        8: "Monsoon",
        9: "Monsoon",
        10: "Post-Monsoon",
        11: "Post-Monsoon"
    }

    df["season"] = df["month"].map(season_mapping)

    return df


# =====================================================
# PLOTLY CHART STYLING
# =====================================================

def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter, sans-serif",
            color="#d5eeeb"
        ),
        title_font_size=20,
        hoverlabel=dict(bgcolor="#12343c"),
        margin=dict(l=20, r=20, t=60, b=20)
    )

    fig.update_xaxes(gridcolor="#23434b")
    fig.update_yaxes(gridcolor="#23434b")

    return fig


# =====================================================
# HOURLY PREDICTION RESOURCES
# =====================================================

@st.cache_data
def load_hourly_test():
    df = pd.read_parquet(DATA_DIR / "processed" / "ml_ready" / "test.parquet")
    for column in ["collected_at", "target_time"]:
        df[column] = pd.to_datetime(df[column])
    return df


@st.cache_resource
def load_hourly_model():
    return joblib.load(MODEL_DIR / "best_next_hour_model.joblib")


# =====================================================
# SHARED DATA AND REPORT HELPERS FOR PAGES 4–7
# =====================================================

@st.cache_data
def read_dashboard_csv(path, modified_ns):
    # The modification time invalidates cached data when a file changes.
    return pd.read_csv(path)


def dashboard_csv(path, required=()):
    if not path.is_file():
        raise FileNotFoundError(str(path.relative_to(PROJECT_DIR)))
    frame = read_dashboard_csv(str(path), path.stat().st_mtime_ns)
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
    if frame.empty:
        raise ValueError(f"{path.name} is empty.")
    return frame


def report_csv(filename, required=()):
    try:
        return dashboard_csv(REPORT_DIR / filename, required)
    except Exception as error:
        st.warning(f"Report unavailable ({filename}): {error}")
        return None


def csv_download(frame, filename, label, key):
    st.download_button(
        label, frame.to_csv(index=False).encode("utf-8"),
        file_name=filename, mime="text/csv",
        key=key, use_container_width=True
    )


def report_table(frame):
    st.dataframe(frame.round(4), hide_index=True, use_container_width=True)


def report_model_chart(frame, title, key):
    if frame is not None:
        ordered = frame.sort_values("MAE", ascending=False)
        fig = px.bar(
            ordered, x="MAE", y="Model", orientation="h",
            color="MAE", color_continuous_scale=["#2dd4bf", "#f59e0b"],
            labels={"MAE": "MAE (µg/m³)", "Model": "Model"},
            title=title, text_auto=".2f"
        )
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_chart(fig), key=key, use_container_width=True)
        report_table(frame)


def read_forecasts():
    cols = [
        "station_id", "station_name", "date", "Predicted_PM25",
        "Lower_Estimate", "Upper_Estimate", "RF_Prediction",
        "Seasonal_Prediction"
    ]
    frame = dashboard_csv(DATA_DIR / "forecasts" / "delhi_pm25_forecast_2027.csv", cols).copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="raise")
    frame["month"] = frame["date"].dt.month
    numeric = cols[3:]
    for col in numeric:
        frame[col] = pd.to_numeric(frame[col], errors="raise")
    if (len(frame) != 120 or frame["station_id"].nunique() != 10
        or frame["station_name"].isna().any()
        or frame["station_name"].nunique() != 10
        or frame["station_id"].isna().any()
        or not frame["date"].dt.year.eq(2027).all()
        or not frame["date"].dt.day.eq(1).all()
        or frame.duplicated(["station_id", "month"]).any()
        or not frame.groupby("station_id")["month"].nunique().eq(12).all()
        or not frame.groupby("station_id")["station_name"].nunique().eq(1).all()
        or not np.isfinite(frame[numeric].to_numpy()).all()
        or (frame[numeric] < 0).any().any()
        or not frame["Lower_Estimate"].le(frame["Predicted_PM25"]).all()
        or not frame["Upper_Estimate"].ge(frame["Predicted_PM25"]).all()):
        raise ValueError("Forecast file does not meet the verified 120-record structure or range checks.")
    return frame.sort_values(["station_name", "date"])


MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


@st.cache_data
def station_label_lookup():
    path = DATA_DIR / "processed" / "station_metadata.csv"
    data = pd.read_csv(path, usecols=["station_id", "station_name"])
    return data.drop_duplicates("station_id").set_index("station_id")["station_name"].to_dict()


def report_csv_names():
    try:
        return station_label_lookup()
    except Exception:
        st.caption("Station name metadata unavailable; showing station IDs.")
        return {}


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

pages = [
    "Home",
    "Historical Analysis",
    "Hourly Prediction",
    "2027 Forecast",
    "Hotspot Detection",
    "Model Performance",
    "About Project"
]

if "navigation" not in st.session_state:
    st.session_state.navigation = "Home"


with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">🌍 DELHI AIR</div>
    <div class="sidebar-subtitle">
        ENVIRONMENTAL INTELLIGENCE
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "NAVIGATION",
        pages,
        key="navigation"
    )

    st.divider()

    st.markdown("### Project Information")
    st.markdown("📍 Delhi, India")
    st.markdown("📅 Historical Data: 2017–2026")
    st.markdown("🔮 Forecast Year: 2027")
    st.markdown("🤖 Machine Learning")

    st.divider()

    st.caption("AI-Powered Environmental Analytics")


# =====================================================
# PAGE 1 — HOME
# =====================================================

if page == "Home":

    hero_banner(
        "home_banner",
        "AI-Based Air Pollution Forecasting",
        "Pollution Hotspot Detection System – Delhi",
        "An intelligent environmental analytics platform "
        "combining historical pollution data, machine learning, "
        "future forecasting and geospatial intelligence."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("PM2.5 Observations", "708,075")
    c2.metric("Monitoring Stations", "10")
    c3.metric("Historical Period", "2017–26")
    c4.metric("Forecast Year", "2027")

    section_heading("Explore Environmental Intelligence")

    cards = [
        (
            "historical",
            "Historical Analysis",
            "Explore pollution trends, seasonal patterns "
            "and monitoring station statistics.",
            "Historical Analysis"
        ),
        (
            "prediction",
            "Hourly Prediction",
            "Estimate next-hour PM2.5 concentrations "
            "using trained machine learning models.",
            "Hourly Prediction"
        ),
        (
            "forecast",
            "2027 Forecast",
            "Explore projected monthly pollution levels "
            "and indicative uncertainty ranges.",
            "2027 Forecast"
        ),
        (
            "hotspot",
            "Hotspot Detection",
            "Identify relatively high-pollution stations "
            "using clustering and interactive maps.",
            "Hotspot Detection"
        ),
        (
            "performance",
            "Model Performance",
            "Compare machine learning models, baselines "
            "and chronological evaluation results.",
            "Model Performance"
        ),
        (
            "about",
            "About Project",
            "Discover project objectives, methodology, "
            "data sources and technology stack.",
            "About Project"
        )
    ]

    for start in range(0, len(cards), 3):

        cols = st.columns(3)

        for col, card in zip(cols, cards[start:start + 3]):

            with col:
                navigation_card(*card)

    section_heading("Verified Data Sources")

    s1, s2, s3 = st.columns(3)

    with s1:
        source_card(
            "CPCB",
            "Central Pollution Control Board — "
            "reference data for cross-verification."
        )

    with s2:
        source_card(
            "XKDR",
            "Primary historical air quality dataset "
            "used for machine learning."
        )

    with s3:
        source_card(
            "OpenCity",
            "Independent data source used "
            "for historical cross-verification."
        )

    st.info(
        "The 2027 forecasts are model-based projections, "
        "not guaranteed future pollution measurements. "
        "Dashboard artwork is AI-generated and illustrative."
    )


# =====================================================
# PAGE 2 — HISTORICAL ANALYSIS
# =====================================================

elif page == "Historical Analysis":

    hero_banner(
        "historical",
        "Historical Pollution Analysis",
        "Understanding Delhi's Air Quality",
        "Explore historical PM2.5 patterns across "
        "10 monitoring stations from 2017 to 2026.",
        compact=True
    )

    # Load dataset
    try:
        df = load_historical_data()

    except Exception as error:
        st.error(f"Unable to load historical dataset: {error}")
        st.stop()

    # -------------------------------------------------
    # INTERACTIVE FILTERS
    # -------------------------------------------------

    section_heading("Interactive Data Filters")

    f1, f2 = st.columns(2)

    station_options = sorted(
        df["station_name"].dropna().unique().tolist()
    )

    min_year = int(df["year"].min())
    max_year = int(df["year"].max())

    with f1:

        stations = st.multiselect(
            "Select Monitoring Stations",
            options=station_options,
            default=station_options
        )

    with f2:

        years = st.slider(
            "Select Year Range",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year)
        )

    filtered = df[
        (df["station_name"].isin(stations)) &
        (df["year"].between(years[0], years[1]))
    ].copy()

    if filtered.empty:
        st.warning(
            "No records available for the selected filters. "
            "Please select at least one monitoring station."
        )
        st.stop()

    # -------------------------------------------------
    # DYNAMIC KPI CARDS
    # -------------------------------------------------

    section_heading("Pollution Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "PM2.5 Observations",
        f"{len(filtered):,}"
    )

    k2.metric(
        "Average PM2.5 (µg/m³)",
        f"{filtered['value'].mean():.2f}"
    )

    k3.metric(
        "Maximum PM2.5 (µg/m³)",
        f"{filtered['value'].max():.2f}"
    )

    k4.metric(
        "Monitoring Stations",
        filtered["station_id"].nunique()
    )

    # -------------------------------------------------
    # ANNUAL POLLUTION TREND
    # -------------------------------------------------

    section_heading("Annual Pollution Trend")

    annual = (
        filtered.groupby("year", as_index=False)["value"]
        .mean()
    )

    fig = px.line(
        annual,
        x="year",
        y="value",
        markers=True,
        title="Annual Mean PM2.5 Concentration",
        labels={
            "year": "Year",
            "value": "PM2.5 (µg/m³)"
        }
    )

    fig.update_traces(
        line=dict(color="#2dd4bf", width=3),
        marker=dict(size=9)
    )

    fig.update_xaxes(dtick=1)

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    st.caption(
        "Annual averages are calculated from available "
        "observations. The 2026 data is incomplete."
    )

    # -------------------------------------------------
    # MONTHLY AND SEASONAL PATTERNS
    # -------------------------------------------------

    section_heading("Monthly and Seasonal Patterns")

    c1, c2 = st.columns(2)

    with c1:

        monthly = (
            filtered.groupby("month", as_index=False)["value"]
            .mean()
        )

        month_names = {
            1: "Jan",
            2: "Feb",
            3: "Mar",
            4: "Apr",
            5: "May",
            6: "Jun",
            7: "Jul",
            8: "Aug",
            9: "Sep",
            10: "Oct",
            11: "Nov",
            12: "Dec"
        }

        monthly["Month"] = monthly["month"].map(month_names)

        fig = px.bar(
            monthly,
            x="Month",
            y="value",
            color="value",
            color_continuous_scale=[
                "#0f766e",
                "#2dd4bf",
                "#f59e0b",
                "#ef4444"
            ],
            category_orders={
                "Month": list(month_names.values())
            },
            title="Monthly Pollution Pattern",
            labels={
                "value": "PM2.5 (µg/m³)"
            }
        )

        fig.update_layout(
            coloraxis_showscale=False
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    with c2:

        seasonal = (
            filtered.groupby("season", as_index=False)["value"]
            .mean()
        )

        fig = px.bar(
            seasonal,
            x="season",
            y="value",
            color="season",
            color_discrete_map={
                "Winter": "#f87171",
                "Summer": "#fbbf24",
                "Monsoon": "#2dd4bf",
                "Post-Monsoon": "#fb923c"
            },
            category_orders={
                "season": [
                    "Winter",
                    "Summer",
                    "Monsoon",
                    "Post-Monsoon"
                ]
            },
            title="Seasonal Pollution Comparison",
            labels={
                "season": "Season",
                "value": "PM2.5 (µg/m³)"
            }
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    # -------------------------------------------------
    # STATION-WISE POLLUTION COMPARISON
    # -------------------------------------------------

    section_heading("Station-wise Pollution Comparison")

    station_summary = (
        filtered.groupby("station_name")
        .agg(
            Average_PM25=("value", "mean"),
            Maximum_PM25=("value", "max"),
            Observations=("value", "count")
        )
        .reset_index()
        .sort_values("Average_PM25")
    )

    fig = px.bar(
        station_summary,
        x="Average_PM25",
        y="station_name",
        orientation="h",
        color="Average_PM25",
        color_continuous_scale=[
            "#0f766e",
            "#2dd4bf",
            "#f59e0b",
            "#ef4444"
        ],
        title="Average PM2.5 by Monitoring Station",
        labels={
            "station_name": "Monitoring Station",
            "Average_PM25": "PM2.5 (µg/m³)"
        }
    )

    fig.update_layout(
        height=480,
        coloraxis_showscale=False
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    # -------------------------------------------------
    # HOURLY POLLUTION PATTERN
    # -------------------------------------------------

    section_heading("Hourly Pollution Pattern")

    hourly = (
        filtered.groupby("hour", as_index=False)["value"]
        .mean()
    )

    fig = px.area(
        hourly,
        x="hour",
        y="value",
        title="Average PM2.5 by Recorded Hour",
        labels={
            "hour": "Recorded Hour",
            "value": "PM2.5 (µg/m³)"
        }
    )

    fig.update_traces(
        line_color="#2dd4bf",
        fillcolor="rgba(45,212,191,0.20)"
    )

    fig.update_xaxes(dtick=1)

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    # -------------------------------------------------
    # MONITORING STATION STATISTICS
    # -------------------------------------------------

    section_heading("Monitoring Station Statistics")

    st.dataframe(
        station_summary.sort_values(
            "Average_PM25",
            ascending=False
        ).round(2),
        use_container_width=True,
        hide_index=True,
        column_config={
            "station_name": "Monitoring Station",
            "Average_PM25": st.column_config.NumberColumn(
                "Average PM2.5 (µg/m³)",
                format="%.2f"
            ),
            "Maximum_PM25": st.column_config.NumberColumn(
                "Maximum PM2.5 (µg/m³)",
                format="%.2f"
            ),
            "Observations": st.column_config.NumberColumn(
                "Observations",
                format="%d"
            )
        }
    )

    st.info(
        "Historical averages use available observations. "
        "Station coverage differs across years, and 2026 "
        "contains data only through November 8. "
        "Missing hours are not included in these averages. "
        "Extreme and possible saturation readings are retained. "
        "These averages are not coverage-adjusted comparisons."
    )

    # -------------------------------------------------
    # HISTORICAL DATASET PREVIEW
    # -------------------------------------------------

    section_heading("Historical Dataset")

    st.dataframe(
        filtered.head(100),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Displaying the first 100 of "
        f"{len(filtered):,} filtered observations."
    )

    # -------------------------------------------------
    # DATA DOWNLOAD
    # -------------------------------------------------

    st.download_button(
        label="Download Filtered Historical Data",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="delhi_filtered_pm25.csv",
        mime="text/csv",
        use_container_width=True
    )


# =====================================================
# PAGE 3 — HOURLY PREDICTION
# =====================================================

elif page == "Hourly Prediction":

    hero_banner(
        "prediction",
        "Next-Hour PM2.5 Prediction",
        "Machine Learning Intelligence",
        "Estimate next-hour pollution using historical "
        "pollution and meteorological features.",
        compact=True
    )

    st.info("Historical demonstration using 2026 test observations, not live sensor data. Times are displayed as recorded in the dataset.")

    try:
        test = load_hourly_test()
        artifact = load_hourly_model()
        features = artifact["features"]
        missing = set(features) - set(test.columns)
        if missing:
            raise ValueError(f"Missing model features: {sorted(missing)}")
    except Exception as error:
        st.error(f"Unable to load prediction resources: {error}")
        st.stop()

    section_heading("Select Historical Prediction Inputs")
    c1, c2, c3 = st.columns(3)
    with c1:
        station = st.selectbox("Monitoring Station", sorted(test["station_name"].dropna().unique()), key="hourly_station")
    station_data = test.loc[test["station_name"].eq(station)].sort_values("collected_at")
    station_data = station_data.dropna(subset=["collected_at"])
    if station_data.empty:
        st.warning("No historical observations available for this station.")
        st.stop()
    with c2:
        selected_date = st.selectbox("Recorded Date", sorted(station_data["collected_at"].dt.date.unique()), key=f"hourly_date_{station}")
    day_data = station_data.loc[station_data["collected_at"].dt.date.eq(selected_date)].reset_index(drop=True)
    if day_data.empty:
        st.warning("No observations available for this date.")
        st.stop()
    with c3:
        selected_position = st.selectbox(
            "Recorded Hour", list(range(len(day_data))),
            format_func=lambda i: day_data["collected_at"].iloc[i].strftime("%H:%M"),
            key=f"hourly_time_{station}_{selected_date}"
        )
    row = day_data.iloc[[selected_position]].copy()

    st.caption(f"Model: {artifact['model_name']} | {len(features)} input features | Target time: {row['target_time'].iloc[0]}")
    try:
        predicted = float(np.maximum(artifact["model"].predict(row[features]), 0)[0])
        actual = float(row["target_next_hour"].iloc[0])
        current = float(row["pm25_filled"].iloc[0])
    except Exception as error:
        st.error(f"Prediction failed: {error}")
        st.stop()

    section_heading("Next-Hour Prediction Results")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Input PM2.5 (µg/m³)", f"{current:.2f}")
    k2.metric("Predicted PM2.5 (µg/m³)", f"{predicted:.2f}")
    k3.metric("Actual Next-Hour PM2.5", f"{actual:.2f}")
    k4.metric("Absolute Error (µg/m³)", f"{abs(predicted-actual):.2f}")
    if bool(row["is_imputed"].iloc[0]):
        st.warning("The input PM2.5 value was imputed during feature engineering.")

    voice_summary(
        f"Historical next-hour prediction for {station}, "
        f"at {row['target_time'].iloc[0].strftime('%d %B %Y, %H:%M')}. "
        f"The predicted P M 2 point 5 concentration is {predicted:.2f} "
        f"micrograms per cubic metre. The actual recorded concentration is "
        f"{actual:.2f}, with an absolute error of {abs(predicted-actual):.2f}. "
        + ("The input value was imputed during feature engineering. "
           if bool(row["is_imputed"].iloc[0]) else "")
        + "This is a historical demonstration, not a live forecast.",
        "Listen to prediction"
    )

    section_heading("Actual vs Predicted PM2.5")
    hours = st.selectbox("Comparison window ending at selected target", [24, 72, 168], format_func=lambda h: f"{h} hours", key="hourly_window")
    end = row["target_time"].iloc[0]
    window = station_data.loc[(station_data["target_time"] > end - pd.Timedelta(hours=hours)) & (station_data["target_time"] <= end)].copy()
    try:
        window["Predicted"] = np.maximum(artifact["model"].predict(window[features]), 0)
    except Exception as error:
        st.error(f"Comparison prediction failed: {error}")
        st.stop()
    window["Actual"] = window["target_next_hour"]
    window["Absolute_Error"] = (window["Predicted"] - window["Actual"]).abs()
    window["Persistence_Baseline"] = window["pm25_filled"]
    # Reindex for plotting only, so missing hours appear as gaps.
    chart_data = window.set_index("target_time")[["Actual", "Predicted"]].reindex(pd.date_range(end=end, periods=hours, freq="h")).rename_axis("Target Time").reset_index()
    fig = px.line(chart_data, x="Target Time", y=["Actual", "Predicted"], color_discrete_sequence=["#fbbf24", "#2dd4bf"], labels={"value": "PM2.5 (µg/m³)", "variable": "Series"}, title="Historical Next-Hour Predictions")
    fig.update_traces(connectgaps=False)
    st.plotly_chart(style_chart(fig), use_container_width=True)
    m1, m2, m3 = st.columns(3)
    m1.metric("Available Test Records", len(window))
    m2.metric("Window Model MAE", f"{window['Absolute_Error'].mean():.2f}")
    m3.metric("Window Baseline MAE", f"{(window['Actual'] - window['Persistence_Baseline']).abs().mean():.2f}")
    st.caption("Window metrics depend on the selected station and time; they are not full-test metrics. The persistence baseline uses the current filled PM2.5 value.")

    section_heading("Prediction Results")
    results = window[["station_id", "station_name", "collected_at", "target_time", "Actual", "Predicted", "Persistence_Baseline", "Absolute_Error"]].sort_values("target_time")
    st.dataframe(results.round(2), hide_index=True, use_container_width=True)
    st.download_button("Download Historical Prediction Results", results.to_csv(index=False).encode("utf-8"), file_name="hourly_prediction_results.csv", mime="text/csv", use_container_width=True)
    st.info("Predictions are estimates and may underestimate extreme pollution spikes. No live measurements or future observations are used as model inputs.")


# =====================================================
# PAGE 4 — 2027 FORECAST
# =====================================================

elif page == "2027 Forecast":

    hero_banner(
        "forecast",
        "Delhi Air Quality Forecast 2027",
        "Future Pollution Intelligence",
        "Explore monthly PM2.5 projections using our "
        "hybrid Random Forest and seasonal baseline model.",
        compact=True
    )

    import plotly.graph_objects as go

    try:
        forecast = read_forecasts()
    except Exception as error:
        st.error(f"Unable to load verified 2027 forecasts: {error}")
        st.stop()

    st.info(
        "These 2027 values are historical-pattern-based projections. "
        "They are not live readings or guaranteed future observations. "
        "The model combines 25% Random Forest and 75% station-month seasonal averages."
    )
    section_heading("Forecast Overview")
    monthly_overview = forecast.groupby("date", as_index=False)["Predicted_PM25"].mean()
    peak = monthly_overview.loc[monthly_overview["Predicted_PM25"].idxmax()]
    low = monthly_overview.loc[monthly_overview["Predicted_PM25"].idxmin()]
    a, b, c, d = st.columns(4)
    a.metric("Forecast Records", f"{len(forecast):,}")
    b.metric("Monitoring Stations", forecast["station_id"].nunique())
    c.metric("Peak Projected Month", peak["date"].strftime("%B"), f"{peak['Predicted_PM25']:.2f} µg/m³", delta_color="off")
    d.metric("Lowest Projected Month", low["date"].strftime("%B"), f"{low['Predicted_PM25']:.2f} µg/m³", delta_color="off")

    fig = px.line(
        monthly_overview, x="date", y="Predicted_PM25", markers=True,
        labels={"date": "2027 Month", "Predicted_PM25": "Projected PM2.5 (µg/m³)"},
        title="Mean Monthly Projection Across All 10 Stations"
    )
    fig.update_traces(line=dict(color="#2dd4bf", width=3), marker=dict(size=8))
    fig.update_xaxes(dtick="M1", tickformat="%b")
    st.plotly_chart(style_chart(fig), key="forecast_city", use_container_width=True)
    st.caption("Equal-weight mean of the ten monitoring stations; not a citywide exposure estimate.")

    section_heading("Station Forecast and Indicative Range")
    selected = st.selectbox(
        "Monitoring station", sorted(forecast["station_name"].unique()),
        key="forecast_station"
    )
    selected_data = forecast.loc[forecast["station_name"].eq(selected)].sort_values("date")
    peak_station = selected_data.loc[selected_data["Predicted_PM25"].idxmax()]
    a, b, c = st.columns(3)
    a.metric("Mean of 12 Monthly Projections", f"{selected_data['Predicted_PM25'].mean():.2f} µg/m³")
    b.metric("Highest Projected Month", peak_station["date"].strftime("%B"))
    c.metric("Highest Monthly PM2.5", f"{peak_station['Predicted_PM25']:.2f} µg/m³")

    voice_summary(
        f"The 2027 projected P M 2 point 5 concentration at {selected}, "
        f"averaged across the 12 monthly projections, is "
        f"{selected_data['Predicted_PM25'].mean():.2f} micrograms per cubic metre. "
        f"The highest projected month is {peak_station['date'].strftime('%B')}, "
        f"with {peak_station['Predicted_PM25']:.2f} micrograms per cubic metre. "
        "These are model-based projections, not guaranteed future readings.",
        "Listen to forecast"
    )
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=selected_data["date"], y=selected_data["Lower_Estimate"],
                             mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=selected_data["date"], y=selected_data["Upper_Estimate"],
                             mode="lines", line=dict(width=0), fill="tonexty",
                             fillcolor="rgba(45,212,191,0.18)",
                             name="Indicative historical residual range", hoverinfo="skip"))
    fig.add_trace(go.Scatter(
        x=selected_data["date"], y=selected_data["Predicted_PM25"],
        mode="lines+markers", name="Hybrid projection", line=dict(color="#2dd4bf", width=3),
        customdata=selected_data[["Lower_Estimate", "Upper_Estimate"]].to_numpy(),
        hovertemplate="%{x|%b %Y}<br>Projection: %{y:.2f}<br>Lower: %{customdata[0]:.2f}<br>Upper: %{customdata[1]:.2f} µg/m³<extra></extra>"
    ))
    fig.update_layout(title=f"2027 PM2.5 — {selected}", yaxis_title="PM2.5 (µg/m³)", xaxis_title="Month")
    fig.update_xaxes(dtick="M1", tickformat="%b")
    st.plotly_chart(style_chart(fig), key="forecast_range", use_container_width=True)
    st.caption("Ranges use the 5th and 95th percentiles of historical backtesting errors, clipped at zero. They do not guarantee 90% coverage in 2027.")

    with st.expander("Compare hybrid model components"):
        fig = px.line(
            selected_data, x="date",
            y=["RF_Prediction", "Seasonal_Prediction", "Predicted_PM25"],
            markers=True, color_discrete_sequence=["#fbbf24", "#60a5fa", "#2dd4bf"],
            labels={"date": "Month", "value": "PM2.5 (µg/m³)", "variable": "Component"},
            title="Random Forest, Seasonal Baseline and Hybrid"
        )
        fig.update_xaxes(dtick="M1", tickformat="%b")
        st.plotly_chart(style_chart(fig), key="forecast_components", use_container_width=True)

    section_heading("Station-by-Month Forecast Heatmap")
    matrix = forecast.pivot(index="station_name", columns="month", values="Predicted_PM25").reindex(columns=range(1, 13))
    fig = go.Figure(go.Heatmap(
        z=matrix.to_numpy(), x=MONTH_NAMES, y=matrix.index.tolist(),
        colorscale=["#0e7482", "#36b7a7", "#f5bd59", "#ef594f"],
        colorbar=dict(title="µg/m³"), text=np.round(matrix.to_numpy(), 1),
        texttemplate="%{text}", hovertemplate="%{y}<br>%{x}: %{z:.2f} µg/m³<extra></extra>"
    ))
    fig.update_layout(title="Projected Monthly PM2.5 Concentration", height=500)
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(style_chart(fig), key="forecast_heatmap", use_container_width=True)

    section_heading("Monthly Station Comparison")
    month = st.selectbox("Forecast month", list(range(1, 13)), format_func=lambda m: MONTH_NAMES[m-1], key="forecast_compare_month")
    month_data = forecast.loc[forecast["month"].eq(month)].sort_values("Predicted_PM25")
    fig = px.bar(
        month_data, x="Predicted_PM25", y="station_name", orientation="h",
        color="Predicted_PM25", color_continuous_scale=["#2dd4bf", "#fbbf24", "#ef4444"],
        labels={"Predicted_PM25": "Projected PM2.5 (µg/m³)", "station_name": "Monitoring station"},
        title=f"Station Predictions — {MONTH_NAMES[month-1]} 2027"
    )
    fig.update_layout(height=480, coloraxis_showscale=False)
    st.plotly_chart(style_chart(fig), key="forecast_month_comparison", use_container_width=True)

    section_heading("Forecast Dataset")
    view = st.radio("Show records for", ["Selected station", "All stations"], horizontal=True, key="forecast_view")
    visible = selected_data if view == "Selected station" else forecast
    output = visible[["station_id", "station_name", "date", "Predicted_PM25", "Lower_Estimate", "Upper_Estimate", "RF_Prediction", "Seasonal_Prediction"]]
    report_table(output)
    csv_download(output, "delhi_forecast_2027_filtered.csv", "Download displayed forecasts", "forecast_download")


# =====================================================
# PAGE 5 — HOTSPOT DETECTION
# =====================================================

elif page == "Hotspot Detection":

    hero_banner(
        "hotspot",
        "Pollution Hotspot Detection",
        "Geospatial Intelligence",
        "Identify relatively high-pollution monitoring "
        "stations using unsupervised machine learning.",
        compact=True
    )

    st.caption(
        "Banner artwork is illustrative, "
        "not an actual hotspot map."
    )

    try:
        comparison = dashboard_csv(DATA_DIR / "hotspots" / "hotspot_comparison_2027.csv", [
            "station_id", "station_name", "Historical_PM25", "Projected_PM25",
            "Hotspot_Status", "Change_Pct", "latitude", "longitude"
        ])
        if len(comparison) != 10 or comparison["station_id"].nunique() != 10:
            raise ValueError("Expected 10 unique monitoring stations.")
        statuses = {"Persistent Hotspot", "Emerging Hotspot", "Reduced Relative Risk", "Relatively Lower Pollution"}
        if not comparison["Hotspot_Status"].isin(statuses).all():
            raise ValueError("Unexpected hotspot status.")
    except Exception as error:
        st.error(f"Unable to load hotspot results: {error}")
        st.stop()

    section_heading("Historical and Projected Hotspots")
    counts = comparison["Hotspot_Status"].value_counts()
    a, b, c, d = st.columns(4)
    for col, status in zip((a, b, c, d), ("Persistent Hotspot", "Emerging Hotspot", "Reduced Relative Risk", "Relatively Lower Pollution")):
        col.metric(status, int(counts.get(status, 0)))
    persistent = comparison.loc[comparison["Hotspot_Status"].eq("Persistent Hotspot"), "station_name"]
    if not persistent.empty:
        st.markdown("**Persistent hotspot stations:** " + ", ".join(persistent))
    st.info("Hotspots are relative K-Means pollution groups among the 10 stations. Relatively lower pollution does not mean safe air quality; 2027 classes are projected.")

    historical_hotspots = comparison.loc[
        comparison["Hotspot_Status"].isin(["Persistent Hotspot", "Reduced Relative Risk"]),
        "station_name"
    ].tolist()
    projected_hotspots = comparison.loc[
        comparison["Hotspot_Status"].isin(["Persistent Hotspot", "Emerging Hotspot"]),
        "station_name"
    ].tolist()
    voice_summary(
        f"Among the {comparison['station_id'].nunique()} monitoring stations, "
        f"{len(historical_hotspots)} are historical relative pollution hotspots: "
        f"{', '.join(historical_hotspots) or 'none'}. "
        f"{len(projected_hotspots)} are projected relative hotspots in 2027: "
        f"{', '.join(projected_hotspots) or 'none'}. "
        f"{int(counts.get('Persistent Hotspot', 0))} are persistent hotspots. "
        "These are relative station-level pollution groups, not air quality safety categories.",
        "Listen to hotspots"
    )

    section_heading("Interactive Folium Maps")
    map_options = {
        "Historical hotspots": "historical_pollution_hotspots.html",
        "2027 projected hotspots": "projected_pollution_hotspots_2027.html",
        "Historical vs 2027 comparison": "hotspot_comparison_2027.html"
    }
    selected_map = st.radio("Choose map", list(map_options), horizontal=True, key="hotspot_map")
    map_path = MAP_DIR / map_options[selected_map]
    try:
        if not map_path.is_file() or map_path.stat().st_size == 0:
            raise FileNotFoundError(map_path.name)
        map_html = map_path.read_text(encoding="utf-8")
        components.html(map_html, height=610, scrolling=True)
        st.download_button("Download interactive map", map_html.encode("utf-8"), file_name=map_path.name, mime="text/html", key="hotspot_map_download")
    except Exception as error:
        st.warning(f"Map unavailable: {error}. The station comparison below remains available.")
    st.caption("Map backgrounds use external Esri tiles and need an internet connection. Zoom in if labels overlap. The points do not represent a continuous citywide pollution surface.")

    section_heading("Compare Historical and Projected Pollution")
    colors = {"Historical_PM25": "#fbbf24", "Projected_PM25": "#2dd4bf"}
    ordered = comparison.sort_values("Historical_PM25")
    fig = px.bar(
        ordered, x=["Historical_PM25", "Projected_PM25"], y="station_name", orientation="h",
        barmode="group", color_discrete_map=colors,
        labels={"value": "Balanced seasonal PM2.5 (µg/m³)", "station_name": "Monitoring station", "variable": "Period"},
        title="Matched Seasonal Pollution Indicators"
    )
    fig.for_each_trace(lambda trace: trace.update(name={"Historical_PM25":"Historical", "Projected_PM25":"2027 projected"}.get(trace.name, trace.name)))
    fig.update_layout(height=600)
    st.plotly_chart(style_chart(fig), key="hotspot_compare", use_container_width=True)
    fig = px.bar(
        comparison.sort_values("Change_Pct"), x="Change_Pct", y="station_name",
        orientation="h", color="Hotspot_Status",
        color_discrete_map={"Persistent Hotspot":"#ef6657", "Emerging Hotspot":"#fb923c", "Reduced Relative Risk":"#34d399", "Relatively Lower Pollution":"#60a5fa"},
        labels={"Change_Pct":"Projected change (%)", "station_name":"Monitoring station", "Hotspot_Status":"Relative hotspot status"},
        title="Projected Relative Change in Balanced PM2.5"
    )
    fig.add_vline(x=0, line_color="#91a8ac")
    fig.update_layout(height=480)
    st.plotly_chart(style_chart(fig), key="hotspot_change", use_container_width=True)
    st.caption("The indicator averages four seasons equally, using matched historical calendar-month weights. It is not a true annual PM2.5 average. Projected changes are not measured improvements.")

    section_heading("Station-Level Hotspot Dataset")
    status_filter = st.multiselect("Filter hotspot status", sorted(comparison["Hotspot_Status"].unique()), default=sorted(comparison["Hotspot_Status"].unique()), key="hotspot_status_filter")
    visible = comparison.loc[comparison["Hotspot_Status"].isin(status_filter)].sort_values("Historical_PM25", ascending=False)
    report_table(visible)
    csv_download(visible, "hotspot_comparison_filtered.csv", "Download hotspot comparison", "hotspot_data_download")

    section_heading("Clustering Method")
    a, b, c = st.columns(3)
    a.metric("K-Means Clusters", 2)
    b.metric("Silhouette Score", "0.4061")
    c.metric("Comparable Historical Months", 18)
    cluster_plot = VIS_DIR / "historical_pollution_clusters.png"
    if cluster_plot.is_file():
        st.image(str(cluster_plot), caption="Historical PCA visualization — clustering uses four standardized seasonal features, not just two PCA axes.", use_container_width=True)
    st.caption("All six tested random seeds gave identical membership; 16 of 18 month-exclusion experiments retained it. Seasonal coverage and small sample size limit generalization.")


# =====================================================
# PAGE 6 — MODEL PERFORMANCE
# =====================================================

elif page == "Model Performance":

    hero_banner(
        "performance",
        "Machine Learning Performance",
        "Model Evaluation and Validation",
        "Explore baseline comparisons, prediction accuracy "
        "and chronological evaluation results.",
        compact=True
    )

    st.caption("MAE and RMSE are in µg/m³ (lower is better). R² measures explained variance, not percentage accuracy. Silhouette assesses clustering separation, not classification accuracy.")
    section_heading("Verified Model Evaluation")
    view = st.radio(
        "Evaluation type", ["Next-hour forecasting", "Monthly forecasting", "Clustering and audit"],
        horizontal=True, key="performance_view"
    )

    if view == "Next-hour forecasting":
        validation_report = report_csv("validation_model_comparison.csv", ["Model", "MAE", "RMSE", "R2"])
        test_report = report_csv("test_model_comparison.csv", ["Model", "MAE", "RMSE", "R2"])
        if test_report is not None:
            selected_rows = test_report.loc[test_report["Model"].eq("Random Forest - Enhanced")]
            baseline_rows = test_report.loc[test_report["Model"].eq("Persistence Baseline")]
            if not selected_rows.empty:
                selected_row = selected_rows.iloc[0]
                a, b, c, d = st.columns(4)
                a.metric("2026 Test MAE", f"{selected_row['MAE']:.4f}")
                b.metric("Test RMSE", f"{selected_row['RMSE']:.4f}")
                c.metric("Test R²", f"{selected_row['R2']:.4f}")
                if not baseline_rows.empty and baseline_rows.iloc[0]["MAE"] > 0:
                    improvement = 100 * (1 - selected_row["MAE"] / baseline_rows.iloc[0]["MAE"])
                    d.metric("MAE Reduction vs Baseline", f"{improvement:.2f}%")
            report_model_chart(test_report, "2026 Test Set — Selected RF vs Persistence", "performance_hourly_test")
        if validation_report is not None:
            section_heading("Validation Model Comparison (2024–2025)")
            report_model_chart(validation_report, "Validation MAE Across Candidate Models", "performance_hourly_val")
        st.caption("Training: 2017–2023; validation: 2024–2025; test: 2026 (70,350 eligible observations). Model selection used validation MAE.")

        station_report = report_csv("audit_hourly_station_performance.csv", ["Station_ID", "MAE", "Baseline_MAE", "Improvement_Pct"])
        if station_report is not None:
            section_heading("Hourly Station-Wise Performance")
            station_report = station_report.copy()
            metadata = report_csv_names()
            station_report["Station"] = station_report["Station_ID"].map(metadata).fillna(station_report["Station_ID"])
            st.metric("Stations Better Than Persistence", f"{int(station_report['Improvement_Pct'].gt(0).sum())}/{len(station_report)}")
            fig = px.bar(
                station_report.sort_values("Improvement_Pct"), x="Improvement_Pct", y="Station",
                orientation="h", color="Improvement_Pct",
                color_continuous_scale=["#fbbf24", "#2dd4bf"],
                labels={"Improvement_Pct":"MAE reduction (%)"}, title="Hourly Improvement by Station"
            )
            fig.add_vline(x=0, line_color="#94a3b8")
            fig.update_layout(height=470, coloraxis_showscale=False)
            st.plotly_chart(style_chart(fig), key="performance_hourly_station", use_container_width=True)
            report_table(station_report)
            csv_download(station_report, "hourly_station_performance.csv", "Download hourly station metrics", "performance_hourly_download")
        extreme = report_csv("extreme_pollution_sensitivity.csv")
        if extreme is not None:
            section_heading("Extreme Pollution Sensitivity")
            report_table(extreme)
        st.warning("The hourly model underestimated all eight extreme observations in the 2026 test set. This small sample does not establish overall extreme-event reliability.")

    elif view == "Monthly forecasting":
        section_heading("Original Monthly Random Forest Evaluation")
        validation_report = report_csv("monthly_validation_comparison.csv", ["Model", "MAE", "RMSE", "R2"])
        test_report = report_csv("monthly_test_comparison.csv", ["Model", "MAE", "RMSE", "R2"])
        if validation_report is not None:
            report_model_chart(validation_report, "Monthly Validation MAE (2024–2025)", "performance_monthly_val")
        if test_report is not None:
            report_model_chart(test_report, "Original Monthly 2026 Test MAE", "performance_monthly_test")
        st.caption("Original monthly model fitted on eligible months through 2023; evaluated on 94 eligible 2026 station-months.")

        section_heading("Historical Reliability and Hybrid Model")
        backtest = report_csv("monthly_historical_backtesting.csv", ["Year", "Baseline_MAE", "Model_MAE"])
        if backtest is not None:
            fig = px.bar(backtest.sort_values("Year"), x="Year", y=["Baseline_MAE", "Model_MAE"], barmode="group",
                         color_discrete_sequence=["#94a3b8", "#2dd4bf"],
                         labels={"value":"MAE (µg/m³)", "variable":"Approach"},
                         title="Expanding-Window Historical Backtesting (2021–2025)")
            fig.for_each_trace(lambda trace: trace.update(name={"Baseline_MAE":"Seasonal baseline", "Model_MAE":"Random Forest"}.get(trace.name, trace.name)))
            fig.update_xaxes(dtick=1)
            st.plotly_chart(style_chart(fig), key="performance_backtest", use_container_width=True)
            report_table(backtest)
        hybrid_summary = report_csv("monthly_hybrid_summary.csv", ["RF_Weight", "Baseline_Weight", "Average_MAE"])
        if hybrid_summary is not None:
            report_table(hybrid_summary)
        st.markdown("**Selected 2027 approach:** 25% Random Forest + 75% historical seasonal baseline, selected for the lowest average 2021–2025 backtest MAE.")
        st.caption("Historical backtesting was used for model selection and is not an independent external test.")

        hybrid = report_csv("audit_hybrid_model_metrics.csv", ["Model", "MAE", "RMSE", "R2"])
        if hybrid is not None:
            section_heading("2026 Hybrid Chronological Audit")
            report_model_chart(hybrid, "2026 Audit — Models Refit Using Pre-2026 Data", "performance_hybrid_test")
        st.info("The audit uses training through 2025, unlike the original monthly model above (trained through 2023). Compare methods only within the same evaluation. The 2026 data was previously examined.")

        station_report = report_csv("audit_monthly_station_performance.csv", ["Station_ID", "MAE", "Baseline_MAE", "Improvement_Pct"])
        if station_report is not None:
            section_heading("Monthly Hybrid Station-Wise Performance")
            station_report = station_report.copy()
            metadata = report_csv_names()
            station_report["Station"] = station_report["Station_ID"].map(metadata).fillna(station_report["Station_ID"])
            st.metric("Stations Better Than Seasonal Baseline", f"{int(station_report['Improvement_Pct'].gt(0).sum())}/{len(station_report)}")
            station_report["Result"] = np.where(station_report["Improvement_Pct"].gt(0), "Better than baseline", "Not better")
            fig = px.bar(
                station_report.sort_values("Improvement_Pct"), x="Improvement_Pct", y="Station",
                orientation="h", color="Result", color_discrete_map={"Better than baseline":"#2dd4bf", "Not better":"#ef6657"},
                labels={"Improvement_Pct":"MAE reduction (%)"}, title="Monthly Hybrid Improvement by Station"
            )
            fig.add_vline(x=0, line_color="#94a3b8")
            fig.update_layout(height=480)
            st.plotly_chart(style_chart(fig), key="performance_monthly_station", use_container_width=True)
            report_table(station_report)
            csv_download(station_report, "monthly_station_performance.csv", "Download monthly station metrics", "performance_monthly_download")
        st.warning("The monthly hybrid model was worse than the seasonal baseline at Alipur in the 2026 chronological audit. Actual 2027 forecasting accuracy remains unknown.")

    else:
        section_heading("Unsupervised Model Evaluation")
        clusters = report_csv("hotspot_cluster_evaluation.csv", ["K", "Inertia", "Silhouette_Score"])
        if clusters is not None:
            a, b, c = st.columns(3)
            a.metric("Selected K", 2)
            b.metric("Silhouette Score", "0.4061")
            c.metric("Monitoring Stations", 10)
            left, right = st.columns(2)
            with left:
                fig = px.line(clusters.sort_values("K"), x="K", y="Inertia", markers=True, title="Elbow Method")
                fig.update_xaxes(dtick=1)
                fig.update_traces(line_color="#2dd4bf")
                st.plotly_chart(style_chart(fig), key="performance_elbow", use_container_width=True)
            with right:
                fig = px.bar(clusters.sort_values("K"), x="K", y="Silhouette_Score", title="Silhouette Score by K", color_discrete_sequence=["#2dd4bf"])
                fig.update_xaxes(dtick=1)
                st.plotly_chart(style_chart(fig), key="performance_silhouette", use_container_width=True)
            report_table(clusters)
        for title, name in [
            ("Cluster Profiles", "hotspot_cluster_profiles.csv"),
            ("Random Seed Stability", "cluster_seed_stability.csv"),
            ("Historical Month Sensitivity", "cluster_month_sensitivity.csv")
        ]:
            with st.expander(title):
                data = report_csv(name)
                if data is not None:
                    report_table(data)
        st.caption("K-Means uses four standardized seasonal features and 10 stations. Results are exploratory; 2027 classes are projections, not observed outcomes.")

        section_heading("Pre-Deployment Verification")
        audit = report_csv("pre_deployment_audit_checks.csv", ["Check", "Status"])
        if audit is not None:
            passed = int(audit["Status"].eq("PASS").sum())
            failed = int(audit["Status"].eq("FAIL").sum())
            a, b, c = st.columns(3)
            a.metric("Automated Checks", len(audit))
            b.metric("Passed", passed)
            c.metric("Failed", failed)
            report_table(audit)
            if passed == len(audit):
                st.success(f"All {passed} recorded automated checks passed.")
            else:
                st.warning("Some recorded audit checks require investigation.")
            csv_download(audit, "pre_deployment_audit_checks.csv", "Download verification checks", "performance_audit_download")
        st.caption("The audit checked model reproducibility and specified integrity checks; its pass rate is not prediction accuracy or proof of absence of every leakage source.")
        audit_path = REPORT_DIR / "final_pre_deployment_audit.txt"
        if audit_path.is_file():
            st.download_button("Download full audit report", audit_path.read_bytes(), file_name=audit_path.name, mime="text/plain", key="performance_report_download")


# =====================================================
# PAGE 7 — ABOUT PROJECT
# =====================================================

elif page == "About Project":

    hero_banner(
        "about",
        "About the Project",
        "AI for Environmental Intelligence",
        "Combining data science, machine learning and "
        "geospatial analytics to understand Delhi's air pollution.",
        compact=True
    )

    section_heading("Project Objective")
    st.write(
        "The AI-Based Air Pollution Forecasting and Pollution Hotspot Detection System – Delhi "
        "analyses observed PM2.5 patterns, estimates next-hour concentrations using historical feature records, "
        "projects monthly pollution for 2027 and identifies relatively high-pollution monitoring stations."
    )
    a, b, c, d = st.columns(4)
    a.metric("Original Measurements", "7,969,331")
    b.metric("PM2.5 Observations", "708,075")
    c.metric("Stations", "10")
    d.metric("Historical Coverage", "2017–Nov 2026")
    st.caption("Historical data ends 8 November 2026. Coverage varies by station and year.")

    section_heading("Data Sources")
    a, b, c = st.columns(3)
    with a:
        source_card("XKDR", "Primary historical and recent data used for machine learning.")
    with b:
        source_card("CPCB", "Central Pollution Control Board reference observations; direct comparison covered one station.")
    with c:
        source_card("OpenCity", "Older open environmental datasets used for cross-source verification, not added blindly to overlapping model records.")

    section_heading("Development Workflow")
    workflow = pd.DataFrame([
        ("Data verification", "Cross-source checks; coverage and feasibility analysis."),
        ("Cleaning and EDA", "708,075 observed records; 781,259 hourly grid records; gaps represented as NaN."),
        ("Feature engineering", "Three-hour limited forward-fill; station-wise lag, rolling, calendar and lagged pollutant/weather features."),
        ("Supervised learning", "Persistence, Linear Regression, Random Forest and XGBoost compared chronologically; RF Enhanced selected for hourly prediction."),
        ("2027 forecasting", "Coverage-qualified monthly means; expanding historical backtests; 25% RF + 75% seasonal baseline."),
        ("Unsupervised learning", "Standardized seasonal features from 18 comparable months; K-Means (K=2); PCA visualization."),
        ("Geospatial analysis", "Historical, projected and comparison Folium maps with station-level markers."),
        ("Verification and dashboard", "Four saved model artifacts; reproducibility audit; interactive historical analytics and forecast presentation.")
    ], columns=["Stage", "Method"])
    st.dataframe(workflow, hide_index=True, use_container_width=True)

    section_heading("Technology Stack")
    left, right = st.columns(2)
    with left:
        st.markdown("**Data and machine learning**")
        st.write("Python · Pandas · NumPy · Scikit-learn · XGBoost · Joblib · Parquet")
    with right:
        st.markdown("**Visualization and application**")
        st.write("Streamlit · Plotly · Matplotlib · Seaborn · Folium · Google Colab · VS Code")

    section_heading("Scientific and Operational Limitations")
    st.markdown("""
- Historical timestamp timezone is not confirmed; recorded-hour labels are retained.
- Missing observations, incomplete 2026 coverage and possible sensor saturation limit inference.
- The historical dashboard presents observed averages. Hotspot analysis uses a matched seasonal indicator (June belongs to monsoon for clustering; the descriptive historical dashboard groups June with summer).
- Hourly estimates use historical records, not a live sensor connection. Rare extreme spikes are underestimated.
- The final hybrid is based on calendar and station information; unknown future weather, emissions and policy changes are not modeled.
- 2027 forecasts and residual ranges are indicative. Future observed accuracy and interval coverage are not yet known.
- Ten stations and incomplete common seasonal coverage limit the clustering analysis. Relatively lower pollution does not imply safe conditions.
- Map tiles and custom fonts depend on network availability. AI-generated banners are illustrative and do not depict measured pollution or actual hotspot maps.
""")
    section_heading("Project Reports")
    reports = {
        "Data verification (Day 0)": DATA_DIR / "validation" / "day_0_final_report.txt",
        "Data cleaning and EDA": REPORT_DIR / "day_1_final_report.txt",
        "Feature engineering": REPORT_DIR / "day_2_final_report.txt",
        "Supervised learning": REPORT_DIR / "day_3_final_report.txt",
        "2027 forecasting": REPORT_DIR / "day_4_final_report.txt",
        "Hotspot detection": REPORT_DIR / "day_5_final_report.txt",
        "Pre-deployment audit": REPORT_DIR / "final_pre_deployment_audit.txt"
    }
    chosen = st.selectbox("Select project report", list(reports), key="about_report")
    path = reports[chosen]
    if path.is_file():
        st.download_button("Download selected report", path.read_bytes(), file_name=path.name, mime="text/plain", key="about_report_download")
    else:
        st.warning(f"Report unavailable: {path.name}")


# =====================================================
# DASHBOARD FOOTER
# =====================================================

st.markdown("""
<div class="dashboard-footer">
    DELHI AIR INTELLIGENCE |
    AI-POWERED ENVIRONMENTAL ANALYTICS |
    2026–2027
</div>
""", unsafe_allow_html=True)
