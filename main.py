import json
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# SMART HOME ENERGY MONITORING SYSTEM | SOFTWARE SIMULATION
# ============================================================

st.set_page_config(
    page_title="Smart Home Energy Monitor",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {padding-top: 1.2rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background: rgba(128,128,128,.08);
        border: 1px solid rgba(128,128,128,.18);
        padding: 14px;
        border-radius: 12px;
    }
    .hero {
        padding: 22px;
        border-radius: 16px;
        background: linear-gradient(115deg,#102a43,#176b87);
        color: white;
        margin-bottom: 18px;
    }
    .hero h1 {color:white; margin:0; font-size:2rem;}
    .hero p {color:#e4f3f8; margin:6px 0 0 0;}
</style>
""", unsafe_allow_html=True)

APPLIANCES = {
    "AC": {
        "name": "Air Conditioner",
        "room": "Bedroom",
        "watts": 1200,
        "icon": "❄️",
    },
    "FAN": {
        "name": "Ceiling Fan",
        "room": "Bedroom",
        "watts": 75,
        "icon": "🌀",
    },
    "LIGHT": {
        "name": "Smart Lights",
        "room": "Living Room",
        "watts": 40,
        "icon": "💡",
    },
    "TV": {
        "name": "Television",
        "room": "Living Room",
        "watts": 110,
        "icon": "📺",
    },
    "FRIDGE": {
        "name": "Refrigerator",
        "room": "Kitchen",
        "watts": 180,
        "icon": "🧊",
    },
    "WASH": {
        "name": "Washing Machine",
        "room": "Utility",
        "watts": 500,
        "icon": "🧺",
    },
}

ROOMS = ["Bedroom", "Living Room", "Kitchen", "Utility"]

PAGES = [
    "Home Setup",
    "Overview",
    "Multi-Circuit Monitoring",
    "Energy Analytics",
    "Cost Analysis",
    "Alerts & Automations",
    "Intelligent Insights",
    "Metering & Calibration",
    "MQTT & Device Monitor",
    "Historical Data",
    "Deployment & About",
]


# ============================================================
# SESSION STATE
# ============================================================

def init_state():
    defaults = {
        "devices": {
            key: key in ["FAN", "LIGHT", "FRIDGE"]
            for key in APPLIANCES
        },
        "tariff": 8.0,
        "calibration": 1.0,
        "events": [],
        "automation_enabled": True,
        "threshold": 2500,
        "refresh_count": 0,
        "history": None,
        "home_name": "My Smart Home",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def add_event(message):
    st.session_state.events.insert(
        0,
        {
            "Time": datetime.now().strftime(
                "%d %b %Y, %H:%M:%S"
            ),
            "Event": message,
        },
    )
    st.session_state.events = st.session_state.events[:100]


# ============================================================
# SIMULATED SENSOR READINGS
# ============================================================

def readings():
    rows = []

    for key, info in APPLIANCES.items():
        is_on = st.session_state.devices[key]

        if is_on:
            base_power = info["watts"] * np.random.uniform(
                0.88, 1.12
            )
        else:
            base_power = np.random.uniform(0, 1.5)

        watts = max(
            0,
            base_power * st.session_state.calibration
        )

        voltage = np.random.uniform(228, 242)
        current = watts / voltage if voltage else 0

        rows.append(
            {
                "ID": key,
                "Appliance": info["name"],
                "Room": info["room"],
                "Status": "ON" if is_on else "OFF",
                "Power (W)": round(watts, 1),
                "Voltage (V)": round(voltage, 1),
                "Current (A)": round(current, 2),
                "Energy (kWh/day)": round(
                    watts * (5 if is_on else 0.2) / 1000,
                    3,
                ),
            }
        )

    return pd.DataFrame(rows)


# ============================================================
# SAMPLE HISTORICAL DATA
# ============================================================

def history_data():
    if st.session_state.history is None:
        rng = np.random.default_rng(42)

        timestamps = pd.date_range(
            end=datetime.now().replace(
                minute=0,
                second=0,
                microsecond=0,
            ),
            periods=7 * 24,
            freq="h",
        )

        records = []

        for stamp in timestamps:
            hour = stamp.hour

            daily_factor = (
                0.55
                + 0.45
                * np.sin((hour - 7) * np.pi / 12) ** 2
            )

            for key, info in APPLIANCES.items():
                usual = info["watts"] * (
                    0.72 if key in ["AC", "WASH"] else 0.9
                )

                energy = max(
                    0,
                    usual
                    * daily_factor
                    * rng.uniform(0.55, 1.15)
                    / 1000,
                )

                records.append(
                    {
                        "Timestamp": stamp,
                        "Appliance": info["name"],
                        "Room": info["room"],
                        "Energy (kWh)": round(energy, 4),
                    }
                )

        st.session_state.history = pd.DataFrame(records)

    return st.session_state.history.copy()


# ============================================================
# HOME FLOOR PLAN
# ============================================================

def make_house_svg():
    # Static illustration. Actual appliance controls are below.
    return """
    <svg viewBox="0 0 900 470"
         width="100%"
         xmlns="http://www.w3.org/2000/svg">

      <rect x="18" y="18" width="864" height="434"
            rx="22" fill="#f4f8fb"
            stroke="#31556b" stroke-width="8"/>

      <rect x="35" y="35" width="405" height="190"
            rx="10" fill="#dceefa"
            stroke="#31556b" stroke-width="5"/>

      <rect x="460" y="35" width="405" height="190"
            rx="10" fill="#e7f4e8"
            stroke="#31556b" stroke-width="5"/>

      <rect x="35" y="240" width="405" height="195"
            rx="10" fill="#fff0d9"
            stroke="#31556b" stroke-width="5"/>

      <rect x="460" y="240" width="405" height="195"
            rx="10" fill="#f0e8fa"
            stroke="#31556b" stroke-width="5"/>

      <g font-family="Arial"
         fill="#17384d"
         text-anchor="middle">

        <text x="237" y="72" font-size="25"
              font-weight="bold">BEDROOM</text>

        <text x="662" y="72" font-size="25"
              font-weight="bold">LIVING ROOM</text>

        <text x="237" y="278" font-size="25"
              font-weight="bold">KITCHEN</text>

        <text x="662" y="278" font-size="25"
              font-weight="bold">UTILITY</text>

        <text x="237" y="139" font-size="48">❄️  🌀</text>
        <text x="662" y="139" font-size="48">💡  📺</text>
        <text x="237" y="345" font-size="48">🧊</text>
        <text x="662" y="345" font-size="48">🧺</text>

        <text x="237" y="190" font-size="16">
            AC • Ceiling Fan
        </text>

        <text x="662" y="190" font-size="16">
            Smart Lights • TV
        </text>

        <text x="237" y="397" font-size="16">
            Refrigerator
        </text>

        <text x="662" y="397" font-size="16">
            Washing Machine
        </text>
      </g>
    </svg>
    """


# ============================================================
# POWER GAUGE
# ============================================================

def gauge(power, limit):
    maximum = max(limit * 1.5, 1000)

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=power,
            number={"suffix": " W"},
            title={"text": "Current Home Load"},
            gauge={
                "axis": {"range": [0, maximum]},
                "bar": {"color": "#168aad"},
                "steps": [
                    {
                        "range": [0, limit],
                        "color": "#d8f3dc",
                    },
                    {
                        "range": [limit, maximum],
                        "color": "#ffe5d9",
                    },
                ],
                "threshold": {
                    "line": {"color": "red", "width": 4},
                    "value": limit,
                },
            },
        )
    )

    fig.update_layout(
        height=280,
        margin=dict(l=20, r=20, t=60, b=10),
    )

    return fig


# ============================================================
# INITIALIZE APPLICATION
# ============================================================

init_state()

df = readings()

total_power = float(df["Power (W)"].sum())
total_energy = float(df["Energy (kWh/day)"].sum())

active_count = int(
    (df["Status"] == "ON").sum()
)

current_cost = (
    total_energy * st.session_state.tariff
)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown("# ⚡ Smart Home")
    st.caption("Energy intelligence dashboard")

    page = st.radio(
        "NAVIGATION",
        PAGES,
        index=0,
    )

    st.divider()

    st.metric(
        "Current Load",
        f"{total_power:,.0f} W",
    )

    st.metric(
        "Devices Online",
        f"{active_count}/{len(APPLIANCES)}",
    )

    st.caption(
        "Simulation mode • No physical meter connected"
    )

    if st.button(
        "🔄 Refresh simulated readings",
        use_container_width=True,
    ):
        st.session_state.refresh_count += 1
        st.rerun()


st.markdown(
    f"""
    <div class="hero">
        <h1>⚡ {st.session_state.home_name}</h1>
        <p>
            Smart energy monitoring • appliance-level visibility
            • actionable insights
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# PAGE 1 — HOME SETUP
# ============================================================

if page == "Home Setup":

    st.subheader("🏠 Home Layout & Appliance Controls")

    st.write(
        "Explore the four areas of your home. "
        "The floor plan is an illustration; use the controls "
        "below to change simulated appliance states."
    )

    st.components.v1.html(
        make_house_svg(),
        height=390,
        scrolling=False,
    )

    st.markdown("### Appliance controls")

    for room in ROOMS:

        room_items = [
            (key, info)
            for key, info in APPLIANCES.items()
            if info["room"] == room
        ]

        with st.expander(
            f"{room} · {len(room_items)} appliance(s)",
            expanded=True,
        ):

            cols = st.columns(len(room_items))

            for col, (key, info) in zip(
                cols,
                room_items,
            ):

                with col:

                    new_value = st.toggle(
                        f"{info['icon']} {info['name']}",
                        value=st.session_state.devices[key],
                        key=f"toggle_{key}",
                    )

                    if new_value != st.session_state.devices[key]:

                        st.session_state.devices[key] = new_value

                        add_event(
                            f"{info['name']} switched "
                            f"{'ON' if new_value else 'OFF'}"
                        )

                        st.rerun()

    st.info(
        "Prototype note: toggles change simulated readings only. "
        "They do not switch real appliances."
    )


# ============================================================
# PAGE 2 — OVERVIEW
# ============================================================

elif page == "Overview":

    st.subheader("📊 Energy Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Live Power",
        f"{total_power:,.1f} W",
    )

    c2.metric(
        "Estimated Daily Energy",
        f"{total_energy:.2f} kWh",
    )

    c3.metric(
        "Estimated Daily Cost",
        f"₹{current_cost:,.2f}",
    )

    c4.metric(
        "Active Appliances",
        f"{active_count}/{len(APPLIANCES)}",
    )

    left, right = st.columns([1.1, 1])

    with left:
        st.plotly_chart(
            gauge(
                total_power,
                st.session_state.threshold,
            ),
            use_container_width=True,
        )

    with right:
        chart = px.pie(
            df,
            names="Appliance",
            values="Power (W)",
            hole=0.55,
            title="Power Share by Appliance",
        )

        st.plotly_chart(
            chart,
            use_container_width=True,
        )

    st.markdown("### Current appliance status")

    st.dataframe(
        df[
            [
                "Appliance",
                "Room",
                "Status",
                "Power (W)",
                "Voltage (V)",
                "Current (A)",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# PAGE 3 — MULTI-CIRCUIT MONITORING
# ============================================================

elif page == "Multi-Circuit Monitoring":

    st.subheader("🔌 Multi-Circuit Monitoring")

    room_df = (
        df.groupby("Room", as_index=False)["Power (W)"]
        .sum()
        .sort_values("Power (W)", ascending=False)
    )

    c1, c2 = st.columns(2)

    with c1:

        st.plotly_chart(
            px.bar(
                room_df,
                x="Room",
                y="Power (W)",
                color="Room",
                title="Power by Room",
                text_auto=".0f",
            ),
            use_container_width=True,
        )

    with c2:

        st.plotly_chart(
            px.treemap(
                df,
                path=["Room", "Appliance"],
                values="Power (W)",
                title="Appliance Load Distribution",
            ),
            use_container_width=True,
        )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Each appliance is represented as a simulated monitoring circuit."
    )


# ============================================================
# PAGE 4 — ENERGY ANALYTICS
# ============================================================

elif page == "Energy Analytics":

    st.subheader("📈 Energy Analytics")

    hist = history_data()

    hourly = (
        hist.groupby(
            hist["Timestamp"].dt.hour,
            as_index=False,
        )["Energy (kWh)"]
        .mean()
    )

    hourly.columns = [
        "Hour",
        "Average Energy (kWh)",
    ]

    daily = (
        hist.groupby(
            hist["Timestamp"].dt.date,
            as_index=False,
        )["Energy (kWh)"]
        .sum()
    )

    a, b = st.columns(2)

    with a:

        fig = px.area(
            hourly,
            x="Hour",
            y="Average Energy (kWh)",
            title="Average Hourly Usage Pattern",
        )

        fig.update_xaxes(dtick=2)

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    with b:

        fig = px.line(
            daily,
            x="Timestamp",
            y="Energy (kWh)",
            markers=True,
            title="Daily Energy Trend",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    by_device = (
        hist.groupby("Appliance", as_index=False)["Energy (kWh)"]
        .sum()
        .sort_values("Energy (kWh)", ascending=False)
    )

    st.plotly_chart(
        px.bar(
            by_device,
            x="Appliance",
            y="Energy (kWh)",
            title="7-Day Energy by Appliance",
            color="Appliance",
        ),
        use_container_width=True,
    )

    st.caption(
        "Historical chart values are generated sample data, "
        "not readings from a physical meter."
    )


# ============================================================
# PAGE 5 — COST ANALYSIS
# ============================================================

elif page == "Cost Analysis":

    st.subheader("💰 Cost Analysis")

    st.write(
        "Adjust the electricity tariff to estimate energy costs."
    )

    st.session_state.tariff = st.number_input(
        "Electricity tariff (₹ per kWh)",
        min_value=0.0,
        max_value=100.0,
        value=float(st.session_state.tariff),
        step=0.5,
    )

    daily = (
        total_energy * st.session_state.tariff
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Estimated Daily Cost",
        f"₹{daily:,.2f}",
    )

    col2.metric(
        "Estimated 30-Day Cost",
        f"₹{daily * 30:,.2f}",
    )

    col3.metric(
        "Estimated Annual Cost",
        f"₹{daily * 365:,.2f}",
    )

    cost_df = df[
        ["Appliance", "Energy (kWh/day)"]
    ].copy()

    cost_df["Estimated Cost (₹/day)"] = (
        cost_df["Energy (kWh/day)"]
        * st.session_state.tariff
    )

    st.plotly_chart(
        px.bar(
            cost_df,
            x="Appliance",
            y="Estimated Cost (₹/day)",
            color="Appliance",
            title="Estimated Daily Cost by Appliance",
        ),
        use_container_width=True,
    )

    st.dataframe(
        cost_df,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Estimates use the current simulated daily energy values "
        "and the tariff entered above."
    )


# ============================================================
# PAGE 6 — ALERTS & AUTOMATIONS
# ============================================================

elif page == "Alerts & Automations":

    st.subheader("🚨 Alerts & Automations")

    st.session_state.threshold = st.number_input(
        "High-load alert threshold (W)",
        min_value=100,
        max_value=20000,
        value=int(st.session_state.threshold),
        step=100,
    )

    st.session_state.automation_enabled = st.toggle(
        "Enable simulated automation recommendations",
        value=st.session_state.automation_enabled,
    )

    if total_power > st.session_state.threshold:

        st.error(
            f"High-load condition: current simulated load is "
            f"{total_power:.0f} W, above the "
            f"{st.session_state.threshold} W threshold."
        )

    else:

        st.success(
            f"Load is within the configured threshold "
            f"({total_power:.0f} W / "
            f"{st.session_state.threshold} W)."
        )

    if st.session_state.automation_enabled:

        st.info(
            "Automation suggestion: review high-consumption "
            "appliances and schedule flexible loads during "
            "lower-tariff periods, where applicable."
        )

    else:

        st.warning(
            "Automation recommendations are paused."
        )

    st.markdown("### Recent system events")

    if st.session_state.events:

        st.dataframe(
            pd.DataFrame(st.session_state.events),
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.caption(
            "No appliance changes recorded in this s
