
import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

st.set_page_config(
    page_title="AquaAI - Water Conservation",
    page_icon="💧",
    layout="wide"
)

# ==================================================
# 1. CREATE SIMULATED WATER CONSUMPTION DATA
# ==================================================

@st.cache_data
def create_dataset():

    np.random.seed(42)

    # 300 households
    n_households = 300
    household_size = np.random.randint(1, 8, n_households)

    water_per_person = np.random.normal(
        3.5, 0.6, n_households
    ).clip(1.5, 6)

    household_data = pd.DataFrame({
        "Entity_ID": range(1, n_households + 1),
        "Sector": "Residential",
        "Activity_Type": "Household",
        "People_or_Employees": household_size,
        "Water_m3": (
            household_size * water_per_person
        ).round(2),
        "Production_Tonnes": np.nan
    })

    # 100 industrial facilities
    n_industries = 100

    industry_types = [
        "Textile",
        "Food Processing",
        "Beverage",
        "Manufacturing",
        "Chemical"
    ]

    industry_type = np.random.choice(
        industry_types, n_industries
    )

    employees = np.random.randint(
        10, 501, n_industries
    )

    production = np.random.uniform(
        10, 1000, n_industries
    )

    water_intensity = {
        "Textile": 12,
        "Food Processing": 5,
        "Beverage": 3,
        "Manufacturing": 2,
        "Chemical": 8
    }

    water_rate = np.array([
        water_intensity[x] for x in industry_type
    ])

    industrial_data = pd.DataFrame({
        "Entity_ID": range(1, n_industries + 1),
        "Sector": "Industrial",
        "Activity_Type": industry_type,
        "People_or_Employees": employees,
        "Water_m3": (
            production * water_rate *
            np.random.uniform(0.8, 1.2, n_industries)
        ).round(2),
        "Production_Tonnes": production.round(2)
    })

    data = pd.concat(
        [household_data, industrial_data],
        ignore_index=True
    )

    data["Water_per_Person_or_Employee"] = (
        data["Water_m3"] /
        data["People_or_Employees"]
    ).round(2)

    data["Water_per_Tonne"] = (
        data["Water_m3"] /
        data["Production_Tonnes"]
    ).round(2)

    return data


# ==================================================
# 2. TRAIN AI ANOMALY DETECTION MODELS
# ==================================================

@st.cache_resource
def train_models(data):

    households = data[
        data["Sector"] == "Residential"
    ].copy()

    industries = data[
        data["Sector"] == "Industrial"
    ].copy()

    household_model = IsolationForest(
        contamination=0.05,
        random_state=42
    )

    industrial_model = IsolationForest(
        contamination=0.05,
        random_state=42
    )

    household_features = households[
        ["People_or_Employees", "Water_m3"]
    ]

    industrial_features = industries[
        [
            "People_or_Employees",
            "Water_m3",
            "Production_Tonnes"
        ]
    ]

    households["AI_Result"] = household_model.fit_predict(
        household_features
    )

    industries["AI_Result"] = industrial_model.fit_predict(
        industrial_features
    )

    households["Status"] = households["AI_Result"].map({
        1: "Normal",
        -1: "Unusual"
    })

    industries["Status"] = industries["AI_Result"].map({
        1: "Normal",
        -1: "Unusual"
    })

    results = pd.concat(
        [households, industries],
        ignore_index=True
    )

    return household_model, industrial_model, results


data = create_dataset()

household_model, industrial_model, results = train_models(data)


# ==================================================
# 3. PAGE INTRODUCTION
# ==================================================

st.title("AquaAI | Smart Water Conservation")

st.write(
    "An AI-supported system that analyses water consumption "
    "in households and industries, identifies unusual usage "
    "patterns and explores potential water savings."
)

st.info(
    "Demonstration data: The platform uses 400 simulated "
    "records, not verified consumption measurements from Mauritius."
)


# ==================================================
# 4. DATASET OVERVIEW
# ==================================================

st.header("1. Water Consumption Dataset")

col1, col2, col3 = st.columns(3)

col1.metric("Total records", "400")
col2.metric("Households", "300")
col3.metric("Industrial facilities", "100")

average = data.groupby("Sector")["Water_m3"].mean().round(2)

st.subheader("Average Monthly Water Consumption")

st.dataframe(
    average.rename("Average water consumption (m³/month)"),
    use_container_width=True
)

st.bar_chart(average)

st.caption(
    "These averages are calculated from the simulated dataset."
)


# ==================================================
# 5. HOUSEHOLD ANALYSIS
# ==================================================

st.header("2. Household Water Analysis")

households = data[
    data["Sector"] == "Residential"
].copy()

col1, col2 = st.columns(2)

col1.metric(
    "Average household consumption",
    f"{households['Water_m3'].mean():.2f} m³/month"
)

col2.metric(
    "Average consumption per person",
    f"{households['Water_per_Person_or_Employee'].mean():.2f} m³/month"
)

st.subheader("Household Consumption Records")

st.dataframe(
    households[
        [
            "Entity_ID",
            "People_or_Employees",
            "Water_m3",
            "Water_per_Person_or_Employee"
        ]
    ].head(20),
    use_container_width=True
)

st.bar_chart(
    households.set_index("Entity_ID")[
        "Water_m3"
    ].head(20)
)


# ==================================================
# 6. INDUSTRIAL ANALYSIS
# ==================================================

st.header("3. Industrial Water Analysis")

industries = data[
    data["Sector"] == "Industrial"
].copy()

industry_average = industries.groupby(
    "Activity_Type"
)[
    ["Water_m3", "Water_per_Tonne"]
].mean().round(2)

st.subheader("Water Consumption by Industry")

st.dataframe(
    industry_average,
    use_container_width=True
)

st.bar_chart(
    industry_average["Water_m3"]
)

st.subheader("Water Intensity per Tonne of Production")

st.bar_chart(
    industry_average["Water_per_Tonne"]
)


# ==================================================
# 7. AI ANOMALY DETECTION
# ==================================================

st.header("4. AI Unusual Water Consumption Detection")

st.write(
    "Isolation Forest identifies records whose water-consumption "
    "patterns differ from the simulated dataset."
)

summary = results.groupby(
    ["Sector", "Status"]
).size().unstack(fill_value=0)

summary["Total"] = summary.sum(axis=1)

summary["Unusual (%)"] = (
    summary["Unusual"] / summary["Total"] * 100
).round(2)

st.subheader("AI Detection Results")

st.dataframe(
    summary,
    use_container_width=True
)

unusual = results[
    results["Status"] == "Unusual"
]

st.metric(
    "Unusual records detected",
    f"{len(unusual)} out of 400"
)

st.subheader("Records Flagged by AI")

st.dataframe(
    unusual[
        [
            "Entity_ID",
            "Sector",
            "Activity_Type",
            "People_or_Employees",
            "Water_m3",
            "Status"
        ]
    ],
    use_container_width=True
)

st.caption(
    "An unusual record is a statistical flag, not proof of water "
    "wastage, leakage or misuse. Further investigation is required."
)


# ==================================================
# 8. INTERACTIVE WATER CONSUMPTION CHECK
# ==================================================

st.header("5. Check a Water Consumption Record")

st.write(
    "Enter a hypothetical monthly water-consumption record "
    "to compare it with the simulated dataset."
)

sector = st.radio(
    "Select category",
    ["Household", "Industry"],
    horizontal=True
)

with st.form("water_check_form"):

    if sector == "Household":

        people = st.number_input(
            "Number of household members",
            min_value=1,
            max_value=20,
            value=4
        )

        water = st.number_input(
            "Monthly water consumption (m³)",
            min_value=0.0,
            value=14.0,
            step=1.0
        )

    else:

        industry = st.selectbox(
            "Industry type",
            [
                "Textile",
                "Food Processing",
                "Beverage",
                "Manufacturing",
                "Chemical"
            ]
        )

        employees = st.number_input(
            "Number of employees",
            min_value=1,
            max_value=10000,
            value=100
        )

        production = st.number_input(
            "Monthly production (tonnes)",
            min_value=0.1,
            value=100.0,
            step=10.0
        )

        water = st.number_input(
            "Monthly water consumption (m³)",
            min_value=0.0,
            value=500.0,
            step=50.0
        )

    submitted = st.form_submit_button(
        "Analyse Water Consumption",
        use_container_width=True
    )


if submitted:

    if sector == "Household":

        input_data = pd.DataFrame({
            "People_or_Employees": [people],
            "Water_m3": [water]
        })

        prediction = household_model.predict(input_data)[0]

        st.write(
            f"Water consumption per person: "
            f"{water / people:.2f} m³/month"
        )

    else:

        input_data = pd.DataFrame({
            "People_or_Employees": [employees],
            "Water_m3": [water],
            "Production_Tonnes": [production]
        })

        prediction = industrial_model.predict(input_data)[0]

        st.write(
            f"Water consumption per tonne: "
            f"{water / production:.2f} m³/tonne"
        )

    if prediction == -1:
        st.warning(
            "AI result: Unusual consumption pattern detected. "
            "Further investigation may be useful."
        )
    else:
        st.success(
            "AI result: Consumption pattern is within the "
            "normal range identified in the simulated dataset."
        )

    st.caption(
        "This is a comparison against simulated records, "
        "not a confirmed assessment of actual water usage."
    )


# ==================================================
# 9. WATER SAVINGS SCENARIO
# ==================================================

st.header("6. Hypothetical Water-Saving Scenario")

st.write(
    "Explore how a possible reduction in water consumption "
    "could affect the total use across the simulated dataset."
)

reduction = st.slider(
    "Assumed reduction in water consumption (%)",
    min_value=0,
    max_value=30,
    value=10
)

total_water = data["Water_m3"].sum()

potential_saving = total_water * reduction / 100
remaining_water = total_water - potential_saving

col1, col2, col3 = st.columns(3)

col1.metric(
    "Current simulated use",
    f"{total_water:,.2f} m³/month"
)

col2.metric(
    "Illustrative saving",
    f"{potential_saving:,.2f} m³/month"
)

col3.metric(
    "Use after scenario",
    f"{remaining_water:,.2f} m³/month"
)

st.caption(
    "This is a hypothetical scenario, not a measured or "
    "guaranteed reduction in real water consumption."
)


# ==================================================
# 10. LIMITATIONS
# ==================================================

st.divider()

st.header("7. Limitations and Future Development")

st.markdown("""
- The dataset is simulated and does not represent actual
  household or industrial water records in Mauritius.
- Isolation Forest identifies unusual statistical patterns,
  not confirmed wastage or leakage.
- Real consumption data would be required for stronger validation.
- Future development could integrate water-meter readings
  and verified industrial consumption data.
- Actual water savings would need to be measured after
  conservation measures are implemented.
""")

st.success(
    "AquaAI demonstrates how machine learning can support "
    "water-consumption monitoring and conservation."
)

st.caption("AquaAI Mauritius | Smart Water Conservation")
