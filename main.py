import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import json
import time
from datetime import datetime, timedelta

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Smart Home Energy Monitor",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CUSTOM STYLING
# =========================================================

st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}
[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #e5e7eb;
    padding: 16px;
    border-radius: 12px;
}
div[data-testid="stMetricValue"] {
    color: #1677ff;
}
.stTabs [data-baseweb="tab"] {
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# CONSTANTS
# =========================================================

CIRCUITS = {
    "C1": "Air Conditioner",
    "C2": "Refrigerator",
    "C3": "Lighting",
    "C4": "Washing Machine"
}

DEFAULT_TARIFF = 8.0
VOLTAGE = 230

# =========================================================
# SESSION STATE
# =========================================================

if "tariff" not in st.session_state:
    st.session_state.tariff = DEFAULT_TARIFF

if "history" not in st.session_state:
    st.session_state.history = None

if "events" not in st.session_state:
    st.session_state.events = []

if "device_status" not in st.session_state:
    st.session_state.device_status = {
        "C1": True,
        "C2": True,
        "C3": True,
        "C4": False
    }

if "automation_enabled" not in st.session_state:
    st.session_state.automation_enabled = True

# =========================================================
# SAMPLE DATA GENERATION
# =========================================================

def generate_readings():
    """Generate simulated appliance-level energy readings."""

    readings = []

    power_ranges = {
        "C1": (900, 1800),
        "C2": (100, 250),
        "C3": (40, 180),
        "C4": (300, 1200)
    }

    for circuit, appliance in CIRCUITS.items():

        is_on = st.session_state.device_status[circuit]

        if is_on:
            low, high = power_ranges[circuit]
            power = float(np.random.uniform(low, high))
        else:
            power = float(np.random.uniform(0.5, 3))

        voltage = float(np.random.normal(VOLTAGE, 2))
        power_factor = float(np.random.uniform(0.85, 0.99))

        current = power / (voltage * power_factor)

        apparent_power = voltage * current

        readings.append({
            "Circuit": circuit,
            "Appliance": appliance,
            "Voltage (V)": round(voltage, 2),
            "Current (A)": round(current, 3),
            "Power (W)": round(power, 2),
            "Apparent Power (VA)": round(apparent_power, 2),
            "Power Factor": round(power_factor, 2),
            "Status": "ON" if is_on else "OFF",
            "Timestamp": datetime.now()
        })

    return pd.DataFrame(readings)


def generate_historical_data(days=7):
    """Create sample historical energy data."""

    records = []

    end_time = datetime.now()
    timestamps = pd.date_range(
        end=end_time,
        periods=days * 24,
        freq="h"
    )

    for timestamp in timestamps:

        for circuit, appliance in CIRCUITS.items():

            base_power = {
                "C1": 1200,
                "C2": 160,
                "C3": 100,
                "C4": 500
            }[circuit]

            hour = timestamp.hour

            if circuit == "C1":
                usage_factor = 1.3 if 12 <= hour <= 21 else 0.3
            elif circuit == "C2":
                usage_factor = 1.0
            elif circuit == "C3":
                usage_factor = 1.5 if hour >= 18 or hour <= 6 else 0.5
            else:
                usage_factor = 1.0 if 9 <= hour <= 11 else 0.05

            power = max(
                2,
                base_power * usage_factor * np.random.uniform(0.75, 1.25)
            )

            energy = power / 1000

            records.append({
                "Timestamp": timestamp,
                "Circuit": circuit,
                "Appliance": appliance,
                "Power (W)": round(power, 2),
                "Energy (kWh)": round(energy, 4)
            })

    return pd.DataFrame(records)


if st.session_state.history is None:
    st.session_state.history = generate_historical_data(7)

# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_current_readings():
    return generate_readings()


def calculate_total_power(df):
    return float(df["Power (W)"].sum())


def calculate_energy(power, hours):
    return (power / 1000) * hours


def calculate_cost(energy):
    return energy * st.session_state.tariff


def add_event(message, level="INFO"):
    st.session_state.events.insert(
        0,
        {
            "Timestamp": datetime.now(),
            "Level": level,
            "Message": message
        }
    )

    st.session_state.events = st.session_state.events[:100]


def export_json(data):
    return json.dumps(data, indent=4, default=str)


def get_alerts(df):
    alerts = []

    total_power = calculate_total_power(df)

    if total_power > 2500:
        alerts.append({
            "Level": "High",
            "Message": "Total household power consumption is high."
        })

    for _, row in df.iterrows():

        if row["Power (W)"] > 1500:
            alerts.append({
                "Level": "Warning",
                "Message": f'{row["Appliance"]} is consuming unusually high power.'
            })

    if not alerts:
        alerts.append({
            "Level": "Normal",
            "Message": "No unusual energy consumption detected."
        })

    return alerts


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("⚡ Energy Monitor")

st.sidebar.caption("Smart Home Energy Monitoring System")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Multi-Circuit Monitoring",
        "Energy Analytics",
        "Cost Analysis",
        "Alerts & Automations",
        "Intelligent Insights",
        "Metering & Calibration",
        "MQTT & Device Monitor",
        "Historical Data",
        "Deployment & About"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("Electricity Settings")

st.session_state.tariff = st.sidebar.number_input(
    "Electricity tariff (₹ / kWh)",
    min_value=0.0,
    max_value=100.0,
    value=float(st.session_state.tariff),
    step=0.5
)

st.sidebar.divider()

st.sidebar.caption("Prototype version 1.0")
st.sidebar.caption("Simulated sensor data")

# =========================================================
# GLOBAL DATA
# =========================================================

current_data = get_current_readings()

total_power = calculate_total_power(current_data)

estimated_hourly_energy = calculate_energy(total_power, 1)

estimated_hourly_cost = calculate_cost(estimated_hourly_energy)

historical_data = st.session_state.history.copy()

# =========================================================
# HEADER
# =========================================================

st.title("⚡ Smart Home Energy Monitoring System")

st.markdown(
    "Monitor appliance-level energy consumption, analyze usage patterns, "
    "estimate electricity costs, and explore intelligent energy insights."
)

st.caption(
    f"Last dashboard refresh: {datetime.now().strftime('%d %b %Y, %I:%M:%S %p')}"
)

st.divider()

# =========================================================
# PAGE 1: OVERVIEW
# =========================================================

if page == "Overview":

    st.subheader("Household Energy Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Current Power",
        f"{total_power:,.0f} W"
    )

    col2.metric(
        "Estimated Hourly Energy",
        f"{estimated_hourly_energy:.3f} kWh"
    )

    col3.metric(
        "Estimated Hourly Cost",
        f"₹{estimated_hourly_cost:.2f}"
    )

    active_devices = int(
        (current_data["Status"] == "ON").sum()
    )

    col4.metric(
        "Active Appliances",
        f"{active_devices}/{len(CIRCUITS)}"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.markdown("#### Appliance Power Consumption")

        fig = px.bar(
            current_data,
            x="Appliance",
            y="Power (W)",
            color="Appliance",
            text="Power (W)",
            title="Current Power by Appliance"
        )

        fig.update_layout(
            showlegend=False,
            xaxis_title="Appliance",
            yaxis_title="Power (W)"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("#### Energy Consumption Distribution")

        fig = px.pie(
            current_data,
            names="Appliance",
            values="Power (W)",
            hole=0.55,
            title="Share of Current Power"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Current Appliance Status")

    st.dataframe(
        current_data[
            [
                "Circuit",
                "Appliance",
                "Power (W)",
                "Power Factor",
                "Status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "All readings shown in this prototype are simulated. "
        "They are not measurements from physical electrical sensors."
    )

# =========================================================
# PAGE 2: MULTI-CIRCUIT MONITORING
# =========================================================

elif page == "Multi-Circuit Monitoring":

    st.subheader("Multi-Circuit Monitoring")

    st.write(
        "View individual appliance readings and simulate appliance status."
    )

    for circuit, appliance in CIRCUITS.items():

        with st.expander(f"{circuit} — {appliance}", expanded=True):

            row = current_data[
                current_data["Circuit"] == circuit
            ].iloc[0]

            c1, c2, c3 = st.columns(3)

            c1.metric("Power", f'{row["Power (W)"]:.2f} W')
            c2.metric("Current", f'{row["Current (A)"]:.3f} A')
            c3.metric("Voltage", f'{row["Voltage (V)"]:.2f} V')

            st.write(f'Power Factor: {row["Power Factor"]}')
            st.write(f'Status: {row["Status"]}')

            new_status = st.toggle(
                f"Simulate {appliance} ON/OFF",
                value=st.session_state.device_status[circuit],
                key=f"toggle_{circuit}"
            )

            if new_status != st.session_state.device_status[circuit]:

                st.session_state.device_status[circuit] = new_status

                add_event(
                    f"{appliance} status changed to {'ON' if new_status else 'OFF'}."
                )

                st.rerun()

    st.divider()

    st.markdown("#### Electrical Measurements")

    st.dataframe(
        current_data,
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# PAGE 3: ENERGY ANALYTICS
# =========================================================

elif page == "Energy Analytics":

    st.subheader("Energy Consumption Analytics")

    daily_data = historical_data.copy()

    daily_data["Date"] = daily_data["Timestamp"].dt.date

    daily_energy = (
        daily_data.groupby("Date")["Energy (kWh)"]
        .sum()
        .reset_index()
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Historical Energy",
            f'{daily_data["Energy (kWh)"].sum():.2f} kWh'
        )

    with col2:
        st.metric(
            "Average Hourly Energy",
            f'{daily_data["Energy (kWh)"].mean():.3f} kWh'
        )

    st.divider()

    st.markdown("#### Daily Energy Consumption")

    fig = px.line(
        daily_energy,
        x="Date",
        y="Energy (kWh)",
        markers=True,
        title="Daily Household Energy Usage"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Appliance-wise Energy Consumption")

    appliance_energy = (
        daily_data.groupby("Appliance")["Energy (kWh)"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        appliance_energy,
        x="Appliance",
        y="Energy (kWh)",
        color="Appliance",
        title="Energy Consumption by Appliance"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Hourly Consumption Pattern")

    hourly_data = (
        daily_data.groupby(
            daily_data["Timestamp"].dt.hour
        )["Energy (kWh)"]
        .mean()
        .reset_index()
    )

    hourly_data.columns = ["Hour", "Average Energy (kWh)"]

    fig = px.area(
        hourly_data,
        x="Hour",
        y="Average Energy (kWh)",
        title="Average Energy Usage by Hour"
    )

    st.plotly_chart(fig, use_container_width=True)

# =========================================================
# PAGE 4: COST ANALYSIS
# =========================================================

elif page == "Cost Analysis":

    st.subheader("Electricity Cost Analysis")

    st.write(
        "Estimate electricity expenses using energy consumption "
        "and your configured tariff."
    )

    daily_data = historical_data.copy()

    total_energy = daily_data["Energy (kWh)"].sum()

    total_cost = calculate_cost(total_energy)

    average_daily_energy = (
        daily_data.groupby(
            daily_data["Timestamp"].dt.date
        )["Energy (kWh)"].sum().mean()
    )

    estimated_monthly_energy = average_daily_energy * 30

    estimated_monthly_cost = calculate_cost(
        estimated_monthly_energy
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Historical Energy",
        f"{total_energy:.2f} kWh"
    )

    c2.metric(
        "Historical Cost",
        f"₹{total_cost:.2f}"
    )

    c3.metric(
        "Estimated Monthly Cost",
        f"₹{estimated_monthly_cost:.2f}"
    )

    st.divider()

    st.markdown("#### Monthly Cost Projection")

    projection_days = np.arange(1, 31)

    projected_cost = (
        average_daily_energy * projection_days * st.session_state.tariff
    )

    projection_df = pd.DataFrame({
        "Day": projection_days,
        "Estimated Cost (₹)": projected_cost
    })

    fig = px.line(
        projection_df,
        x="Day",
        y="Estimated Cost (₹)",
        markers=True,
        title="Estimated Monthly Electricity Expense"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Cost by Appliance")

    cost_by_appliance = (
        daily_data.groupby("Appliance")["Energy (kWh)"]
        .sum()
        .reset_index()
    )

    cost_by_appliance["Estimated Cost (₹)"] = (
        cost_by_appliance["Energy (kWh)"]
        * st.session_state.tariff
    )

    st.dataframe(
        cost_by_appliance,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Cost calculations are estimates based on simulated energy data "
        "and a single user-defined tariff. Actual bills may include "
        "fixed charges, taxes, slabs, and other adjustments."
    )

# =========================================================
# PAGE 5: ALERTS AND AUTOMATIONS
# =========================================================

elif page == "Alerts & Automations":

    st.subheader("Alerts & Automation Center")

    st.write(
        "Review simulated energy alerts and explore basic automation rules."
    )

    st.session_state.automation_enabled = st.toggle(
        "Enable simulated automation monitoring",
        value=st.session_state.automation_enabled
    )

    alerts = get_alerts(current_data)

    for alert in alerts:

        if alert["Level"] == "High":
            st.error(alert["Message"])

        elif alert["Level"] == "Warning":
            st.warning(alert["Message"])

        else:
            st.success(alert["Message"])

    st.divider()

    st.markdown("#### Automation Rules")

    rules = [
        {
            "Rule": "High power consumption",
            "Condition": "Total power exceeds 2500 W",
            "Action": "Generate a high consumption alert"
        },
        {
            "Rule": "Appliance monitoring",
            "Condition": "Appliance power exceeds 1500 W",
            "Action": "Generate an appliance warning"
        },
        {
            "Rule": "Energy awareness",
            "Condition": "Usage patterns are reviewed",
            "Action": "Display energy-saving suggestions"
        }
    ]

    st.dataframe(
        pd.DataFrame(rules),
        use_container_width=True,
        hide_index=True
    )

    if st.button("Run Simulated Automation Check"):

        if st.session_state.automation_enabled:

            for alert in alerts:
                add_event(
                    alert["Message"],
                    alert["Level"].upper()
                )

            st.success("Simulated automation check completed.")

        else:
            st.warning("Automation monitoring is currently disabled.")

    st.markdown("#### Event Log")

    if st.session_state.events:

        event_df = pd.DataFrame(st.session_state.events)

        st.dataframe(
            event_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No events recorded yet.")

# =========================================================
# PAGE 6: INTELLIGENT INSIGHTS
# =========================================================

elif page == "Intelligent Insights":

    st.subheader("Intelligent Energy Insights")

    st.write(
        "Rule-based insights identify potential energy-saving opportunities "
        "from the simulated household data."
    )

    daily_data = historical_data.copy()

    appliance_energy = (
        daily_data.groupby("Appliance")["Energy (kWh)"]
        .sum()
        .sort_values(ascending=False)
    )

    highest_appliance = appliance_energy.index[0]

    highest_energy = appliance_energy.iloc[0]

    st.markdown("#### Key Findings")

    st.info(
        f"{highest_appliance} has the highest historical simulated "
        f"energy consumption at {highest_energy:.2f} kWh."
    )

    total_energy = daily_data["Energy (kWh)"].sum()

    if total_energy > 0:

        for appliance, energy in appliance_energy.items():

            percentage = (energy / total_energy) * 100

            st.write(
                f"**{appliance}:** {percentage:.1f}% of historical usage"
            )

            st.progress(float(percentage / 100))

    st.divider()

    st.markdown("#### Energy-Saving Recommendations")

    recommendations = [
        "Review air-conditioner operating schedules and temperature settings.",
        "Avoid leaving unnecessary lighting switched on.",
        "Monitor refrigerator operation and door-opening habits.",
        "Run washing machines with appropriately sized loads.",
        "Review electricity consumption during peak tariff periods."
    ]

    for recommendation in recommendations:
        st.markdown(f"- {recommendation}")

    st.caption(
        "These are rule-based suggestions, not predictions from a trained "
        "machine-learning model."
    )

# =======================================================
