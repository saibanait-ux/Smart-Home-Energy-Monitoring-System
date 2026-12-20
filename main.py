import json
import time
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================================
# SMART HOME ENERGY MONITORING SYSTEM
# Interactive Streamlit Prototype - Simulated IoT Data
# ==========================================================

st.set_page_config(
    page_title="Smart Home Energy Monitoring System",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

CIRCUITS = {
    "C1": "Air Conditioner",
    "C2": "Refrigerator",
    "C3": "Lighting",
    "C4": "Washing Machine"
}

# ------------------------- DESIGN -------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
}
[data-testid="stMetric"] {
    background: #171d29;
    border: 1px solid #293244;
    padding: 15px;
    border-radius: 12px;
}
div[data-testid="stSidebar"] {
    border-right: 1px solid #293244;
}
</style>
""", unsafe_allow_html=True)


# --------------------- SAMPLE HISTORY ---------------------

def create_history(hours=168):
    rng = np.random.default_rng(42)
    end = datetime.now().replace(minute=0, second=0, microsecond=0)

    rows = []

    for i in range(hours):
        timestamp = end - timedelta(hours=hours-i-1)
        hour = timestamp.hour

        appliances = {
            "Air Conditioner": (
                1.4 if 11 <= hour <= 17 else 0.7
            ),
            "Refrigerator": 0.17,
            "Lighting": 0.25 if hour >= 18 or hour < 6 else 0.08,
            "Washing Machine": 0.5 if hour in [9, 18] and i % 7 == 0 else 0.02
        }

        for appliance, base in appliances.items():
            energy = max(0, base + rng.normal(0, base * 0.10))

            rows.append({
                "timestamp": timestamp,
                "appliance": appliance,
                "energy_kwh": energy,
                "power_w": energy * 1000
            })

    return pd.DataFrame(rows)


# ---------------------- SESSION STATE ---------------------

if "history" not in st.session_state:
    st.session_state.history = create_history()

if "tariff" not in st.session_state:
    st.session_state.tariff = 8.0

if "events" not in st.session_state:
    st.session_state.events = []

if "refresh" not in st.session_state:
    st.session_state.refresh = 0

if "alerts_enabled" not in st.session_state:
    st.session_state.alerts_enabled = True


# ---------------------- SIMULATED DATA --------------------

def generate_readings():

    rng = np.random.default_rng(
        int(time.time()) // 5 + st.session_state.refresh
    )

    voltage = 230 + rng.normal(0, 1)

    appliance_data = {
        "C1": ("Air Conditioner", 2.15, 0.80, 3.8),
        "C2": ("Refrigerator", 0.65, 0.92, 1.15),
        "C3": ("Lighting", 0.35, 0.98, 0.72),
        "C4": ("Washing Machine", 1.20, 0.85, 0.48)
    }

    rows = []

    for circuit, values in appliance_data.items():

        appliance, base_current, base_pf, energy = values

        current = max(
            0.02,
            base_current + rng.normal(0, base_current * 0.05)
        )

        pf = float(np.clip(
            base_pf + rng.normal(0, 0.015),
            0.5,
            1
        ))

        apparent_va = voltage * current
        true_power = apparent_va * pf

        rows.append({
            "Circuit": circuit,
            "Appliance": appliance,
            "Voltage (V)": voltage,
            "Current (A)": current,
            "Apparent Power (VA)": apparent_va,
            "True Power (W)": true_power,
            "Power Factor": pf,
            "Energy Today (kWh)": max(
                0, energy + rng.normal(0, 0.03)
            ),
            "Status": "Online"
        })

    return pd.DataFrame(rows)


readings = generate_readings()

total_power = readings["True Power (W)"].sum()
total_va = readings["Apparent Power (VA)"].sum()
total_current = readings["Current (A)"].sum()
total_energy = readings["Energy Today (kWh)"].sum()

average_pf = total_power / total_va if total_va else 0
estimated_cost = total_energy * st.session_state.tariff


# ------------------------- EVENT LOG ----------------------

def add_event(message, level="Info"):

    st.session_state.events.insert(0, {
        "Time": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        "Level": level,
        "Event": message
    })

    st.session_state.events = st.session_state.events[:100]


# ------------------------- SIDEBAR -------------------------

with st.sidebar:

    st.title("⚡ Energy Monitor")
    st.caption("Smart Home IoT Dashboard")

    page = st.radio(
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

    st.divider()

    st.metric("Current Power", f"{total_power:,.0f} W")
    st.metric("Today's Cost", f"₹{estimated_cost:,.2f}")

    st.caption("Simulation mode")

    if st.button("🔄 Refresh Readings", use_container_width=True):
        st.session_state.refresh += 1
        add_event("Dashboard readings refreshed")
        st.rerun()


# ------------------------- MAIN HEADER ---------------------

st.title("⚡ Smart Home Energy Monitoring System")

st.markdown(
    "An intelligent energy monitoring platform for "
    "appliance-level consumption analysis, cost estimation "
    "and energy optimization."
)

st.caption(
    "Demo mode: all sensor readings are simulated. "
    f"Last updated: {datetime.now().strftime('%d %b %Y, %I:%M:%S %p')}"
)


# ==========================================================
# 1. OVERVIEW
# ==========================================================

if page == "Overview":

    st.subheader("Home Energy Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("True Power", f"{total_power:,.0f} W")
    c2.metric("Current", f"{total_current:.2f} A")
    c3.metric("Power Factor", f"{average_pf:.2f}")
    c4.metric("Energy Today", f"{total_energy:.2f} kWh")

    c5, c6, c7 = st.columns(3)

    c5.metric("Apparent Power", f"{total_va:,.0f} VA")
    c6.metric("Estimated Cost", f"₹{estimated_cost:,.2f}")
    c7.metric("Active Circuits", "4 / 4")

    st.divider()

    left, right = st.columns([1.4, 1])

    with left:

        st.markdown("### Appliance Power Consumption")

        fig = px.bar(
            readings,
            x="Appliance",
            y="True Power (W)",
            color="Appliance",
            text_auto=".0f"
        )

        fig.update_layout(
            height=380,
            showlegend=False,
            xaxis_title="",
            yaxis_title="Power (W)"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        st.markdown("### Circuit Status")

        st.dataframe(
            readings[["Circuit", "Appliance", "Status"]],
            hide_index=True,
            use_container_width=True
        )

        st.success("All simulated circuits are online.")

        st.info(
            "Real hardware connectivity can be added "
            "through an MQTT data pipeline."
        )

    st.markdown("### Latest Measurements")

    st.dataframe(
        readings.round(2),
        hide_index=True,
        use_container_width=True
    )


# ==========================================================
# 2. MULTI-CIRCUIT MONITORING
# ==========================================================

elif page == "Multi-Circuit Monitoring":

    st.subheader("Multi-Circuit Energy Monitoring")

    st.write(
        "Monitor four individual household circuits "
        "and compare their electrical consumption."
    )

    columns = st.columns(4)

    for column, (_, row) in zip(columns, readings.iterrows()):

        column.metric(
            row["Appliance"],
            f'{row["True Power (W)"]:.0f} W',
            f'{row["Current (A)"]:.2f} A'
        )

    st.divider()

    fig = px.bar(
        readings,
        x="Circuit",
        y="True Power (W)",
        color="Appliance",
        title="True Power Comparison"
    )

    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.bar(
        readings,
        x="Circuit",
        y="Apparent Power (VA)",
        color="Appliance",
        title="Apparent Power Comparison"
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("### Circuit Measurement Table")

    st.dataframe(
        readings.round(3),
        hide_index=True,
        use_container_width=True
    )

    st.info(
        "The ADS1115 is a multiplexed ADC with a maximum "
        "data rate of 860 samples/second in total. It is "
        "not suitable for accurate simultaneous four-channel "
        "50 Hz waveform measurements."
    )


# ==========================================================
# 3. ENERGY ANALYTICS
# ==========================================================

elif page == "Energy Analytics":

    st.subheader("Energy Consumption Analytics")

    history = st.session_state.history.copy()

    history["date"] = pd.to_datetime(
        history["timestamp"]
    ).dt.date

    daily = history.groupby(
        ["date", "appliance"],
        as_index=False
    )["energy_kwh"].sum()

    selected = st.multiselect(
        "Select Appliances",
        list(CIRCUITS.values()),
        default=list(CIRCUITS.values())
    )

    filtered = daily[
        daily["appliance"].isin(selected)
    ]

    fig = px.line(
        filtered,
        x="date",
        y="energy_kwh",
        color="appliance",
        markers=True,
        title="Daily Energy Consumption"
    )

    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Energy (kWh)"
    )

    st.plotly_chart(fig, use_container_width=True)

    totals = history.groupby(
        "appliance",
        as_index=False
    )["energy_kwh"].sum()

    left, right = st.columns(2)

    with left:

        st.markdown("### Appliance Energy Distribution")

        fig2 = px.pie(
            totals,
            names="appliance",
            values="energy_kwh",
            hole=0.45
        )

        st.plotly_chart(fig2, use_container_width=True)

    with right:

        st.markdown("### Peak Usage Analysis")

        peak = history.loc[
            history["power_w"].idxmax()
        ]

        st.metric(
            "Highest Recorded Sample",
            f'{peak["power_w"]:.0f} W'
        )

        st.write(f'Appliance: **{peak["appliance"]}**')
        st.write(f'Time: **{peak["timestamp"]}**')

        st.caption("Based on simulated hourly historical data.")

    st.markdown("### Historical Consumption")

    st.dataframe(
        history.tail(50).round(3),
        hide_index=True,
        use_container_width=True
    )


# ==========================================================
# 4. COST ANALYSIS
# ==========================================================

elif page == "Cost Analysis":

    st.subheader("Electricity Cost Analysis")

    st.session_state.tariff = st.number_input(
        "Electricity Tariff (₹ per kWh)",
        min_value=0.0,
        max_value=100.0,
        value=float(st.session_state.tariff),
        step=0.5
    )

    energy = st.number_input(
        "Energy Consumed (kWh)",
        min_value=0.0,
        value=float(total_energy),
        step=0.1
    )

    cost = energy * st.session_state.tariff

    st.metric(
        "Estimated Electricity Bill",
        f"₹{cost:,.2f}"
    )

    st.caption(
        "Simplified estimate. Actual electricity bills "
        "may include slabs, fixed charges, taxes and fees."
    )

    totals = st.session_state.history.groupby(
        "appliance",
        as_index=False
    )["energy_kwh"].sum()

    totals["Estimated Cost (₹)"] = (
        totals["energy_kwh"] * st.session_state.tariff
    )

    fig = px.bar(
        totals,
        x="appliance",
        y="Estimated Cost (₹)",
        color="appliance",
        title="Estimated Cost by Appliance"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        totals.round(2),
        hide_index=True,
        use_container_width=True
    )

    st.markdown("### Energy Saving Recommendations")

    st.write("• Identify unnecessary standby consumption.")
    st.write("• Monitor appliances with high energy usage.")
    st.write("• Shift flexible usage to suitable off-peak tariff periods.")
    st.write("• Review daily and weekly consumption patterns.")


# ==========================================================
# 5. ALERTS AND AUTOMATIONS
# ==========================================================

elif page == "Alerts & Automations":

    st.subheader("Energy Alerts & Automation Center")

    st.warning(
        "This section simulates automation events. "
        "It does not control real appliances or send notifications."
    )

    st.session_state.alerts_enabled = st.toggle(
        "Enable Alert Engine",
        value=st.session_state.alerts_enabled
    )

    standby_threshold = st.number_input(
        "Standby Threshold (VA)",
        min_value=1.0,
        value=120.0
    )

    standby_duration = st.number_input(
        "Standby Duration (Minutes)",
        min_value=1,
        value=30
    )

    peak_threshold = st.number_input(
        "Peak Power Threshold (W)",
        min_value=100.0,
        value=3000.0
    )

    st.markdown("### Simulate Automation Events")

    if st.button("Simulate Standby Alert"):

        if st.session_state.alerts_enabled:

            add_event(
                f"Standby load exceeded {standby_threshold} VA "
                f"for {standby_duration} minutes.",
                "Warning"
            )

            st.warning("Standby alert generated.")

        else:
            st.info("Enable the alert engine first.")

    if st.button("Simulate Washing Machine Completion"):

        add_event(
            "Washing machine power remained below 5 W "
            "for 3 minutes. Cycle may be complete.",
            "Success"
        )

        st.success("Cycle completion event generated.")

    if st.button("Simulate Peak Demand Alert"):

        add_event(
            f"Household power crossed the {peak_threshold} W limit.",
            "Warning"
        )

        st.warning("Peak demand event generated.")

    st.markdown("### Automation Event History")

    if st.session_state.events:

        st.dataframe(
            pd.DataFrame(st.session_state.events),
            hide_index=True,
            use_container_width=True
        )

    else:
        st.info("No automation events have been generated yet.")


# ==========================================================
# 6. INTELLIGENT INSIGHTS
# ==========================================================

elif page == "Intelligent Insights":

    st.subheader("Intelligent Energy Insights")

    st.write(
        "Rule-based observations identify consumption "
        "patterns and possible unusual energy usage."
    )

    history = st.session_state.history

    averages = history.groupby(
        "appliance"
    )["power_w"].mean().sort_values(ascending=False)

    st.metric(
        "Highest Average Consumption",
        averages.index[0],
        f"{averages.iloc[0]:.0f} W"
    )

    current = readings.set_index("Appliance")["True Power (W)"]

    insights = []

    for appliance in CIRCUITS.values():

        now = float(current.get(appliance, 0))
        baseline = float(averages.get(appliance, 0))

        ratio = now / baseline if baseline else 0

        if ratio > 1.5:
            observation = "Above historical baseline"
            status = "Review"

        elif ratio < 0.5:
            observation = "Below historical baseline"
            status = "Normal variation"

        else:
            observation = "Within expected range"
            status = "Normal"

        insights.append({
            "Appliance": appliance,
            "Current Power (W)": now,
            "Average Power (W)": baseline,
            "Current / Average": ratio,
            "Observation": observation,
            "Status": status
        })

    st.markdown("### Consumption Comparison")

    st.dataframe(
        pd.DataFrame(insights).round(2),
        hide_index=True,
        use_container_width=True
    )

    st.markdown("### Recommendations")

    st.write("• Investigate appliances with sustained abnormal consumption.")
    st.write("• Check overnight lighting and standby loads.")
    st.write("• Maintain filters and motors when unusual consumption persists.")
    st.write("• Compare current usage with historical baselines.")

    st.caption(
        "These are rule-based insights, not machine-learning "
        "fault diagnoses or guaranteed energy savings."
    )


# ==========================================================
# 7. METERING AND CALIBRATION
# ==========================================================

elif page == "Metering & Calibration":

    st.subheader("Electrical Metering & Calibration")

    st.write(
        "Understand current, voltage, apparent power, "
        "true power, power factor and sensor calibration."
    )

    st.markdown("### Electrical Measurements")

    st.dataframe(
        readings[[
            "Circuit",
            "Appliance",
            "Voltage (V)",
            "Current (A)",
            "Apparent Power (VA)",
            "True Power (W)",
            "Power Factor"
        ]].round(3),
        hide_index=True,
        use_container_width=True
    )

    st.markdown("### Calibration Calculator")

    col1, col2 = st.columns(2)

    with col1:

        reference_current = st.number_input(
            "Reference Current (A)",
            min_value=0.001,
            value=4.35,
            step=0.1
        )

    with col2:

        adc_counts = st.number_input(
            "ADC RMS Counts",
            min_value=1.0,
            value=870.0,
            step=10.0
        )

    calibration = reference_current / adc_counts

    st.metric(
        "Calibration Factor",
        f"{calibration:.6f} A/count"
    )

    st.caption(
        "Illustrative calculation only. Actual calibration "
        "depends on the specific sensor, analog front-end and ADC."
    )

    st.markdown("### Hardware Upgrade Options")

    st.info(
        "ADS1115 is a 16-bit ADC with four single-ended "
        "inputs and a maximum data rate of 860 samples/second."
    )

    st.info(
        "For accurate true power and energy measurement, "
        "use a suitable certified energy meter with documented "
        "register mapping and qualified installation."
    )


# ==========================================================
# 8. MQTT AND DEVICE MONITOR
# ==========================================================

elif page == "MQTT & Device Monitor":

    st.subheader("MQTT Communication & Device Monitor")

    st.write(
        "Preview the telemetry JSON structure that an ESP32 "
        "node could publish to an MQTT broker."
    )

    payload = {
        "schema": "v1",
        "node": "node1",
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "circuits": {}
    }

    for _, row in readings.iterrows():

        payload["circuits"][row["Circuit"].lower()] = {
            "appliance": row["Appliance"],
            "voltage_v": round(float(row["Voltage (V)"]), 2),
            "current_a": round(float(row["Current (A)"]), 3),
            "apparent_va": round(float(row["Apparent Power (VA)"]), 2),
            "power_w": round(float(row["True Power (W)"]), 2),
            "power_factor": round(float(row["Power Factor"]), 3),
            "energy_today_kwh": round(float(row["Energy Today (kWh)"]), 3)
        }

    st.markdown("### MQTT JSON Payload")

    st.code(
        json.dumps(payload, indent
