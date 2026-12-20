
# ⚡ Smart Home Energy Monitoring System
### IoT-Based Energy Monitoring, Analytics & Intelligent Consumption Management

---

## 📌 Project Overview

The **Smart Home Energy Monitoring System** is an IoT-oriented energy monitoring and analytics platform designed to demonstrate how household electricity consumption can be monitored, analyzed, and optimized.

The project explores appliance-level energy monitoring, electrical measurement concepts, consumption analytics, electricity cost estimation, and intelligent alert mechanisms.

It combines a Python-based Streamlit dashboard with a proposed IoT architecture involving ESP32, current sensors, MQTT communication, time-series data storage, and home automation technologies.

The interactive dashboard provides a software prototype with simulated electrical readings, multi-circuit monitoring, historical analytics, cost analysis, and rule-based energy insights.

## 🎯 Project Objectives

- Monitor electricity consumption across multiple household circuits.
- Analyze appliance-wise energy usage.
- Estimate electricity costs using configurable tariffs.
- Identify peak consumption periods and unusual usage patterns.
- Demonstrate energy alerts and automation concepts.
- Explore MQTT-based IoT communication.
- Understand electrical measurement and sensor calibration.
- Design a scalable architecture for future hardware integration.

---

## 🚀 Key Features

| Feature | Description |
|---|---|
| Energy Overview | Voltage, current, power, energy, and cost indicators |
| Multi-Circuit Monitoring | Monitoring four simulated household circuits |
| Energy Analytics | Historical trends, appliance comparisons, and peak analysis |
| Cost Analysis | Electricity bill estimation using configurable tariffs |
| Alerts & Automations | Standby, peak-demand, and appliance-cycle event simulation |
| Intelligent Insights | Rule-based consumption analysis and recommendations |
| Metering & Calibration | Electrical measurement concepts and calibration calculator |
| MQTT Monitoring | JSON telemetry generation and device-status overview |
| Historical Data | Energy records with CSV and JSON export |
| Deployment & Architecture | System architecture, deployment checklist, and safety information |

---
## 📸 Project Screenshots

### 1. Appliance Power Consumption
![Appliance Power Consumption](./appliance-power-consumption.png)

### 2. Appliance-wise Energy Consumption
![Appliance-wise Energy Consumption](./appliance-wise-energy-consumption.png)

### 3. Current Simulated Power by Appliance
![Current Simulated Power](./current-simulated-power-by-appliance.png)

### 4. Hourly Usage Pattern
![Hourly Usage Pattern](./hourly-usage-pattern.png)

### 5. Monthly Cost Projection
![Monthly Cost Projection](./monthly-cost-projection.png)

### 6. Power Distribution
![Power Distribution](./power-distribution.png)

### 7. Dashboard Plot
![Dashboard Plot](./plot-image.png)
## 📊 Dashboard Modules

### 1. Energy Overview
Provides a centralized view of household energy consumption.

- Total true power consumption.
- Voltage and current measurements.
- Power factor monitoring.
- Daily energy consumption.
- Estimated electricity cost.
- Circuit availability overview.

### 2. Multi-Circuit Monitoring

Demonstrates appliance-level monitoring across four simulated circuits.

| Circuit | Appliance |
|---|---|
| C1 | Air Conditioner |
| C2 | Refrigerator |
| C3 | Lighting |
| C4 | Washing Machine |

### 3. Energy Analytics

- Daily consumption trends.
- Appliance-wise energy distribution.
- Historical consumption visualization.
- Peak usage analysis.
- Interactive charts using Plotly.

### 4. Cost Analysis

- Configurable electricity tariff.
- Estimated electricity bill.
- Appliance-wise cost comparison.
- Energy optimization recommendations.

### 5. Alerts & Automations

Demonstrates energy-monitoring scenarios:

- High standby consumption alerts.
- Washing machine cycle-completion events.
- Peak-demand threshold alerts.
- Automation event history.

### 6. Intelligent Energy Insights

- Current versus historical consumption comparison.
- Rule-based anomaly indicators.
- Unusual consumption observations.
- Energy-saving recommendations.

### 7. Metering & Calibration

- RMS current measurement concepts.
- Apparent power and true power calculations.
- Power factor analysis.
- Sensor calibration factor calculator.
- ADS1115 and energy-meter upgrade concepts.

### 8. MQTT & Device Monitoring

- Structured JSON telemetry generation.
- Versioned MQTT topic demonstration.
- ESP32 communication architecture.
- Device-health status overview.

### 9. Historical Data Management

- Historical energy records.
- Tabular data visualization.
- CSV export.
- JSON export.

---

## 🏗️ System Architecture

The proposed IoT architecture follows this data flow:

```text
Current Sensors / Energy Meter
              |
              v
          ESP32 Node
              |
              v
        MQTT Broker
         Mosquitto
              |
              v
       Telegraf Agent
              |
              v
          InfluxDB
              |
              v
           Grafana
              |
              v
       Home Assistant
              |
              v
     Energy Monitoring
       & Automation
```

### Architecture Components

| Component | Responsibility |
|---|---|
| SCT-013 | Non-invasive current sensing |
| ESP32 | Edge processing and data transmission |
| ADS1115 | External ADC option |
| PZEM-004T | Electrical measurement option |
| SDM120 / SDM630 | DIN-rail energy metering options |
| Mosquitto | MQTT message broker |
| Telegraf | Telemetry ingestion |
| InfluxDB | Time-series data storage |
| Grafana | Historical data visualization |
| Home Assistant | Automation and notifications |
| Streamlit | Interactive analytics prototype |

---

## 🛠️ Development Methodology

The project architecture was designed through ten development stages.

| Step | Development Stage | Key Focus |
|---|---|---|
| 01 | Architecture & Safety | System design, components, and safety |
| 02 | Sensing & Signal Conditioning | RMS, ADC sampling, and filtering |
| 03 | Calibration Strategy | Reference measurements and error analysis |
| 04 | ESP32 Firmware | Sampling, edge processing, and MQTT |
| 05 | MQTT & Home Assistant | Communication and sensor entities |
| 06 | Time-Series Storage | Telegraf, InfluxDB, and Grafana |
| 07 | Multi-Circuit Monitoring | Multiple channels and ADC limitations |
| 08 | Alerts & Automations | Threshold-based event detection |
| 09 | Electrical Metering | True power, voltage, and power factor |
| 10 | Deployment & Validation | Enclosure, OTA, backups, and testing |

---

## 💻 Technology Stack

**Programming & Application**
- Python
- Streamlit
- Pandas
- NumPy
- Plotly

**Embedded Systems & IoT**
- ESP32
- Arduino Framework
- SCT-013
- ADS1115
- PZEM-004T
- RS-485 Modbus

**Communication & Data Infrastructure**
- MQTT
- Mosquitto
- Telegraf
- InfluxDB
- Grafana
- Home Assistant

---

## 📐 Electrical & Analytical Concepts

The project explores fundamental electrical measurement and energy analytics concepts.

**Apparent Power**

S = Vrms × Irms

Unit: VA

**True Power**

P = Vrms × Irms × PF

Unit: W

**Energy Consumption**

Energy (kWh) = Power (W) × Time (hours) / 1000

**Electricity Cost**

Cost = Energy (kWh) × Tariff

**Measurement Error**

Error (%) = |Measured − Reference| / Reference × 100

These formulas explain the underlying concepts. Accurate real-world measurements require suitable metering hardware and correctly sampled electrical signals.

---

## 🌍 Real-World Applications

**Residential Energy Management**

Understand appliance-level electricity consumption and identify unnecessary standby usage.

**Hostels & PG Accommodation**

Monitor common-area lighting and shared electricity consumption patterns.

**Laboratories**

Track selected equipment usage and identify unusual energy consumption.

**Small Businesses**

Monitor refrigeration and operating-hour energy consumption.

**Shared Housing**

Provide usage estimates to help residents understand shared electricity expenses.

---

## ⚙️ Installation & Execution

### Prerequisites

- Python 3.10 or later.
- pip package manager.
- GitHub repository containing the project files.

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
streamlit run main.py
```

The application will open in your browser.

---

## 📁 Project Structure

```text
Smart-Home-Energy-Monitoring-System/
│
├── main.py
├── requirements.txt
└── README.md
```

---

## ☁️ Deployment

The Streamlit application can be deployed using **Streamlit Community Cloud**.

1. Upload the project files to GitHub.
2. Connect the GitHub repository to Streamlit Community Cloud.
3. Select `main.py` as the application entry point.
4. Deploy the application.

**Live Application:** Add the deployed application URL here.

---

## ⚠️ Current Implementation & Limitations

The current repository contains a **Streamlit-based software prototype using simulated IoT readings**.

### Implemented

- Interactive energy monitoring dashboard.
- Simulated multi-circuit measurements.
- Energy analytics and visualizations.
- Tariff-based cost estimation.
- Rule-based insights and alert demonstrations.
- MQTT JSON payload preview.
- Historical demo data and export functionality.

### Planned Integrations

- Physical ESP32 and sensor connectivity.
- Live MQTT broker communication.
- InfluxDB persistent storage.
- Grafana dashboards.
- Home Assistant notifications and automations.
- Secure OTA firmware deployment.

The proposed architecture represents the intended real-world integration pathway. These external services are not currently connected to the Streamlit prototype.

**Electrical Safety:** Never connect mains voltage directly to an ESP32 or ADC. Use appropriately rated equipment and qualified electricians for all mains-side installation.

---

## 🔮 Future Enhancements

- Real-time ESP32 telemetry integration.
- Live MQTT data ingestion.
- Persistent InfluxDB storage.
- Grafana dashboard integration.
- Home Assistant automation.
- Machine-learning-based energy forecasting.
- Appliance anomaly detection.
- Mobile notifications.
- Multi-location energy monitoring.
- Secure OTA firmware updates.

---

## 🧠 Skills Demonstrated

- Python Programming
- Streamlit Application Development
- Data Analysis
- Data Visualization
- IoT System Architecture
- MQTT Communication Concepts
- Energy Analytics
- Electrical Measurement Concepts
- Sensor Calibration Concepts
- Data Management
- Problem Solving

---
🚀 Live Demo

Experience the Smart Home Energy Monitoring System through the live interactive dashboard:

🔗 "Launch Smart Home Energy Monitoring Dashboard" (https://smart-home-energy-monitoring-system-bukgcwjerdtt9d7vjurwet.streamlit.app/)

Explore appliance monitoring, household energy consumption, electricity cost analysis, intelligent insights, and simulated automation through the Streamlit application.

Note: This is a software prototype with simulated readings and appliance controls. Physical IoT hardware integration is planned for future development.

## 🏁 Conclusion

The Smart Home Energy Monitoring System demonstrates how IoT architecture, embedded-system concepts, and Python-based analytics can be combined to improve visibility into electricity consumption.

By bringing together appliance-level monitoring, historical analysis, electricity cost estimation, and intelligent event detection, the project establishes a foundation for a scalable smart energy management solution.

---

## 📄 License

This project is distributed under the MIT License.

---

<p align="center">
  <b>Smart Home Energy Monitoring System</b><br>
  IoT | Energy Analytics | Intelligent Monitoring
  <br><br>
  Developed by <b>Sai</b><br>
  <a href="https://github.com/saibanait-ux">GitHub Profile</a>
</p>
