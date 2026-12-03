
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Natural Water Sources | AquaAI",
    page_icon="💧",
    layout="wide"
)

st.title("Natural Water Source Assessment")
st.write(
    "Explore the potential of rivers, streams, waterfalls and reservoirs "
    "as supplementary water sources for Mauritius."
)

st.info(
    "Prototype notice: The values on this page are simulated demonstration "
    "data. They are not verified measurements of the selected locations."
)

# --------------------------------------------------
# DEMONSTRATION DATA
# --------------------------------------------------

months = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

# Illustrative seasonal multipliers.
# These represent a hypothetical wetter and drier seasonal pattern.
seasonal_factors = [
    1.35, 1.30, 1.20, 1.10, 0.90, 0.80,
    0.75, 0.70, 0.75, 0.85, 1.10, 1.25
]

source_data = {
    "Waterfall": {
        "Chamarel Falls": 100,
        "Tamarind Falls": 80,
        "Alexandra Falls": 60,
        "Rochester Falls": 70
    },
    "River": {
        "Grand River South East": 250,
        "Black River": 300,
        "Rivière des Anguilles": 180,
        "Rivière Cascade": 120
    },
    "Stream": {
        "Small Forest Stream (Demo)": 15,
        "Mountain Stream (Demo)": 25,
        "Seasonal Stream (Demo)": 8
    }
}

# Reservoirs use stored volume, not river discharge.
reservoir_data = {
    "Mare aux Vacoas (Demo)": {
        "capacity": 50000,
        "current_storage": 10000
    },
    "Piton du Milieu (Demo)": {
        "capacity": 30000,
        "current_storage": 19500
    },
    "La Nicolière (Demo)": {
        "capacity": 25000,
        "current_storage": 17500
    }
}

# --------------------------------------------------
# SOURCE SELECTION
# --------------------------------------------------

st.header("1. Select a water source")

source_type = st.selectbox(
    "Choose the type of water source",
    ["Waterfall", "River", "Stream", "Reservoir"]
)

st.divider()

# --------------------------------------------------
# RIVER, STREAM AND WATERFALL ASSESSMENT
# --------------------------------------------------

if source_type in ["Waterfall", "River", "Stream"]:

    selected_source = st.selectbox(
        "Choose a source",
        list(source_data[source_type].keys())
    )

    base_flow = source_data[source_type][selected_source]

    st.subheader("2. Source information")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Source type", source_type)

    with col2:
        st.metric("Demonstration reference flow", f"{base_flow} L/s")

    with col3:
        st.metric("Data status", "Simulated")

    st.caption(
        "The reference flow is an illustrative starting value. "
        "It is not an actual average discharge measurement."
    )

    # Generate hypothetical monthly flow values.
    monthly_flows = [
        round(base_flow * factor, 2)
        for factor in seasonal_factors
    ]

    flow_df = pd.DataFrame({
        "Month": months,
        "Demonstration flow (L/s)": monthly_flows
    })

    average_flow = sum(monthly_flows) / len(monthly_flows)
    minimum_flow = min(monthly_flows)
    maximum_flow = max(monthly_flows)

    # Convert discharge into theoretical daily volume.
    average_daily_volume = average_flow * 86.4
    minimum_daily_volume = minimum_flow * 86.4
    maximum_daily_volume = maximum_flow * 86.4

    st.header("3. Seasonal flow analysis")

    st.write(
        "The graph illustrates how flow could change between wetter "
        "and drier periods. These monthly values are simulated."
    )

    chart_data = flow_df.set_index("Month")
    st.line_chart(chart_data)

    col1, col2, col3 = st.columns(3)

    col1.metric("Average flow", f"{average_flow:.2f} L/s")
    col2.metric("Minimum flow", f"{minimum_flow:.2f} L/s")
    col3.metric("Maximum flow", f"{maximum_flow:.2f} L/s")

    st.header("4. Theoretical water-volume calculation")

    st.write(
        "Daily volume = Flow rate × 86.4"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average daily volume",
        f"{average_daily_volume:,.2f} m³/day"
    )

    col2.metric(
        "Lower-flow daily volume",
        f"{minimum_daily_volume:,.2f} m³/day"
    )

    col3.metric(
        "Higher-flow daily volume",
        f"{maximum_daily_volume:,.2f} m³/day"
    )

    st.caption(
        "These are theoretical volumes passing the measurement point. "
        "They are NOT the volumes that can safely or legally be collected."
    )

    st.header("5. Household demand comparison")

    population = st.number_input(
        "Number of people",
        min_value=1,
        max_value=1000000,
        value=1000,
        step=100
    )

    daily_requirement = st.number_input(
        "Daily water requirement per person (litres)",
        min_value=1,
        max_value=1000,
        value=100,
        step=10
    )

    total_demand = population * daily_requirement / 1000

    st.metric(
        "Estimated daily household demand",
        f"{total_demand:,.2f} m³/day"
    )

    theoretical_ratio = minimum_daily_volume / total_demand

    st.write(
        f"At the simulated lower-flow condition, the theoretical "
        f"flow volume is {theoretical_ratio:.1f} times the selected demand."
    )

    st.header("6. Preliminary source assessment")

    if minimum_daily_volume >= total_demand:
        st.success(
            "The simulated lower-flow volume exceeds the selected "
            "demand. This source may deserve further investigation."
        )
    else:
        st.warning(
            "The simulated lower-flow volume is below the selected "
            "demand. This source may not meet the selected demand "
            "under this demonstration scenario."
        )

    st.write("**Further engineering investigations required:**")

    st.markdown(
        """
        - Actual flow measurements across wet and dry seasons.
        - Environmental flow requirements to protect ecosystems.
        - Water quality testing and treatment requirements.
        - Legal permission for water abstraction.
        - Collection, storage and transportation infrastructure.
        - Effects of upstream users and existing water diversions.
        """
    )

# --------------------------------------------------
# RESERVOIR ASSESSMENT
# --------------------------------------------------

else:

    selected_reservoir = st.selectbox(
        "Choose a reservoir",
        list(reservoir_data.keys())
    )

    details = reservoir_data[selected_reservoir]

    capacity = details["capacity"]
    storage = details["current_storage"]

    storage_percentage = (storage / capacity) * 100
    remaining_capacity = capacity - storage

    st.header("2. Reservoir storage information")

    st.caption(
        "Reservoir figures are simulated demonstration values, "
        "not current official reservoir readings."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total capacity", f"{capacity:,.0f} m³")
    col2.metric("Stored water", f"{storage:,.0f} m³")
    col3.metric("Storage level", f"{storage_percentage:.1f}%")

    st.progress(min(storage_percentage / 100, 1.0))

    st.metric(
        "Remaining storage capacity",
        f"{remaining_capacity:,.0f} m³"
    )

    st.header("3. Reservoir storage assessment")

    if storage_percentage >= 70:
        st.success(
            "The simulated reservoir has a relatively high storage level."
        )
    elif storage_percentage >= 40:
        st.info(
            "The simulated reservoir has a moderate storage level."
        )
    else:
        st.warning(
            "The simulated reservoir has a low storage level. "
            "Water conservation and closer monitoring may be required."
        )

    st.write("**Further investigations required:**")

    st.markdown(
        """
        - Current official reservoir-level measurements.
        - Historical rainfall and seasonal patterns.
        - Water inflow and outflow measurements.
        - Water demand and abstraction.
        - Evaporation and other water losses.
        - Storage trends and future reservoir-level predictions.
        """
    )

# --------------------------------------------------
# GENERAL DISCLAIMER
# --------------------------------------------------

st.divider()

st.caption(
    "AquaAI Mauritius | Preliminary engineering assessment prototype. "
    "Simulated values are used for demonstration and must be replaced "
    "with verified hydrological data before real-world decisions."
)
