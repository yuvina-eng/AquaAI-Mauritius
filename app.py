
import streamlit as st

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AquaAI Mauritius",
    page_icon="💧",
    layout="wide"
)

# ==================================================
# MAIN HEADING
# ==================================================

st.title("AquaAI Mauritius")

st.subheader("AI-Powered Water Availability and Management")

st.markdown("""
Welcome to **AquaAI Mauritius**, an artificial intelligence
platform designed to investigate and support solutions
to water shortages in Mauritius.

The platform combines alternative water-source assessments
with AI-based water-consumption analysis to support
better water management and conservation.
""")

st.divider()

# ==================================================
# MAIN SOLUTIONS
# ==================================================

st.header("Our Main Solutions")

col1, col2 = st.columns(2)

# --------------------------------------------------
# SOLUTION 1: ALTERNATIVE WATER SOURCES
# --------------------------------------------------

with col1:

    st.subheader("1. Temporary Household Water Supply")

    st.write("""
    Assessing the potential of rivers, streams, waterfalls
    and reservoirs as alternative water sources for households
    during periods of water shortages.

    This includes flow assessment, estimated water availability,
    household demand, water treatment, transportation
    and feasibility considerations.
    """)

    st.page_link(
        "pages/1_Natural_Water_Sources.py",
        label="Explore Natural Water Sources",
        icon="💧",
        use_container_width=True
    )


# --------------------------------------------------
# SOLUTION 2: AI WATER CONSERVATION
# --------------------------------------------------

with col2:

    st.subheader("2. AI-Based Smart Water Conservation")

    st.write("""
    Using machine learning to analyse household and industrial
    water consumption, identify unusual usage patterns
    and explore potential water-saving opportunities.

    This includes consumption analysis, AI-based anomaly
    detection and hypothetical water-saving scenarios.
    """)

    st.page_link(
        "pages/2_Smart_Resource_Management.py",
        label="Explore Smart Water Conservation",
        icon="🤖",
        use_container_width=True
    )

st.divider()

# ==================================================
# SUPPORTING AI ANALYSIS
# ==================================================

st.header("Supporting AI Analysis")

col3, col4 = st.columns(2)

with col3:

    st.subheader("Household Water Analysis")

    st.write("""
    Analyses simulated household water consumption
    according to the number of people and identifies
    unusual consumption patterns.
    """)

with col4:

    st.subheader("Industrial Water Analysis")

    st.write("""
    Examines simulated industrial water consumption
    according to industry type, number of employees
    and production levels.
    """)

st.divider()

# ==================================================
# FOOTER
# ==================================================

st.caption(
    "AquaAI Mauritius | Academic AI and Engineering Project"
)
