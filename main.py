
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import json
import time
from datetime import datetime, timedelta

# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Smart Home Energy Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. GLOBAL DESIGN
# =========================================================

st.markdown("""
<style>
.stApp {
    background: #f2f5fa;
    color: #182b45;
}
.block-container {
    max-width: 1500px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}
[data-testid="stSidebar"] {
    background: #e8eef7;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e1e8f1;
    border-radius: 13px;
    padding: 14px;
    box-shadow: 0 2px 8px rgba(20,50,90,.04);
}
[data-testid="stMetricValue"] {
    color: #126bc0;
}
.hero {
    background: linear-gradient(120deg,#102b4c,#176bb4,#2395cf);
    color: white;
    padding: 25px;
    border-radius: 18px;
    margin-bottom: 22px;
    box-shadow: 0 8px 22px rgba(20,65,110,.14);
}
.hero h1 {
    color: white;
    font-size: 30px;
    margin: 0;
}
.hero p {
    color: #dceeff;
    margin-bottom: 0;
    font-size: 15px;
}
.section-card {
    background: white;
    border: 1px solid #e0e8f2;
    border-radius: 15px;
    padding: 17px;
    margin-bottom: 12px;
}
.small-muted {
    color: #6c7c91;
    font-size: 13px;
}
.status-on {
    color: #07834d;
    background: #dcf8e9;
    padding: 5px 10px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 12px;
}
.status-off {
    color: #68778b;
    background: #e9eef5;
    padding: 5px 10px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 12px;
}
div.stButton > button {
    border-radius: 9px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. APPLIANCE AND ROOM CONFIGURATION
# =========================================================

APPLIANCES = {
    "AC": {
        "name": "Air Conditioner",
        "room": "Bedroom",
        "icon": "❄️",
        "power": 1400,
        "standby": 2
    },
    "FAN": {
        "name": "Ceiling Fan",
        "room": "Living Room",
        "icon": "🌀",
        "power": 70,
        "standby": 1
    },
    "LIGHT": {
        "name": "Smart Lights",
        "room": "Living Room",
        "icon": "💡",
        "power": 90,
        "standby": 1
    },
    "TV": {
        "name": "Smart Television",
        "room": "Living Room",
        "icon": "📺",
        "power": 120,
        "standby": 2
    },
    "FRIDGE": {
        "name": "Refrigerator",
        "room": "Kitchen",
        "icon": "🧊",
        "power": 160,
        "standby": 3
    },
    "WASH": {
        "name": "Washing Machine",
        "room": "Utility",
        "icon": "🧺",
        "power": 500,
        "standby": 2
    }
}

ROOMS = {
    "Bedroom": "🛏️",
    "Living Room": "🛋️",
    "Kitchen": "🍳",
    "Utility": "🧺"
}

# =========================================================
# 4. SESSION STATE
# =========================================================

defaults = {
    "tariff_input": 8.0,
    "automation_enabled": True,
    "load_limit": 2500.0,
    "events": [],
    "history": None,
    "voltage_offset": 0.0,
    "current_offset": 0.0,
    "calibration_factor": 1.0,
    "mqtt_messages": [],
    "last_refresh": datetime.now()
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

initial_devices = {
    "AC": True,
    "FAN": True,
    "LIGHT": True,
    "TV": False,
    "FRIDGE": True,
    "WASH": False
}

for device_id, initial_value in initial_devices.items():
    key = "device_" + device_id
    if key not in st.session_state:
        st.session_state[key] = initial_value

# =========================================================
# 5. HELPER FUNCTIONS
# =========================================================

def device_is_on(device_id):
    return bool(st.session_state["device_" + device_id])


def record_event(message, level="INFO"):
    st.session_state.events.insert(0, {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Level": level,
        "Message": message
    })
    st.session_state.events = st.session_state.events[:150]


def device_changed(device_id):
    status = "ON" if device_is_on(device_id) else "OFF"
    record_event(
        APPLIANCES[device_id]["name"] + " switched " + status,
        "DEVICE"
    )


def get_readings():
    records = []

    for device_id, item in APPLIANCES.items():
        is_on = device_is_on(device_id)

        if is_on:
            power = np.random.uniform(
                item["power"] * 0.92,
                item["power"] * 1.08
            )
        else:
            power = np.random.uniform(
                item["standby"] * 0.7,
                item["standby"] * 1.3
            )

        voltage = np.random.normal(230, 1.2)
        power_factor = np.random.uniform(0.86, 0.99)

        voltage += st.session_state.voltage_offset
        power *= st.session_state.calibration_factor

        apparent_power = power / power_factor
        current = apparent_power / max(voltage, 1)

        current += st.session_state.current_offset
        current = max(current, 0)

        records.append({
            "Device ID": device_id,
            "Appliance": item["name"],
            "Room": item["room"],
            "Power (W)": round(power, 2),
            "Voltage (V)": round(voltage, 2),
            "Current (A)": round(current, 3),
            "Apparent Power (VA)": round(apparent_power, 2),
            "Power Factor": round(power_factor, 2),
            "Status": "ON" if is_on else "OFF",
            "Timestamp": datetime.now()
        })

    return pd.DataFrame(records)


def generate_history():
    records = []
    times = pd.date_range(
        end=datetime.now().replace(minute=0, second=0, microsecond=0),
        periods=168,
        freq="h"
    )

    for timestamp in times:
        for device_id, item in APPLIANCES.items():
            hour = timestamp.hour
            weekday = timestamp.weekday()

            factor = 0.25

            if device_id == "AC":
                factor = 0.85 if 12 <= hour <= 22 else 0.12
            elif device_id == "FAN":
                factor = 0.85 if 9 <= hour <= 23 else 0.3
            elif device_id == "LIGHT":
                factor = 0.9 if hour >= 18 or hour <= 6 else 0.12
            elif device_id == "TV":
                factor = 0.8 if 18 <= hour <= 23 else 0.08
            elif device_id == "FRIDGE":
                factor = 0.55
            elif device_id == "WASH":
                factor = 0.75 if 9 <= hour <= 11 and weekday < 6 else 0.03

            power = item["power"] * factor * np.random.uniform(0.88, 1.12)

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
    return float(energy) * float(st.session_state.tariff_input)


def make_payload(row):
    return {
        "device_id": row["Device ID"],
        "appliance": row["Appliance"],
        "room": row["Room"],
        "timestamp": datetime.now().isoformat(),
        "voltage": float(row["Voltage (V)"]),
        "current": float(row["Current (A)"]),
        "power": float(row["Power (W)"]),
        "power_factor": float(row["Power Factor"]),
        "status": row["Status"]
    }


def make_house_svg():
    room_data = [
        {
            "name": "BEDROOM",
            "x": 10, "y": 10, "w": 390, "h": 220,
            "color": "#e7f0ff",
            "items": ["❄️ AC"]
        },
        {
            "name": "LIVING ROOM",
            "x": 410, "y": 10, "w": 480, "h": 220,
            "color": "#e5f8f0",
            "items": ["🌀 FAN", "💡 LIGHT", "📺 TV"]
        },
        {
            "name": "KITCHEN",
            "x": 10, "y": 240, "w": 390, "h": 220,
            "color": "#fff2df",
            "items": ["🧊 FRIDGE"]
        },
        {
            "name": "UTILITY",
            "x": 410, "y": 240, "w": 480, "h": 220,
            "color": "#f0eaff",
            "items": ["🧺 WASHING MACHINE"]
        }
    ]

    svg_parts = [
        '<svg viewBox="0 0 910 475" width="100%" '
        'xmlns="http://www.w3.org/2000/svg">'
    ]

    for room in room_data:
        svg_parts.append(
            f'<rect x="{room["x"]}" y="{room["y"]}" '
            f'width="{room["w"]}" height="{room["h"]}" '
            f'rx="13" fill="{room["color"]}" '
            f'stroke="#b6c8dc" stroke-width="3"/>'
        )
        svg_parts.append(
            f'<text x="{room["x"] + 20}" y="{room["y"] + 35}" '
            'font-size="17" font-weight="bold" fill="#17395e">'
            + room["name"] + '</text>'
        )

        for index, label in enumerate(room["items"]):
            y = room["y"] + 85 + index * 42
            svg_parts.append(
                f'<rect x="{room["x"] + 20}" y="{y - 23}" '
                'width="245" height="31" rx="8" '
                'fill="#ffffff" stroke="#d4deeb"/>'
            )
            svg_parts.append(
                f'<text x="{room["x"] + 32}" y="{y}" '
                'font-size="14" fill="#254463">'
                + label + '</text>'
            )

    svg_parts.append(
        '<path d="M400 10 V460 M10 235 H890" '
        'stroke="#9aafc7" stroke-width="5" fill="none"/>'
    )
    svg_parts.append(
        '<text x="450" y="472" font-size="10" '
        'fill="#71839a" text-anchor="middle">'
        'ILLUSTRATIVE SMART HOME FLOOR PLAN'
        '</text>'
    )
    svg_parts.append('</svg>')

    return "".join(svg_parts)


def create_gauge(value, maximum=2500):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=float(value),
            number={"suffix": " W"},
            title={"text": "Household Power Load"},
            gauge={
                "axis": {"range": [0, maximum]},
                "bar": {"color": "#1685d8"},
                "steps": [
                    {"range": [0, maximum * 0.5], "color": "#d8f3e5"},
                    {"range": [maximum * 0.5, maximum * 0.8], "color": "#fff0c8"},
                    {"range": [maximum * 0.8, maximum], "color": "#ffdede"}
                ],
                "threshold": {
                    "line": {"color": "red", "width": 4},
                    "thickness": 0.8,
                    "value": maximum
                }
            }
        )
    )
    fig.update_layout(height=290, margin=dict(l=20, r=20, t=50, b=10))
    return fig


# =========================================================
# 6. INITIAL DATA
# =========================================================

if st.session_state.history is None:
    st.session_state.history = generate_history()

readings = get_readings()
history = st.session_state.history.copy()

total_power = float(readings["Power (W)"].sum())
hourly_energy = total_power / 1000
hourly_cost = calculate_cost(hourly_energy)

active_devices = sum(
    1 for device_id in APPLIANCES if device_is_on(device_id)
)

load_limit = float(st.session_state.load_limit)
tariff = float(st.session_state.tariff_input)

# =========================================================
# 7. SIDEBAR NAVIGATION
# =========================================================

st.sidebar.markdown("# ⚡ Smart Home")
st.sidebar.caption("Energy Intelligence Platform")
st.sidebar.divider()

pages = [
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

page = st.sidebar.radio("NAVIGATION", pages)

st.sidebar.divider()
st.sidebar.subheader("⚙️ Energy Settings")

st.sidebar.number_input(
    "Electricity Tariff (₹/kWh)",
    min_value=0.0,
    max_value=100.0,
    step=0.5,
    key="tariff_input"
)

st.sidebar.number_input(
    "Household Load Limit (W)",
    min_value=500.0,
    max_value=10000.0,
    step=100.0,
    key="load_limit"
)

st.sidebar.divider()
st.sidebar.metric("Active Appliances", f"{active_devices}/6")
st.sidebar.metric("Current Load", f"{total_power:.0f} W")
st.sidebar.caption("Version 3.0 | Simulation Prototype")

# =========================================================
# 8. COMMON HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <h1>⚡ Smart Home Energy Intelligence</h1>
    <p>Monitor appliance consumption, understand energy patterns,
    estimate electricity costs and explore intelligent energy insights.</p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# 9. HOME SETUP
# =========================================================

if page == "🏠 Home Setup":

    st.subheader("🏡 Welcome to Your Smart Home")
    st.write(
        "Explore the illustrated floor plan and control your "
        "simulated household appliances."
    )

    a, b, c, d = st.columns(4)
    a.metric("Current Power", f"{total_power:,.0f} W")
    b.metric("Hourly Energy", f"{hourly_energy:.3f} kWh")
    c.metric("Hourly Cost", f"₹{hourly_cost:.2f}")
    d.metric("Active Appliances", f"{active_devices}/6")

    st.divider()
    st.markdown("### 🏠 Your Home Floor Plan")

    st.markdown(
        make_house_svg(),
        unsafe_allow_html=True
    )

    st.caption(
        "Illustrative 2D layout. Use the appliance control center below "
        "to operate the simulated devices."
    )

    st.divider()
    st.markdown("### 🎛️ Appliance Control Center")

    control_columns = st.columns(2)

    for index, (device_id, item) in enumerate(APPLIANCES.items()):
        with control_columns[index % 2]:
            is_on = device_is_on(device_id)
            status_text = "ON" if is_on else "OFF"

            with st.container(border=True):
                st.markdown(
                    f"#### {item['icon']} {item['name']}"
                )
                st.caption(
                    f"Room: {item['room']} | Rated load: {item['power']} W"
                )
                st.markdown(
                    '<span class="' +
                    ("status-on" if is_on else "status-off") +
                    '">' + status_text + '</span>',
                    unsafe_allow_html=True
                )
                st.toggle(
                    "Power switch",
                    key="device_" + device_id,
                    on_change=device_changed,
                    args=(device_id,)
                )

    st.divider()
    st.markdown("### ⚡ Household Load Monitor")

    left, right = st.columns([1.2, 1])

    with left:
        st.plotly_chart(
            create_gauge(total_power, load_limit),
            use_container_width=True
        )

    with right:
        st.metric("Estimated Daily Cost", f"₹{hourly_cost * 24:.2f}")
        st.metric("Estimated Monthly Cost", f"₹{hourly_cost * 24 * 30:.2f}")
        st.metric("Configured Load Limit", f"{load_limit:.0f} W")

        if total_power > load_limit:
            st.error("Household load exceeds the configured limit.")
        elif total_power > load_limit * 0.8:
            st.warning("Household load is approaching its configured limit.")
        else:
            st.success("Household load is within the configured limit.")

    st.markdown("### 📊 Appliance Power Consumption")

    fig = px.bar(
        readings,
        x="Appliance",
        y="Power (W)",
        color="Room",
        text="Power (W)",
        title="Current Simulated Appliance Load"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "Prototype notice: This floor plan and its controls are a software "
        "simulation. They do not operate physical appliances."
    )

# =========================================================
# 10. OVERVIEW
# =========================================================

elif page == "📊 Overview":

    st.subheader("📊 Household Energy Overview")

    a, b, c, d = st.columns(4)
    a.metric("Power", f"{total_power:.0f} W")
    b.metric("Energy per Hour", f"{hourly_energy:.3f} kWh")
    c.metric("Estimated Hourly Cost", f"₹{hourly_cost:.2f}")
    d.metric("Active Devices", f"{active_devices}/6")

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            readings,
            x="Appliance",
            y="Power (W)",
            color="Room",
            title="Appliance Power Consumption"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.pie(
            readings,
            names="Appliance",
            values="Power (W)",
            hole=0.55,
            title="Power Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Current Electrical Readings")
    st.dataframe(readings, use_container_width=True, hide_index=True)

    st.markdown("### Household Load")
    st.plotly_chart(
        create_gauge(total_power, load_limit),
        use_container_width=True
    )

# =========================================================
# 11. MULTI-CIRCUIT MONITORING
# =========================================================

elif page == "🔌 Multi-Circuit Monitoring":

    st.subheader("🔌 Multi-Circuit Monitoring")
    st.write("Inspect simulated electrical readings for each appliance.")

    for device_id, item in APPLIANCES.items():
        row = readings[readings["Device ID"] == device_id].iloc[0]

        with st.expander(
            f"{item['icon']} {item['name']} — {row['Status']}",
            expanded=(device_id == "AC")
        ):
            a, b, c = st.columns(3)
            a.metric("Power", f"{row['Power (W)']:.2f} W")
            b.metric("Voltage", f"{row['Voltage (V)']:.2f} V")
            c.metric("Current", f"{row['Current (A)']:.3f} A")

            x, y, z = st.columns(3)
            x.metric("Apparent Power", f"{row['Apparent Power (VA)']:.2f} VA")
            y.metric("Power Factor", f"{row['Power Factor']:.2f}")
            z.metric("Room", item["room"])

            st.toggle(
                f"Switch {item['name']}",
                key="device_" + device_id,
                on_change=device_changed,
                args=(device_id,)
            )

    st.markdown("### Circuit Comparison")
    fig = px.bar(
        readings,
        x="Appliance",
        y="Power (W)",
        color="Status",
        title="Power by Simulated Circuit"
    )
    st.plotly_chart(fig, use_container_width=True)

# =========================================================
# 12. ENERGY ANALYTICS
# =========================================================

elif page == "📈 Energy Analytics":

    st.subheader("📈 Energy Consumption Analytics")

    historical = history.copy()
    historical["Date"] = historical["Timestamp"].dt.date

    daily = (
        historical.groupby("Date", as_index=False)["Energy (kWh)"]
        .sum()
    )

    a, b, c = st.columns(3)
    a.metric(
        "7-Day Sample Energy",
        f"{historical['Energy (kWh)'].sum():.2f} kWh"
    )
    b.metric(
        "Average Hourly Energy",
        f"{historical['Energy (kWh)'].mean():.3f} kWh"
    )
    c.metric(
        "Average Daily Energy",
        f"{daily['Energy (kWh)'].mean():.2f} kWh"
    )

    st.markdown("### Daily Consumption Trend")
    fig = px.area(
      
