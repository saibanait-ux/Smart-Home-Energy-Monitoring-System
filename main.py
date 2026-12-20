
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import json
from datetime import datetime, timedelta

# ==========================================================
# SMART HOME ENERGY MONITORING SYSTEM - VERSION 2.0
# ==========================================================

st.set_page_config(
    page_title="Smart Home Energy Monitor",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# DESIGN
# ==========================================================

st.markdown("""
<style>
.stApp {
    background: #f3f6fb;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 13px;
    padding: 15px;
}
[data-testid="stMetricValue"] {
    color: #1478d4;
}
[data-testid="stSidebar"] {
    background: #edf2f9;
}
.room {
    border: 2px solid #d4deed;
    border-radius: 14px;
    padding: 15px;
    min-height: 145px;
    background: linear-gradient(145deg, #ffffff, #edf4ff);
    margin-bottom: 12px;
}
.room h4 {
    margin: 0 0 10px 0;
    color: #203754;
}
.room-device {
    display: inline-block;
    padding: 7px 10px;
    margin: 4px;
    border-radius: 9px;
    background: #e7effb;
    color: #24476d;
    font-size: 13px;
}
.room-device.on {
    background: #d9f8e9;
    color: #087c48;
}
.hero {
    background: linear-gradient(120deg, #102b50, #1765a7);
    border-radius: 17px;
    padding: 24px;
    color: white;
    margin-bottom: 18px;
}
.hero h2 {
    color: white;
    margin-bottom: 5px;
}
.hero p {
    color: #dbeafe;
}
.section-heading {
    color: #183452;
    font-weight: 700;
    margin-top: 12px;
}
.device-card {
    background: white;
    border: 1px solid #e4eaf2;
    border-radius: 12px;
    padding: 13px;
    margin-bottom: 10px;
}
.small-muted {
    color: #718096;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)

# ==========================================================
# APPLIANCES
# ==========================================================

APPLIANCES = {
    "AC": {
        "name": "Air Conditioner",
        "room": "Bedroom",
        "icon": "❄️",
        "base": 1400
    },
    "FAN": {
        "name": "Ceiling Fan",
        "room": "Living Room",
        "icon": "🌀",
        "base": 70
    },
    "LIGHT": {
        "name": "Smart Lights",
        "room": "Living Room",
        "icon": "💡",
        "base": 90
    },
    "TV": {
        "name": "Smart Television",
        "room": "Living Room",
        "icon": "📺",
        "base": 120
    },
    "FRIDGE": {
        "name": "Refrigerator",
        "room": "Kitchen",
        "icon": "🧊",
        "base": 160
    },
    "WASH": {
        "name": "Washing Machine",
        "room": "Utility",
        "icon": "🧺",
        "base": 500
    }
}

ROOMS = ["Bedroom", "Living Room", "Kitchen", "Utility"]

# ==========================================================
# SESSION STATE
# ==========================================================

if "device_status" not in st.session_state:
    st.session_state.device_status = {
        "AC": True,
        "FAN": True,
        "LIGHT": True,
        "TV": False,
        "FRIDGE": True,
        "WASH": False
    }

if "tariff" not in st.session_state:
    st.session_state.tariff = 8.0

if "events" not in st.session_state:
    st.session_state.events = []

if "history" not in st.session_state:
    st.session_state.history = None

if "automation_enabled" not in st.session_state:
    st.session_state.automation_enabled = True

# ==========================================================
# HELPERS
# ==========================================================

def add_event(message, level="INFO"):
    st.session_state.events.insert(0, {
        "Timestamp": datetime.now(),
        "Level": level,
        "Message": message
    })
    st.session_state.events = st.session_state.events[:100]


def appliance_power(device_id):
    item = APPLIANCES[device_id]

    if not st.session_state.device_status[device_id]:
        return float(np.random.uniform(0.5, 2.0))

    base = item["base"]

    if device_id == "AC":
        return float(np.random.uniform(base * 0.75, base * 1.15))

    if device_id == "WASH":
        return float(np.random.uniform(base * 0.6, base * 1.3))

    return float(np.random.uniform(base * 0.85, base * 1.15))


def current_readings():
    rows = []

    for device_id, item in APPLIANCES.items():
        power = appliance_power(device_id)
        voltage = float(np.random.normal(230, 1.8))
        pf = float(np.random.uniform(0.85, 0.99))
        apparent = power / pf
        current = apparent / voltage

        rows.append({
            "Device ID": device_id,
            "Appliance": item["name"],
            "Room": item["room"],
            "Power (W)": round(power, 2),
            "Voltage (V)": round(voltage, 2),
            "Current (A)": round(current, 3),
            "Apparent Power (VA)": round(apparent, 2),
            "Power Factor": round(pf, 2),
            "Status": "ON" if st.session_state.device_status[device_id] else "OFF",
            "Timestamp": datetime.now()
        })

    return pd.DataFrame(rows)


def make_history():
    records = []
    end = datetime.now()
    timestamps = pd.date_range(
        end=end,
        periods=7 * 24,
        freq="h"
    )

    for timestamp in timestamps:
        for device_id, item in APPLIANCES.items():

            hour = timestamp.hour
            base = item["base"]

            if device_id == "AC":
                factor = 1.0 if 11 <= hour <= 22 else 0.2
            elif device_id == "LIGHT":
                factor = 1.0 if hour >= 18 or hour <= 6 else 0.35
            elif device_id == "WASH":
                factor = 0.8 if 9 <= hour <= 11 else 0.05
            elif device_id == "FRIDGE":
                factor = 0.8
            elif device_id == "FAN":
                factor = 0.8 if 10 <= hour <= 23 else 0.3
            else:
                factor = 0.7 if 17 <= hour <= 23 else 0.3

            power = base * factor * np.random.uniform(0.8, 1.2)

            records.append({
                "Timestamp": timestamp,
                "Device ID": device_id,
                "Appliance": item["name"],
                "Room": item["room"],
                "Power (W)": round(power, 2),
                "Energy (kWh)": round(power / 1000, 4)
            })

    return pd.DataFrame(records)


if st.session_state.history is None:
    st.session_state.history = make_history()


def cost(energy):
    return energy * st.session_state.tariff


def json_export(data):
    return json.dumps(data, indent=4, default=str)


# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.markdown("## ⚡ Smart Home")
st.sidebar.caption("Energy Monitoring Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home Setup",
        "📊 Overview",
        "🔌 Multi-Circuit Monitoring",
        "📈 Energy Analytics",
        "💰 Cost Analysis",
        "🚨 Alerts & Automations",
        "🧠 Intelligent Insights",
        "⚙️ Metering & Calibration",
        "📡 MQTT & Device Monitor",
        "🗂️ Historical Data",
        "ℹ️ Deployment & About"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("Electricity Settings")

st.session_state.tariff = st.sidebar.number_input(
    "Tariff (₹ / kWh)",
    min_value=0.0,
    max_value=100.0,
    value=float(st.session_state.tariff),
    step=0.5
)

st.sidebar.divider()

active_count = sum(st.session_state.device_status.values())

st.sidebar.metric(
    "Active Appliances",
    f"{active_count}/{len(APPLIANCES)}"
)

st.sidebar.caption("Version 2.0 | Simulated IoT prototype")

# ==========================================================
# GLOBAL DATA
# ==========================================================

data = current_readings()
total_power = float(data["Power (W)"].sum())
hourly_energy = total_power / 1000
hourly_cost = cost(hourly_energy)
history = st.session_state.history.copy()

# ==========================================================
# COMMON HEADER
# ==========================================================

st.markdown("""
<div class="hero">
    <h2>⚡ Smart Home Energy Monitoring</h2>
    <p>Monitor appliances, understand energy consumption
    and explore smarter household energy management.</p>
</div>
""", unsafe_allow_html=True)

# ==========================================================
# HOME SETUP - LANDING PAGE
# ==========================================================

if page == "🏠 Home Setup":

    st.subheader("🏡 Your Smart Home")

    st.write(
        "Explore your home, control simulated appliances and "
        "monitor household energy consumption."
    )

    # LIVE METRICS

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Current Load", f"{total_power:,.0f} W")
    c2.metric("Current (approx.)", f"{total_power / 230:.2f} A")
    c3.metric("Hourly Energy", f"{hourly_energy:.3f} kWh")
    c4.metric("Active Devices", f"{active_count}/6")

    st.divider()

    # HOUSE VISUALIZATION

    st.markdown("### 🏠 Interactive Home Layout")

    st.caption(
        "The room indicators reflect the current simulated appliance status."
    )

    room_icons = {
        "Bedroom": "🛏️",
        "Living Room": "🛋️",
        "Kitchen": "🍳",
        "Utility": "🧺"
    }

    room_columns = st.columns(2)

    for index, room in enumerate(ROOMS):

        room_devices = [
            (device_id, item)
            for device_id, item in APPLIANCES.items()
            if item["room"] == room
        ]

        device_html = ""

        for device_id, item in room_devices:
            status = st.session_state.device_status[device_id]
            css_class = "on" if status else ""
            status_text = "ON" if status else "OFF"

            device_html += (
                f'<span class="room-device {css_class}">'
                f'{item["icon"]} {item["name"]}: {status_text}'
                f'</span>'
            )

        room_html = f"""
        <div class="room">
            <h4>{room_icons[room]} {room}</h4>
            {device_html}
        </div>
        """

        with room_columns[index % 2]:
            st.markdown(room_html, unsafe_allow_html=True)

    st.divider()

    # APPLIANCE CONTROLS

    st.markdown("### 🎛️ Appliance Control Center")

    st.caption(
        "Switch appliances ON or OFF to see how the simulated energy "
        "consumption changes."
    )

    control_columns = st.columns(2)

    for index, (device_id, item) in enumerate(APPLIANCES.items()):

        with control_columns[index % 2]:

            st.markdown(
                f"#### {item['icon']} {item['name']}"
            )

            new_status = st.toggle(
                f"{item['room']} control",
                value=st.session_state.device_status[device_id],
                key=f"home_control_{device_id}"
            )

            if new_status != st.session_state.device_status[device_id]:

                st.session_state.device_status[device_id] = new_status

                add_event(
                    f"{item['name']} switched {'ON' if new_status else 'OFF'}.",
                    "INFO"
                )

                st.rerun()

    st.divider()

    # ENERGY GAUGE AND METRICS

    st.markdown("### ⚡ Household Energy Status")

    left, right = st.columns([1, 1])

    with left:

        power_limit = 2500

        gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=total_power,
            number={"suffix": " W"},
            title={"text": "Current Household Load"},
            gauge={
                "axis": {"range": [0, power_limit]},
                "bar": {"color": "#1685d8"},
                "steps": [
                    {"range": [0, 1250], "color": "#d9f4e6"},
                    {"range": [1250, 2000], "color": "#fff0c9"},
                    {"range": [2000, 2500], "color": "#ffdddd"}
                ],
                "threshold": {
                    "line": {"color": "red", "width": 4},
                    "value": power_limit
                }
            }
        ))

        gauge.update_layout(height=280, margin=dict(t=60, b=15))

        st.plotly_chart(gauge, use_container_width=True)

    with right:

        st.metric("Estimated Hourly Cost", f"₹{hourly_cost:.2f}")

        st.metric(
            "Estimated Daily Cost",
            f"₹{hourly_cost * 24:.2f}"
        )

        st.metric(
            "Power Limit",
            f"{power_limit} W"
        )

        if total_power > power_limit:
            st.error("High household load detected.")
        elif total_power > 2000:
            st.warning("Household load is approaching the configured limit.")
        else:
            st.success("Household load is within the configured limit.")

    st.divider()

    # APPLIANCE POWER CHART

    st.markdown("### 📊 Appliance Power Consumption")

    fig = px.bar(
        data,
        x="Appliance",
        y="Power (W)",
        color="Room",
        text="Power (W)",
        title="Current Simulated Appliance Power"
    )

    fig.update_layout(xaxis_title="", yaxis_title="Power (W)")

    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "This Home Setup is an interactive software simulation. "
        "The switches do not control real appliances, and readings "
        "are not from connected ESP32 sensors."
    )

# ==========================================================
# OVERVIEW
# ==========================================================

elif page == "📊 Overview":

    st.subheader("Household Energy Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Current Power", f"{total_power:,.0f} W")
    c2.metric("Hourly Energy", f"{hourly_energy:.3f} kWh")
    c3.metric("Hourly Cost", f"₹{hourly_cost:.2f}")
    c4.metric("Active Devices", f"{active_count}/6")

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            data,
            x="Appliance",
            y="Power (W)",
            color="Appliance",
            title="Appliance Power"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.pie(
            data,
            names="Appliance",
            values="Power (W)",
            hole=0.5,
            title="Power Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(data, use_container_width=True, hide_index=True)

# ==========================================================
# MULTI-CIRCUIT MONITORING
# ==========================================================

elif page == "🔌 Multi-Circuit Monitoring":

    st.subheader("Multi-Circuit Monitoring")

    for device_id, item in APPLIANCES.items():

        row = data[data["Device ID"] == device_id].iloc[0]

        with st.expander(
            f"{item['icon']} {item['name']} — {item['room']}"
        ):

            c1, c2, c3 = st.columns(3)

            c1.metric("Power", f'{row["Power (W)"]:.2f} W')
            c2.metric("Voltage", f'{row["Voltage (V)"]:.2f} V')
            c3.metric("Current", f'{row["Current (A)"]:.3f} A')

            st.write(f"Power Factor: {row['Power Factor']}")
            st.write(f"Status: {row['Status']}")

            new_status = st.toggle(
                f"Simulate {item['name']}",
                value=st.session_state.device_status[device_id],
                key=f"monitor_{device_id}"
            )

            if new_status != st.session_state.device_status[device_id]:
                st.session_state.device_status[device_id] = new_status
                add_event(f"{item['name']} status changed.")
                st.rerun()

# ==========================================================
# ENERGY ANALYTICS
# ==========================================================

elif page == "📈 Energy Analytics":

    st.subheader("Energy Consumption Analytics")

    historical = history.copy()
    historical["Date"] = historical["Timestamp"].dt.date

    daily = (
        historical.groupby("Date")["Energy (kWh)"]
        .sum()
        .reset_index()
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Historical Energy",
        f'{historical["Energy (kWh)"].sum():.2f} kWh'
    )

    c2.metric(
        "Average Hourly Energy",
        f'{historical["Energy (kWh)"].mean():.3f} kWh'
    )

    fig = px.line(
        daily,
        x="Date",
        y="Energy (kWh)",
        markers=True,
        title="Daily Energy Consumption"
    )

    st.plotly_chart(fig, use_container_width=True)

    appliance_energy = (
        historical.groupby("Appliance")["Energy (kWh)"]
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

    st.plotly_chart(fig, use_container_width=True)

    hourly = (
        historical.groupby(historical["Timestamp"].dt.hour)["Energy (kWh)"]
        .mean()
        .reset_index()
    )

    hourly.columns = ["Hour", "Average Energy (kWh)"]

    fig = px.area(
        hourly,
        x="Hour",
        y="Average Energy (kWh)",
        title="Average Hourly Usage Pattern"
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================================
# COST ANALYSIS
# ==========================================================

elif page == "💰 Cost Analysis":

    st.subheader("Electricity Cost Analysis")

    historical = history.copy()

    total_energy = historical["Energy (kWh)"].sum()
    total_cost = cost(total_energy)

    daily_energy = (
        historical.groupby(historical["Timestamp"].dt.date)
        ["Energy (kWh)"].sum()
    )

    average_daily = daily_energy.mean()
    monthly_energy = average_daily * 30
    monthly_cost = cost(monthly_energy)

    c1, c2, c3 = st.columns(3)

    c1.metric("Historical Energy", f"{total_energy:.2f} kWh")
    c2.metric("Historical Cost", f"₹{total_cost:.2f}")
    c3.metric("Estimated Monthly Cost", f"₹{monthly_cost:.2f}")

    days = np.arange(1, 31)

    projection = pd.DataFrame({
        "Day": days,
        "Estimated Cost (₹)": days * average_daily * st.session_state.tariff
    })

    fig = px.line(
        projection,
        x="Day",
        y="Estimated Cost (₹)",
        markers=True,
        title="Monthly Electricity Cost Projection"
    )

    st.plotly_chart(fig, use_container_width=True)

    appliance_cost = (
        historical.groupby("Appliance")["Energy (kWh)"]
        .sum()
        .reset_index()
    )

    appliance_cost["Estimated Cost (₹)"] = (
        appliance_cost["Energy (kWh)"] * st.session_state.tariff
    )

    st.dataframe(appliance_cost, use_container_width=True, hide_index=True)

    st.caption(
        "Estimates use simulated energy data and a single tariff. "
        "Actual bills may include additional charges and tariff slabs."
    )

# ==========================================================
# ALERTS AND AUTOMATIONS
# ==========================================================

elif page == "🚨 Alerts & Automations":

    st.subheader("Alerts & Automation Center")

    st.session_state.automation_enabled = st.toggle(
        "Enable simulated automation monitoring",
        value=st.session_state.automation_enabled
    )

    alerts = []

    if total_power > 2500:
        alerts.append(("HIGH", "Household power consumption is high."))

    for _, row in data.iterrows():
        if row["Power (W)"] > 1500:
            alerts.append((
                "WARNING",
                f"{row['Appliance']} has high power consumption."
            ))

    if not alerts:
        
