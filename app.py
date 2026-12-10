"""Professional Streamlit UI for the Agri Genius AI farmer-advice chatbot (Dark Mode)."""

from __future__ import annotations

from html import escape

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import streamlit as st

from agri_genius.advisor import AgricultureAdvisor
from agri_genius.models import AdviceResponse, FarmContext


st.set_page_config(
    page_title="Agri Genius AI | Smart Farming",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner=False)
def get_advisor() -> AgricultureAdvisor:
    return AgricultureAdvisor()


def inject_styles() -> None:
    st.markdown(
        """
       <style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

  :root,
  [data-theme="light"],
  [data-theme="dark"] {
    color-scheme: dark;
    --forest: #14382c;
    --green: #38b27c;
    --olive-accent: #78a94e;
    --lime: #c9ef85;
    --lime-soft: #d9f6ac;
    --ink: #edf5f0;
    --ink-bright: #ffffff;
    --ink-sidebar: #f2f8f2;
    --ink-hero-body: #e0eee4;
    --ink-sidebar-input: #183126;
    --muted: #9eb3a8;
    --line: #21362e;
    --line-soft: rgba(255, 255, 255, 0.08);
    --line-sidebar-hr: rgba(255, 255, 255, 0.14);
    --line-sidebar-btn: rgba(255, 255, 255, 0.22);
    --line-lime: rgba(201, 239, 133, 0.35);
    --surface: #121f1a;
    --surface-elevated: #172821;
    --canvas: #0b1411;
    --header-bg: rgba(11, 20, 17, 0.90);
    --sidebar-grad: linear-gradient(180deg, #13352a 0%, #0b221b 100%);
    --sidebar-btn-bg: rgba(255, 255, 255, 0.08);
    --sidebar-btn-hover: rgba(201, 239, 133, 0.12);
    --hero-grad: linear-gradient(115deg, #0d2b22 0%, #164f37 62%, #23613c 100%);
    --hero-shadow: 0 18px 44px rgba(0, 0, 0, 0.45);
    --card-shadow: 0 4px 18px rgba(0, 0, 0, 0.25);
    --brand-shadow: 0 6px 18px rgba(23, 63, 50, 0.18);
    --notice-bg: #262011;
    --notice-border: #4d3e19;
    --notice-ink: #f3dba0;
    --badge-bg: rgba(201, 239, 133, 0.16);
    --badge-border: rgba(201, 239, 133, 0.25);
    --badge-ink: #c9ef85;
    --btn-bg: #162620;
    --btn-hover-border: #38b27c;
    --btn-hover-ink: #c9ef85;
  }

  @media (prefers-color-scheme: light) {
    :root {
      color-scheme: dark;
    }
  }

  html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
  }

  .stApp {
    background: var(--canvas) !important;
    color: var(--ink) !important;
  }

  [data-testid="stHeader"] {
    background: var(--header-bg) !important;
    backdrop-filter: blur(8px);
  }

  .block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1440px;
  }

  /* Sidebar Styling */
  [data-testid="stSidebar"] {
    background: var(--sidebar-grad) !important;
    border-right: 1px solid var(--line-soft) !important;
  }
  [data-testid="stSidebar"] * {
    color: var(--ink-sidebar) !important;
  }
  [data-testid="stSidebar"] [data-baseweb="input"] input,
  [data-testid="stSidebar"] [data-baseweb="select"] *,
  [data-testid="stSidebar"] textarea {
    color: var(--ink-sidebar-input) !important;
  }
  [data-testid="stSidebar"] [data-baseweb="select"],
  [data-testid="stSidebar"] [data-baseweb="input"] {
    background: var(--ink-bright) !important;
    border-radius: 10px;
  }
  [data-testid="stSidebar"] input {
    border-radius: 10px;
  }
  [data-testid="stSidebar"] hr {
    border-color: var(--line-sidebar-hr) !important;
  }
  [data-testid="stSidebar"] .stButton button {
    border: 1px solid var(--line-sidebar-btn) !important;
    background: var(--sidebar-btn-bg) !important;
    color: var(--ink-bright) !important;
  }
  [data-testid="stSidebar"] .stButton button:hover {
    border-color: var(--lime) !important;
    color: var(--lime) !important;
    background: var(--sidebar-btn-hover) !important;
  }

  /* Brand Header */
  .brand-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 0 0 1.25rem 0;
  }
  .brand-mark {
    width: 46px;
    height: 46px;
    border-radius: 15px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--lime) !important;
    color: var(--forest) !important;
    font-size: 25px;
    box-shadow: var(--brand-shadow);
  }
  .brand-name {
    font: 800 1.15rem 'Manrope', sans-serif;
    letter-spacing: -0.4px;
    color: var(--ink) !important;
  }
  .brand-sub {
    font-size: 0.76rem;
    color: var(--muted) !important;
    margin-top: 1px;
  }

  /* Hero Banner */
  .hero {
    position: relative;
    overflow: hidden;
    border-radius: 26px;
    padding: 2.25rem 2.4rem;
    background: var(--hero-grad) !important;
    color: var(--ink-bright) !important;
    box-shadow: var(--hero-shadow);
    margin-bottom: 1.35rem;
    border: 1px solid var(--line-soft) !important;
  }
  .hero:after {
    content: '🌿';
    position: absolute;
    right: 5%;
    top: 8%;
    font-size: 7.5rem;
    opacity: 0.13;
    transform: rotate(-16deg);
    pointer-events: none;
  }
  .hero-kicker {
    display: inline-block;
    padding: 0.38rem 0.7rem;
    border-radius: 999px;
    background: var(--badge-bg) !important;
    border: 1px solid var(--line-lime) !important;
    color: var(--lime-soft) !important;
    font-size: 0.78rem;
    font-weight: 700;
    margin-bottom: 1rem;
  }
  .hero h1 {
    font: 800 clamp(2rem, 4vw, 3.1rem)/1.12 'Manrope', sans-serif;
    letter-spacing: -1.7px;
    margin: 0 0 0.85rem 0;
    color: var(--ink-bright) !important;
    max-width: 720px;
  }
  .hero p {
    font-size: 1rem;
    line-height: 1.7;
    color: var(--ink-hero-body) !important;
    margin: 0;
    max-width: 660px;
  }

  /* Typography & Sections */
  .section-title {
    font: 800 1.22rem 'Manrope', sans-serif;
    letter-spacing: -0.45px;
    color: var(--ink) !important;
    margin: 0.2rem 0 0.25rem 0;
  }
  .section-subtitle {
    color: var(--muted) !important;
    font-size: 0.9rem;
    margin-bottom: 1rem;
  }

  /* Metric Cards */
  .metric-card {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-radius: 17px;
    padding: 1rem 1.1rem;
    min-height: 105px;
    box-shadow: var(--card-shadow);
  }
  .metric-icon {
    font-size: 1.2rem;
    margin-bottom: 0.55rem;
  }
  .metric-label {
    font-size: 0.78rem;
    color: var(--muted) !important;
    margin-bottom: 0.2rem;
  }
  .metric-value {
    font: 800 1.02rem 'Manrope', sans-serif;
    color: var(--ink) !important;
  }

  .engine-label {
    display: inline-block;
    background: var(--badge-bg) !important;
    color: var(--badge-ink) !important;
    border: 1px solid var(--badge-border) !important;
    border-radius: 999px;
    padding: 0.32rem 0.7rem;
    font-size: 0.78rem;
    font-weight: 700;
  }

  /* Source Citations */
  .source-card {
    border: 1px solid var(--line) !important;
    border-left: 4px solid var(--olive-accent) !important;
    background: var(--surface-elevated) !important;
    padding: 0.85rem 1rem;
    border-radius: 12px;
    margin: 0.55rem 0;
    box-shadow: var(--card-shadow);
    color: var(--ink) !important;
  }
  .source-meta {
    color: var(--muted) !important;
    font-size: 0.84rem;
  }
  .source-card a {
    color: var(--green) !important;
    text-decoration: none;
    font-weight: 600;
  }
  .source-card a:hover {
    text-decoration: underline;
  }

  /* Chat & Input Overrides */
  [data-testid="stChatMessage"] {
    border: 1px solid var(--line) !important;
    border-radius: 16px;
    background: var(--surface) !important;
    color: var(--ink) !important;
    padding: 1rem 1.1rem;
    box-shadow: var(--card-shadow);
  }
  [data-testid="stChatMessage"] p,
  [data-testid="stChatMessage"] li,
  [data-testid="stChatMessage"] span {
    color: var(--ink) !important;
  }

  [data-testid="stChatInput"] {
    border-radius: 16px;
  }
  [data-testid="stChatInput"] > div {
    background: var(--surface) !important;
    border-color: var(--line) !important;
  }
  [data-testid="stChatInput"] textarea {
    color: var(--ink) !important;
  }

  /* Up-arrow button box only */
  [data-testid="stChatInput"] button,
  [data-testid="stChatInputSubmitButton"] {
    background-color: #d93829 !important;
    border-color: #d93829 !important;
    border-radius: 10px !important;
  }
  [data-testid="stChatInput"] button:hover,
  [data-testid="stChatInputSubmitButton"]:hover {
    background-color: #b8291c !important;
    border-color: #b8291c !important;
  }

  /* Prompt Buttons */
  .main .stButton button {
    border-radius: 12px;
    min-height: 2.75rem;
    font-weight: 600;
    background: var(--btn-bg) !important;
    color: var(--ink) !important;
    border: 1px solid var(--line) !important;
    transition: all 0.18s ease;
    text-align: left;
    justify-content: flex-start;
  }
  .main .stButton button:hover {
    border-color: var(--btn-hover-border) !important;
    color: var(--btn-hover-ink) !important;
    background: var(--surface-elevated) !important;
  }

  /* Weather Metrics */
  div[data-testid="stMetric"] {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-radius: 14px;
    padding: 0.85rem 1rem;
  }
  div[data-testid="stMetric"] label {
    color: var(--muted) !important;
  }
  div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: var(--ink) !important;
  }

  /* Expander */
  [data-testid="stExpander"] {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-radius: 14px;
    color: var(--ink) !important;
  }
  [data-testid="stExpander"] summary,
  [data-testid="stExpander"] p,
  [data-testid="stExpander"] li {
    color: var(--ink) !important;
  }

  /* Footer */
  .footer {
    margin-top: 2.5rem;
    border-top: 1px solid var(--line) !important;
    padding-top: 1.1rem;
    color: var(--muted) !important;
    font-size: 0.78rem;
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    flex-wrap: wrap;
  }

  @media (max-width: 700px) {
    .hero {
      padding: 1.5rem;
      border-radius: 20px;
    }
    .hero:after {
      right: 0;
      top: 0;
      font-size: 5rem;
    }
    .block-container {
      padding-left: 1rem;
      padding-right: 1rem;
    }
  }
</style>
        """,
        unsafe_allow_html=True,
    )


def make_context() -> tuple[FarmContext, bool]:
    """Render farm-profile controls in the sidebar."""
    with st.sidebar:
        st.markdown(
            """
            <div style="padding:.25rem 0 1rem 0">
              <div style="font-size:1.55rem;font-weight:800;font-family:Manrope,sans-serif">🌱 AgriGenius AI</div>
              <div style="font-size:.8rem;color:#c4d9cc">SMART FARMING ASSISTANT</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("### Your farm profile")
        st.caption("Personalize advice for your crop and local conditions.")

        location = st.text_input("Village / district", value="Pune, Maharashtra")
        crop = st.text_input("Primary crop", value="Wheat")
        soil_type = st.selectbox(
            "Soil type",
            ["Unknown", "Loamy", "Clay", "Sandy", "Black cotton soil", "Red soil", "Alluvial"],
        )
        season = st.selectbox(
            "Growing season",
            ["Current season", "Kharif", "Rabi", "Zaid", "Pre-monsoon", "Post-monsoon"],
        )

        st.markdown("---")
        st.markdown("### Local weather")
        use_live_weather = st.checkbox("Include live weather in advice", value=False)
        latitude = st.number_input("Latitude", value=18.5204, format="%.4f", disabled=not use_live_weather)
        longitude = st.number_input("Longitude", value=73.8567, format="%.4f", disabled=not use_live_weather)
        st.caption("Weather is requested only when this option is enabled.")

        st.markdown("---")
        st.markdown("### AI engine")
        advisor = get_advisor()
        st.markdown(f"<span class='engine-label'>{escape(str(advisor.engine_label))}</span>", unsafe_allow_html=True)
        if advisor.generator.is_configured:
            st.caption("AI credentials are read from server environment variables.")
        else:
            st.caption("Demo mode is active. Configure watsonx credentials to enable Granite responses.")

        if st.button("Clear conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pop("pending_question", None)
            st.rerun()

        st.markdown(
            "<div style='font-size:.75rem;color:#b9d1c3;padding-top:1rem;line-height:1.6'>"
            "🌿 Built to support informed farming decisions.<br>Always verify treatment and market decisions locally.</div>",
            unsafe_allow_html=True,
        )

    return (
        FarmContext(
            location=location.strip() or "Unspecified location",
            soil_type=soil_type,
            season=season,
            crop=crop.strip() or "Not specified",
            latitude=float(latitude) if use_live_weather else None,
            longitude=float(longitude) if use_live_weather else None,
        ),
        use_live_weather,
    )


def render_response(response: AdviceResponse) -> None:
    """Render advice with weather details, notices, and visible source evidence."""
    st.markdown(response.answer)
    st.caption(f"Response engine: {response.engine}")

    for notice in response.notices:
        st.info(notice)

    if response.weather:
        weather = response.weather
        st.markdown("##### Local weather snapshot")
        weather_columns = st.columns(4)
        weather_columns[0].metric("Temperature", "—" if weather.temperature_c is None else f"{weather.temperature_c:g} °C")
        weather_columns[1].metric("Humidity", "—" if weather.humidity_pct is None else f"{weather.humidity_pct:g}%")
        weather_columns[2].metric("Rain probability", "—" if weather.rain_probability_pct is None else f"{weather.rain_probability_pct:g}%")
        weather_columns[3].metric("Wind speed", "—" if weather.wind_kph is None else f"{weather.wind_kph:g} km/h")
        st.caption(f"Weather source: {weather.source} · Observed/forecast time: {weather.observed_at}")

    if response.sources:
        with st.expander(f"📚 View sources and references ({len(response.sources)})"):
            for index, retrieved in enumerate(response.sources, start=1):
                document = retrieved.document
                source_url = escape(document.url, quote=True)
                source_link = (
                    f" · <a href='{source_url}' target='_blank' rel='noopener noreferrer'>Open source ↗</a>"
                    if document.url.startswith(("https://", "http://"))
                    else ""
                )
                st.markdown(
                    f"<div class='source-card'><b>[S{index}] {escape(document.title)}</b><br>"
                    f"<span class='source-meta'>{escape(document.source)} · {escape(document.region)} · "
                    f"{escape(document.updated)}</span>{source_link}</div>",
                    unsafe_allow_html=True,
                )


def render_history() -> None:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "user":
                st.markdown(message["content"])
            else:
                render_response(message["response"])


def main() -> None:
    inject_styles()
    if "messages" not in st.session_state:
        st.session_state.messages = []

    context, use_live_weather = make_context()

    st.markdown(
        """
        <div>SMART FARMING ADVICE AGENT(IBM watsonx.ai ·Granite-4-h-small)</div>
        <section class="hero">
        <div class="brand-row">
          <div class="brand-mark">🌱</div>
          <div>
            <div class="brand-name">AgriGenius AI</div>
            <div class="brand-sub">Your intelligent farming companion</div>
          </div>
        </div>
          <div class="hero-kicker">✦ AI-POWERED AGRICULTURE</div>
          <h1>Grow smarter.<br>Harvest better.</h1>
          <p>Smart farming starts with smarter decisions — get trusted, AI-powered guidance for healthier crops, better soil, effective pest management, and weather-ready farming tailored to your needs.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    metric_cols = st.columns(4)
    metrics = [
        ("🌾", "Crop guidance", "Crop-specific support"),
        ("🪴", "Soil health", "Soil & nutrient care"),
        ("🌦️", "Weather-aware", "Live conditions"),
        ("📖", "Source-backed", "References available"),
    ]
    for col, (icon, label, value) in zip(metric_cols, metrics):
        with col:
            st.markdown(
                f"<div class='metric-card'><div class='metric-icon'>{icon}</div>"
                f"<div class='metric-label'>{label}</div><div class='metric-value'>{value}</div></div>",
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.45, 1], gap="large")
    with left:
        st.markdown("<div class='section-title'>How can we help you today?</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-subtitle'>Choose a prompt to get started, or ask your own question below.</div>", unsafe_allow_html=True)
    with right:
        st.markdown("",
            unsafe_allow_html=True,
    
        )

    st.markdown("<div style='height:.4rem'></div>", unsafe_allow_html=True)
    examples = [
        ("🌧️", "Weather & Irrigation", "How can I improve the yield of my cotton crop?"),
        ("🐛", "Pest Management", "How can I identify fungal diseases in crops?"),
        ("🌱", "Crop Planning", "What should I check before choosing a Rabi crop?"),
        ("📈", "Market Prices", "What is the current market price of soybean?"),
    ]
    example_cols = st.columns(2, gap="medium")
    for index, (icon, title, question) in enumerate(examples):
        with example_cols[index % 2]:
            if st.button(f"{icon}  {title}  ·  {question}", key=f"example_{index}", use_container_width=True):
                st.session_state.pending_question = question

    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>Your conversation</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-subtitle'>Ask in natural language. Share your crop and location for more relevant guidance.</div>", unsafe_allow_html=True)

    render_history()

    prompt = st.chat_input("Ask about crops, soil, pests, weather, irrigation, or market planning…")
    if not prompt and "pending_question" in st.session_state:
        prompt = st.session_state.pop("pending_question")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Checking relevant farming guidance…"):
                try:
                    response = get_advisor().answer(prompt, context, use_live_weather)
                    render_response(response)
                    st.session_state.messages.append({"role": "assistant", "response": response})
                except Exception as exc:
                    st.error("Sorry, the advisor could not complete this request. Check your configuration and try again.")
                    st.caption(f"Technical detail: {exc}")
        st.rerun()

    with st.expander("ℹ️ About this assistant and its sources"):
        st.markdown(
            """
            - A local advisory library is searched before an answer is generated.
            - Optional live weather is handled separately and includes its source and timestamp when available.
            - When configured, IBM watsonx.ai Granite can synthesize an answer from retrieved evidence and tool output.
            - Source references are shown when available. Sample or static market information should not be treated as a live price feed.
            - For deployment across India, test language coverage and translation quality for each language you plan to support.
            """
        )

    st.markdown(
        "<div class='footer'><span>🌱 <b>AgriGenius AI</b> · Smart farming support</span>"
        "<span>Evidence-led guidance · Farmer-first design</span></div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()