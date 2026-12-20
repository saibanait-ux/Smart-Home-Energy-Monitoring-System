import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime

st.set_page_config(
    page_title="Smart Home Energy Monitor",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Smart Home Energy Monitoring System")
st.caption("Simple interactive dashboard | Simulation project")

APPLIANCES = {
    "Air Conditioner": {"room": "Bedroom", "watts": 1200, "icon": "❄️"},
    "Ceiling Fan": {"room": "Bedroom", "watts": 75, "icon": "🌀"},
    "Smart Lights": {"room": "Living Room", "watts": 40, "icon": "💡"},
    "Television": {"room": "Living Room", "watts": 110, "icon": "📺"},
    "Refrigerator": {"room": "Kitchen", "watts": 180, "icon": "🧊"},
    "Washing Machine": {"room": "Utility", "watts": 500, "icon": "🧺"}
}

if "device_status" not in st.session_state:
    st.session_state.device_status = {
        "Air Conditioner": False,
        "Ceiling Fan": True,
        "Smart Lights": True,
        "Television": False,
        "Refrigerator": True,
        "Washing Machine": False
    }

if "tariff" not in st.session_state:
    st.session_state.tariff = 8.0

pages = [
    "Home",
    "Overview",
    "Appliance Controls",
    "Energy Analytics",
    "Cost Calculator",
    "About Project"
]

page = st.sidebar.radio("Choose a page", pages)
st.sidebar.markdown("---")
st.sidebar.caption("Demo mode: all readings are simulated.")

def make_readings():
    rows = []
    for appliance, details in APPLIANCES.items():
        is_on = st.session_state.device_status[appliance]
        if is_on:
            power = details["watts"] * np.random.uniform(0.95, 1.05)
        else:
            power = np.random.uniform(0, 1.0)

        voltage = np.random.uniform(228, 242)
        current = power / voltage

        rows.append({
            "Appliance": appliance,
            "Room": details["room"],
            "Status": "ON" if is_on else "OFF",
            "Power (W)": round(power, 1),
            "Voltage (V)": round(voltage, 1),
            "Current (A)": round(current, 2),
            "Daily Energy (kWh)": round(power * 5 / 1000, 3)
        })

    return pd.DataFrame(rows)

data = make_readings()
total_power = data["Power (W)"].sum()
daily_energy = data["Daily Energy (kWh)"].sum()
daily_cost = daily_energy * st.session_state.tariff
active_devices = int((data["Status"] == "ON").sum())

if page == "Home":
    st.header("Welcome to your Smart Home")
    st.write(
        "This project demonstrates how a smart home energy dashboard "
        "can display appliance status, estimated power usage and energy costs."
    )

    st.subheader("Home layout")
    room_columns = st.columns(2)

    room_appliances = {
        "Bedroom": ["Air Conditioner", "Ceiling Fan"],
        "Living Room": ["Smart Lights", "Television"],
        "Kitchen": ["Refrigerator"],
        "Utility": ["Washing Machine"]
    }

    for index, (room, appliances) in enumerate(room_appliances.items()):
        with room_columns[index % 2]:
            with st.container(border=True):
                st.subheader(room)
                for appliance in appliances:
                    status = st.session_state.device_status[appliance]
                    details = APPLIANCES[appliance]
                    state_text = "ON" if status else "OFF"
                    st.write(
                        f"{details['icon']} **{appliance}** — {state_text}"
                    )

    st.info("Use the Appliance Controls page to switch simulated devices on or off.")

elif page == "Overview":
    st.header("Energy Overview")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Current Power", f"{total_power:,.0f} W")
    col2.metric("Daily Energy", f"{daily_energy:.2f} kWh")
    col3.metric("Estimated Daily Cost", f"₹{daily_cost:.2f}")
    col4.metric("Active Appliances", f"{active_devices}/6")

    st.subheader("Power usage by appliance")
    chart = px.bar(
        data,
        x="Appliance",
        y="Power (W)",
        color="Room",
        title="Current Simulated Power"
    )
    st.plotly_chart(chart, use_container_width=True)

    st.subheader("Appliance readings")
    st.dataframe(data, use_container_width=True, hide_index=True)

elif page == "Appliance Controls":
    st.header("Appliance Controls")
    st.write("Switch appliances on or off in this simulation.")

    for room in ["Bedroom", "Living Room", "Kitchen", "Utility"]:
        st.subheader(room)
        room_items = [
            appliance for appliance, details in APPLIANCES.items()
            if details["room"] == room
        ]
        columns = st.columns(2)

        for index, appliance in enumerate(room_items):
            with columns[index % 2]:
                new_status = st.toggle(
                    appliance,
                    value=st.session_state.device_status[appliance],
                    key=f"control_{appliance}"
                )
                st.session_state.device_status[appliance] = new_status

elif page == "Energy Analytics":
    st.header("Energy Analytics")

    hours = list(range(24))
    usage_values = []
    for hour in hours:
        day_factor = 0.5 + 0.5 * np.sin((hour - 6) * np.pi / 12) ** 2
        usage_values.append(round(daily_energy * day_factor / 24, 3))

    hourly_data = pd.DataFrame({
        "Hour": hours,
        "Estimated Energy (kWh)": usage_values
    })

    chart = px.area(
        hourly_data,
        x="Hour",
        y="Estimated Energy (kWh)",
        title="Illustrative Hourly Energy Pattern"
    )
    st.plotly_chart(chart, use_container_width=True)

    room_data = data.groupby("Room", as_index=False)["Power (W)"].sum()
    room_chart = px.pie(
        room_data,
        names="Room",
        values="Power (W)",
        title="Power Distribution by Room",
        hole=0.4
    )
    st.plotly_chart(room_chart, use_container_width=True)

    st.caption("The hourly pattern is illustrative sample data, not recorded history.")

elif page == "Cost Calculator":
    st.header("Electricity Cost Calculator")

    tariff = st.number_input(
        "Electricity tariff (₹ per kWh)",
        min_value=0.0,
        max_value=100.0,
        value=float(st.session_state.tariff),
        step=0.5
    )
    st.session_state.tariff = tariff

    daily_energy = data["Daily Energy (kWh)"].sum()
    daily_cost = daily_energy * tariff

    col1, col2, col3 = st.columns(3)
    col1.metric("Daily Estimate", f"₹{daily_cost:.2f}")
    col2.metric("30-Day Estimate", f"₹{daily_cost * 30:.2f}")
    col3.metric("Yearly Estimate", f"₹{daily_cost * 365:.2f}")

    cost_data = data[["Appliance", "Daily Energy (kWh)"]].copy()
    cost_data["Estimated Cost (₹)"] = cost_data["Daily Energy (kWh)"] * tariff

    st.subheader("Estimated daily cost by appliance")
    st.dataframe(cost_data, use_container_width=True, hide_index=True)

elif page == "About Project":
    st.header("About This Project")

    st.write(
        "The Smart Home Energy Monitoring System is a beginner-friendly "
        "dashboard prototype built with Python and Streamlit."
    )

    st.subheader("Features")
    st.markdown(
        "- Four-room home overview\n"
        "- Six simulated appliance controls\n"
        "- Estimated power, voltage and current readings\n"
        "- Appliance and room-level charts\n"
        "- Electricity cost calculator\n"
        "- Simple responsive dashboard"
    )

    st.subheader("Technology Used")
    st.write("Python, Streamlit, Pandas, NumPy and Plotly")

    st.warning(
        "Important: This is a software simulation. It is not connected "
        "to real ESP32 hardware, physical sensors, appliances, an MQTT "
        "broker, InfluxDB or Grafana. The readings are generated sample values."
    )

    st.subheader("Run the project")
    st.code(
        "pip install streamlit pandas numpy plotly\n"
        "streamlit run main.py",
        language="bash"
    )

st.markdown("---")
st.caption(
    "Smart Home Energy Monitoring System | Simulation prototype | "
    + datetime.now().strftime("%d %b %Y")
)
