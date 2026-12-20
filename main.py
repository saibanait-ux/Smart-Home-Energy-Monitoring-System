
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import json
from datetime import datetime

# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Smart Home Energy Monitor",
    page_icon="⚡",
    layout="wide"
)

# =====================================================
# STYLING
# =====================================================

st.markdown("""
<style>
.stApp {
    background: #f3f6fb;
}
.block-container {
    padding-top: 1.5rem;
    max-width: 1450px;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e3eaf3;
    border-radius: 12px;
    padding: 14px;
}
[data-testid="stMetricValue"] {
    color: #1478d4;
}
[data-testid="stSidebar"] {
    background: #eaf0f8;
}
.hero {
    background: linear-gradient(120deg, #102c50, #1769ae);
    padding: 25px;
    border-radius: 16px;
    color: white;
    margin-bottom: 20px;
}
.hero h2 {
    color: white;
}
.hero p {
    color: #dbeafe;
}
.room {
    background: linear-gradient(145deg, white, #eaf2ff);
    border: 2px solid #d4e1f0;
    border-radius: 14px;
    padding: 18px;
    min-height: 145px;
    margin-bottom: 12px;
}
.room h4 {
    color: #193b61;
}
.device-on {
    display: inline-block;
    background: #d9f8e9;
    color: #087b49;
    padding: 7px;
    border-radius: 8px;
    margin: 3px;
    font-size: 12px;
}
.device-off {
    display: inline-block;
    background: #e8edf4;
    color: #607086;
    padding: 7px;
    border-radius: 8px;
    margin: 3px;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# APPLIANCE CONFIGURATION
# =====================================================

APPLIANCES = {
    "AC": {
        "name": "Air Conditioner",
        "room": "Bedroom",
        "icon": "❄️",
        "power": 1400
    },
    "FAN": {
        "name": "Ceiling Fan",
        "room": "Living Room",
        "icon": "🌀",
        "power": 70
    },
    "LIGHT": {
        "name": "Smart Lights",
        "room": "Living Room",
        "icon": "💡",
        "power": 90
    },
    "TV": {
        "name": "Smart Television",
        "room": "Living Room",
        "icon": "📺",
        "power": 120
    },
    "FRIDGE": {
        "name": "Refrigerator",
        "room": "Kitchen",
        "icon": "🧊",
        "power": 160
    },
    "WASH": {
        "name": "Washing Machine",
        "room": "Utility",
        "icon": "🧺",
        "power": 500
    }
}

ROOMS = {
    "Bedroom": "🛏️",
    "Living Room": "🛋️",
    "Kitchen": "🍳",
    "Utility": "🧺"
}

# =====================================================
# SESSION STATE
# =====================================================

if "devices" not in st.session_state:
    st.session_state.devices = {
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

if "automation" not in st.session_state:
    st.session_state.automation = True

if "history" not in st.session_state:
    st.session_state.history = None

# =====================================================
# HELPER FUNCTIONS
# =====================================================

def record_event(message, level="INFO"):
    st.session_state.events.insert(0, {
        "Time": datetime.now(),
        "Level": level,
        "Message": message
    })
    st.session_state.events = st.session_state.events[:100]


def get_readings():
    records = []

    for device_id, item in APPLIANCES.items():
        if st.session_state.devices[device_id]:
            power = np.random.uniform(
                item["power"] * 0.85,
                item["power"] * 1.15
            )
        else:
            power = np.random.uniform(0.5, 2)

        voltage = np.random.normal(230, 1.5)
        pf = np.random.uniform(0.85, 0.99)
        apparent = power / pf
        current = apparent / voltage

        records.append({
            "Device ID": device_id,
            "Appliance": item["name"],
            "Room": item["room"],
            "Power (W)": round(power, 2),
            "Voltage (V)": round(voltage, 2),
            "Current (A)": round(current, 3),
            "Apparent Power (VA)": round(apparent, 2),
            "Power Factor": round(pf, 2),
            "Status": "ON" if st.session_state.devices[device_id] else "OFF",
            "Timestamp": datetime.now()
        })

    return pd.DataFrame(records)


def generate_history():
    records = []
    times = pd.date_range(
        end=datetime.now(),
        periods=168,
        freq="h"
    )

    for timestamp in times:
        for device_id, item in APPLIANCES.items():
            hour = timestamp.hour
            factor = 0.7

            if device_id == "AC":
                factor = 1.0 if 12 <= hour <= 22 else 0.2
            elif device_id == "LIGHT":
                factor = 1.0 if hour >= 18 or hour <= 6 else 0.3
            elif device_id == "WASH":
                factor = 0.8 if 9 <= hour <= 11 else 0.05
            elif device_id == "FRIDGE":
                factor = 0.8
            elif device_id == "FAN":
                factor = 0.8 if 10 <= hour <= 23 else 0.3

            power = item["power"] * factor * np.random.uniform(0.8, 1.2)

            records.append({
                "Timestamp": timestamp,
                "Device ID": device_id,
                "Appliance": item["name"],
                "Room": item["room"],
                "Power (W)": round(power, 2),
                "Energy (kWh)": round(power / 1000, 4)
            })

    return pd.DataFrame(records)


def calculate_cost(energy):
    return energy * st.session_state.tariff


def build_payload(row):
    return {
        "device_id": row["Device ID"],
        "appliance": row["Appliance"],
        "room": row["Room"],
        "timestamp": datetime.now().isoformat(),
        "voltage": row["Voltage (V)"],
        "current": row["Current (A)"],
        "power": row["Power (W)"],
        "power_factor": row["Power Factor"],
        "status": row["Status"]
    }


# =====================================================
# INITIAL DATA
# =====================================================

if st.session_state.history is None:
    st.session_state.history = generate_history()

readings = get_readings()
history = st.session_state.history.copy()

total_power = readings["Power (W)"].sum()
hourly_energy = total_power / 1000
hourly_cost = calculate_cost(hourly_energy)

active_devices = sum(st.session_state.devices.values())

# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("⚡ Smart Home")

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

st.session_state.tariff = st.sidebar.number_input(
    "Electricity Tariff (₹/kWh)",
    min_value=0.0,
    max_value=100.0,
    value=float(st.session_state.tariff),
    step=0.5
)

st.sidebar.divider()

st.sidebar.metric(
    "Active Appliances",
    f"{active_devices}/6"
)

st.sidebar.caption("Version 2.1 | Simulated Prototype")

# =====================================================
# COMMON HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <h2>⚡ Smart Home Energy Monitoring System</h2>
    <p>Monitor your home. Understand your energy.
    Build a smarter and more sustainable future.</p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# HOME SETUP
# =====================================================

if page == "🏠 Home Setup":

    st.subheader("🏡 Welcome to Your Smart Home")

    st.write(
        "Explore your rooms, operate simulated appliances "
        "and monitor household energy."
    )

    a, b, c, d = st.columns(4)

    a.metric("Current Power", f"{total_power:,.0f} W")
    b.metric("Hourly Energy", f"{hourly_energy:.3f} kWh")
    c.metric("Hourly Cost", f"₹{hourly_cost:.2f}")
    d.metric("Active Devices", f"{active_devices}/6")

    st.divider()

    st.markdown("### 🏠 Interactive Home Layout")

    room_columns = st.columns(2)

    for index, (room, room_icon) in enumerate(ROOMS.items()):
        room_devices = []

        for device_id, item in APPLIANCES.items():
            if item["room"] == room:
                is_on = st.session_state.devices[device_id]
                css = "device-on" if is_on else "device-off"
                status = "ON" if is_on else "OFF"

                room_devices.append(
                    f'<span class="{css}">'
                    f'{item["icon"]} {item["name"]}: {status}'
                    f'</span>'
                )

        room_html = (
            f'<div class="room"><h4>{room_icon} {room}</h4>'
            + "".join(room_devices)
            + "</div>"
        )

        with room_columns[index % 2]:
            st.markdown(room_html, unsafe_allow_html=True)

    st.divider()

    st.markdown("### 🎛️ Appliance Control Center")

    control_columns = st.columns(2)

    for index, (device_id, item) in enumerate(APPLIANCES.items()):
        with control_columns[index % 2]:

            st.markdown(
                f"#### {item['icon']} {item['name']}"
            )

            new_status = st.toggle(
                f"Switch {item['name']}",
                value=st.session_state.devices[device_id],
                key=f"home_{device_id}"
            )

            if new_status != st.session_state.devices[device_id]:
                st.session_state.devices[device_id] = new_status
                record_event(
                    f"{item['name']} switched {'ON' if new_status else 'OFF'}."
                )
                st.rerun()

    st.divider()

    st.markdown("### ⚡ Household Load Monitor")

    left, right = st.columns(2)

    with left:
        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=total_power,
                number={"suffix": " W"},
                title={"text": "Current Household Load"},
                gauge={
                    "axis": {"range": [0, 2500]},
                    "bar": {"color": "#1685d8"},
                    "steps": [
                        {"range": [0, 1250], "color": "#d9f4e6"},
                        {"range": [1250, 2000], "color": "#fff0c9"},
                        {"range": [2000, 2500], "color": "#ffdddd"}
                    ]
                }
            )
        )

        gauge.update_layout(height=280)
        st.plotly_chart(gauge, use_container_width=True)

    with right:
        st.metric("Estimated Daily Cost", f"₹{hourly_cost * 24:.2f}")
        st.metric("Estimated Monthly Cost", f"₹{hourly_cost * 24 * 30:.2f}")
        st.metric("Configured Load Limit", "2500 W")

        if total_power > 2500:
            st.error("Household load exceeds the configured limit.")
        elif total_power > 2000:
            st.warning("Household load is approaching the configured limit.")
        else:
            st.success("Household load is within the configured limit.")

    st.markdown("### 📊 Appliance Power Consumption")

    fig = px.bar(
        readings,
        x="Appliance",
        y="Power (W)",
        color="Room",
        text="Power (W)",
        title="Current Simulated Power by Appliance"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "This is a software simulation. Appliance switches do not "
        "operate physical devices, and readings are simulated."
    )

# =====================================================
# OVERVIEW
# =====================================================

elif page == "📊 Overview":

    st.subheader("Household Energy Overview")

    a, b, c, d = st.columns(4)

    a.metric("Current Power", f"{total_power:.0f} W")
    b.metric("Hourly Energy", f"{hourly_energy:.3f} kWh")
    c.metric("Hourly Cost", f"₹{hourly_cost:.2f}")
    d.metric("Active Appliances", f"{active_devices}/6")

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            readings,
            x="Appliance",
            y="Power (W)",
            color="Appliance",
            title="Appliance Power Consumption"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.pie(
            readings,
            names="Appliance",
            values="Power (W)",
            hole=0.5,
            title="Power Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(readings, use_container_width=True, hide_index=True)

# =====================================================
# MULTI-CIRCUIT MONITORING
# =====================================================

elif page == "🔌 Multi-Circuit Monitoring":

    st.subheader("Multi-Circuit Monitoring")

    for device_id, item in APPLIANCES.items():

        row = readings[readings["Device ID"] == device_id].iloc[0]

        with st.expander(f"{item['icon']} {item['name']}"):

            a, b, c = st.columns(3)

            a.metric("Power", f"{row['Power (W)']:.2f} W")
            b.metric("Voltage", f"{row['Voltage (V)']:.2f} V")
            c.metric("Current", f"{row['Current (A)']:.3f} A")

            st.write(f"Room: {item['room']}")
            st.write(f"Power Factor: {row['Power Factor']}")
            st.write(f"Status: {row['Status']}")

            status = st.toggle(
                f"Simulate {item['name']}",
                value=st.session_state.devices[device_id],
                key=f"monitor_{device_id}"
            )

            if status != st.session_state.devices[device_id]:
                st.session_state.devices[device_id] = status
                record_event(f"{item['name']} status changed.")
                st.rerun()

# =====================================================
# ENERGY ANALYTICS
# =====================================================

elif page == "📈 Energy Analytics":

    st.subheader("Energy Consumption Analytics")

    historical = history.copy()
    historical["Date"] = historical["Timestamp"].dt.date

    daily = (
        historical.groupby("Date")["Energy (kWh)"]
        .sum()
        .reset_index()
    )

    a, b = st.columns(2)

    a.metric(
        "Historical Energy",
        f"{historical['Energy (kWh)'].sum():.2f} kWh"
    )

    b.metric(
        "Average Hourly Energy",
        f"{historical['Energy (kWh)'].mean():.3f} kWh"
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
        title="Appliance-wise Energy Consumption"
    )

    st.plotly_chart(fig, use_container_width=True)

    hourly = (
        historical.groupby(historical["Timestamp"].dt.hour)
        ["Energy (kWh)"]
        .mean()
        .reset_index()
    )

    hourly.columns = ["Hour", "Average Energy (kWh)"]

    fig = px.area(
        hourly,
        x="Hour",
        y="Average Energy (kWh)",
        title="Hourly Usage Pattern"
    )

    st.plotly_chart(fig, use_container_width=True)

# =====================================================
# COST ANALYSIS
# =====================================================

elif page == "💰 Cost Analysis":

    st.subheader("Electricity Cost Analysis")

    historical = history.copy()

    total_energy = historical["Energy (kWh)"].sum()
    total_cost = calculate_cost(total_energy)

    daily_energy = (
        historical.groupby(historical["Timestamp"].dt.date)
        ["Energy (kWh)"].sum()
    )

    average_daily = daily_energy.mean()
    monthly_energy = average_daily * 30
    monthly_cost = calculate_cost(monthly_energy)

    a, b, c = st.columns(3)

    a.metric("Historical Energy", f"{total_energy:.2f} kWh")
    b.metric("Historical Cost", f"₹{total_cost:.2f}")
    c.metric("Estimated Monthly Cost", f"₹{monthly_cost:.2f}")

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
        title="Monthly Cost Projection"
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

    st.caption("Cost estimates use simulated data and one electricity tariff.")

# =====================================================
# ALERTS AND AUTOMATIONS
# =====================================================

elif page == "🚨 Alerts & Automations":

    st.subheader("Alerts & Automation Center")

    st.session_state.automation = st.toggle(
        "Enable simulated automation monitoring",
        value=st.session_state.automation
    )

    alerts = []

    if total_power > 2500:
        alerts.append(("HIGH", "Household power consumption is high."))

    for _, row in readings.iterrows():
        if row["Power (W)"] > 1500:
            alerts.append((
                "WARNING",
                f"{row['Appliance']} has high power consumption."
            ))

    if not alerts:
        st.success("No unusual energy consumption detected.")

    for level, message in alerts:
        if level == "HIGH":
            st.error(message)
        else:
            st.warning(message)

    st.divider()

    rules = pd.DataFrame([
        ["High power", "Total load above 2500 W", "Generate alert"],
        ["Appliance monitoring", "Individual power above 1500 W", "Generate warning"],
        ["Energy awareness", "Review usage pattern", "Show recommendations"]
    ], columns=["Rule", "Condition", "Action"])

    st.dataframe(rules, use_container_width=True, hide_index=True)

    if st.button("Run Automation Check"):

        if st.session_state.automation:
            for level, message in alerts:
                record_event(message, level)

            if not alerts:
                record_event("No unusual energy usage detected.")

            st.success("Automation check completed.")
        else:
            st.warning("Automation monitoring is disabled.")

    st.markdown("### Event Log")

    if st.session_state.events:
        st.dataframe(
            pd.DataFrame(st.session_state.events),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No events recorded.")

# =====================================================
# INTELLIGENT INSIGHTS
# =====================================================

elif page == "🧠 Intelligent Insights":

    st.subheader("Intelligent Energy Insights")

    appliance_energy = (
        history.groupby("Appliance")["Energy (kWh)"]
        .sum()
        .sort_values(ascending=False)
    )
