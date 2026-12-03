import streamlit as st
import numpy as np
import pandas as pd
import math


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Pipeline Flow Simulator",
    page_icon="💧",
    layout="wide"
)


# --------------------------------------------------
# CONSTANTS
# --------------------------------------------------

RHO = 998.2          # Water density at approximately 20°C (kg/m³)
MU = 1.002e-3        # Dynamic viscosity (Pa.s)
G = 9.81             # Gravitational acceleration (m/s²)


# --------------------------------------------------
# FRICTION FACTOR FUNCTION
# --------------------------------------------------

def calculate_friction_factor(Re, diameter, roughness):

    if Re <= 0:
        return None, "No flow"

    if Re < 2300:
        return 64 / Re, "Laminar"

    elif Re < 4000:
        return None, "Transitional"

    else:
        relative_roughness = roughness / diameter

        friction_factor = 0.25 / (
            math.log10(
                (relative_roughness / 3.7)
                + (5.74 / (Re ** 0.9))
            ) ** 2
        )

        return friction_factor, "Turbulent"


# --------------------------------------------------
# TITLE AND INTRODUCTION
# --------------------------------------------------

st.title("Interactive Pipeline Flow and Pressure Loss Simulator")

st.write(
    """
    This simulator investigates how pipe diameter affects water velocity
    and pressure loss in a pipeline.

    The main experiment keeps discharge constant while changing
    the pipe diameter.
    """
)

st.divider()


# --------------------------------------------------
# PIPELINE INPUT PARAMETERS
# --------------------------------------------------

st.header("1. Pipeline Parameters")

col1, col2 = st.columns(2)

with col1:

    diameter_mm = st.slider(
        "Pipe diameter (mm)",
        min_value=20,
        max_value=200,
        value=50,
        step=5
    )

    length = st.slider(
        "Pipe length (m)",
        min_value=10,
        max_value=1000,
        value=100,
        step=10
    )


with col2:

    # Corrected material dropdown:
    # The selected label is converted into a numerical roughness value.

    roughness_options = {
        "Smooth plastic (0.0015 mm)": 0.0015,
        "Commercial steel (0.045 mm)": 0.045,
        "Galvanized iron (0.15 mm)": 0.15,
        "Cast iron (0.26 mm)": 0.26
    }

    roughness_label = st.selectbox(
        "Pipe material / roughness",
        options=list(roughness_options.keys())
    )

    roughness_mm = roughness_options[roughness_label]

    inlet_pressure_kpa = st.number_input(
        "Inlet pressure (kPa gauge)",
        min_value=0.0,
        max_value=2000.0,
        value=300.0,
        step=10.0
    )


# --------------------------------------------------
# DISCHARGE
# --------------------------------------------------

st.header("2. Flow Conditions")

st.info(
    "Discharge remains fixed at 5 L/s so that the effect "
    "of changing pipe diameter can be investigated."
)

discharge_ls = 5.0

with st.expander("Advanced setting: Change the discharge"):

    discharge_ls = st.slider(
        "Discharge (L/s)",
        min_value=0.1,
        max_value=100.0,
        value=5.0,
        step=0.1
    )


# --------------------------------------------------
# UNIT CONVERSIONS
# --------------------------------------------------

diameter = diameter_mm / 1000
roughness = roughness_mm / 1000
discharge = discharge_ls / 1000
inlet_pressure = inlet_pressure_kpa * 1000


# --------------------------------------------------
# MAIN PIPELINE CALCULATIONS
# --------------------------------------------------

area = (math.pi * diameter ** 2) / 4

velocity = discharge / area

Re = (RHO * velocity * diameter) / MU

friction_factor, flow_regime = calculate_friction_factor(
    Re,
    diameter,
    roughness
)


# --------------------------------------------------
# HEAD LOSS AND PRESSURE LOSS
# --------------------------------------------------

st.header("3. Simulation Results")

if friction_factor is not None:

    head_loss = (
        friction_factor
        * (length / diameter)
        * (velocity ** 2 / (2 * G))
    )

    pressure_drop = RHO * G * head_loss

    outlet_pressure = inlet_pressure - pressure_drop

    pressure_drop_kpa = pressure_drop / 1000
    outlet_pressure_kpa = outlet_pressure / 1000

    # Display results

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Pipe area",
        f"{area:.5f} m²"
    )

    col2.metric(
        "Flow velocity",
        f"{velocity:.3f} m/s"
    )

    col3.metric(
        "Reynolds number",
        f"{Re:.0f}"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Flow regime",
        flow_regime
    )

    col5.metric(
        "Darcy friction factor",
        f"{friction_factor:.5f}"
    )

    col6.metric(
        "Major head loss",
        f"{head_loss:.3f} m"
    )

    col7, col8, col9 = st.columns(3)

    col7.metric(
        "Pressure drop",
        f"{pressure_drop_kpa:.2f} kPa"
    )

    col8.metric(
        "Inlet pressure",
        f"{inlet_pressure_kpa:.2f} kPa"
    )

    col9.metric(
        "Outlet pressure",
        f"{outlet_pressure_kpa:.2f} kPa"
    )

    if outlet_pressure < 0:
        st.warning(
            "The calculated outlet gauge pressure is negative. "
            "The selected discharge would require additional "
            "pressure or pumping energy to be maintained."
        )

else:

    st.warning(
        "The flow is in the transitional region "
        "(Reynolds number between 2300 and 4000). "
        "This version does not estimate head loss in this region. "
        "Try changing the pipe diameter or discharge."
    )

    st.metric("Flow velocity", f"{velocity:.3f} m/s")
    st.metric("Reynolds number", f"{Re:.0f}")
    st.metric("Flow regime", flow_regime)


# --------------------------------------------------
# PRESSURE PROFILE
# --------------------------------------------------

st.divider()

st.header("4. Pressure Distribution Along the Pipe")

if friction_factor is not None:

    distances = np.linspace(0, length, 50)

    pressure_values = (
        inlet_pressure_kpa
        - (pressure_drop_kpa * distances / length)
    )

    pressure_profile = pd.DataFrame({
        "Distance (m)": distances,
        "Pressure (kPa)": pressure_values
    })

    st.line_chart(
        pressure_profile.set_index("Distance (m)")
    )

    st.caption(
        "The graph assumes a horizontal, constant-diameter pipe "
        "with steady flow and uniform friction losses."
    )

else:

    st.write(
        "The pressure distribution graph is unavailable "
        "for transitional flow in this version."
    )


# --------------------------------------------------
# DIAMETER COMPARISON
# --------------------------------------------------

st.divider()

st.header("5. Effect of Pipe Diameter")

st.write(
    """
    This comparison investigates how changing pipe diameter affects
    velocity and pressure loss.

    Discharge, pipe length and pipe material remain constant.
    """
)

diameters_mm = np.arange(20, 201, 5)

comparison_results = []

for d_mm in diameters_mm:

    d = d_mm / 1000

    comparison_area = (math.pi * d ** 2) / 4

    comparison_velocity = discharge / comparison_area

    comparison_Re = (
        RHO * comparison_velocity * d
    ) / MU

    comparison_f, comparison_regime = calculate_friction_factor(
        comparison_Re,
        d,
        roughness
    )

    if comparison_f is not None:

        comparison_head_loss = (
            comparison_f
            * (length / d)
            * (comparison_velocity ** 2 / (2 * G))
        )

        comparison_pressure_drop = (
            RHO * G * comparison_head_loss
        ) / 1000

    else:

        comparison_head_loss = np.nan
        comparison_pressure_drop = np.nan

    comparison_results.append({
        "Diameter (mm)": d_mm,
        "Velocity (m/s)": comparison_velocity,
        "Reynolds number": comparison_Re,
        "Flow regime": comparison_regime,
        "Head loss (m)": comparison_head_loss,
        "Pressure drop (kPa)": comparison_pressure_drop
    })


comparison_df = pd.DataFrame(comparison_results)

st.subheader("Pressure Loss vs Pipe Diameter")

st.line_chart(
    comparison_df.set_index("Diameter (mm)")[
        ["Pressure drop (kPa)"]
    ]
)

st.subheader("Velocity vs Pipe Diameter")

st.line_chart(
    comparison_df.set_index("Diameter (mm)")[
        ["Velocity (m/s)"]
    ]
)

with st.expander("View comparison data"):

    st.dataframe(
        comparison_df,
        use_container_width=True
    )


# --------------------------------------------------
# ENGINEERING INTERPRETATION
# --------------------------------------------------

st.divider()

st.header("6. Engineering Interpretation")

st.write(
    """
    - Increasing pipe diameter reduces water velocity when discharge
      remains constant.
    - Reducing pipe diameter increases water velocity.
    - Smaller pipes generally produce greater frictional head loss
      for the same discharge and pipe length.
    - Pipe material affects friction because different materials
      have different internal roughness.
    - Pressure decreases along the pipeline due to frictional losses.
    """
)


# --------------------------------------------------
# REAL-LIFE APPLICATION
# --------------------------------------------------

st.header("7. Application in Mauritius")

st.write(
    """
    Water distribution systems transport water from reservoirs
    and treatment facilities to households and other users.

    Engineers must select suitable pipe diameters and materials
    to maintain acceptable flow conditions and limit unnecessary
    pressure losses.

    Understanding pipeline friction helps engineers improve
    the design and efficiency of water distribution networks.
    """
)


# --------------------------------------------------
# MODEL LIMITATIONS
# --------------------------------------------------

st.divider()

st.header("8. Model Assumptions and Limitations")

st.write(
    """
    This educational simulation assumes:

    - Steady water flow.
    - Incompressible water.
    - A straight, horizontal pipeline.
    - Constant pipe diameter.
    - Constant pipe roughness.
    - No bends, valves or other minor losses.
    - No elevation changes or pumps.
    - No leakage.

    The model uses theoretical calculations and is not based
    on measurements from the actual Mauritius water network.

    Transitional flow is not calculated in this version.
    """
)

st.caption(
    "Educational model: Darcy-Weisbach equation, "
    "Reynolds number and Swamee-Jain friction-factor approximation."
)