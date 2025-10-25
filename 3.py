import streamlit as st
import datetime
import pandas as pd
import time
import plotly.graph_objects as go
import plotly.express as px

# -------------------- Page Config --------------------
st.set_page_config(page_title="Digital Vitals Patient Portal", layout="wide")

# -------------------- Dark Mode Styling --------------------
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    div[data-testid="stMetricValue"] {
        color: #00ffb3 !important;
    }
    .stTextInput, .stNumberInput, .stSelectbox, textarea {
        background-color: #1e222a !important;
        color: white !important;
    }
    h1, h2, h3, h4 {
        color: #00ffff !important;
    }
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }
    .alert-critical { background-color: #ff4444; padding: 10px; border-radius: 5px; margin: 5px 0; }
    .alert-warning { background-color: #ffaa00; padding: 10px; border-radius: 5px; margin: 5px 0; }
    .alert-info { background-color: #0099ff; padding: 10px; border-radius: 5px; margin: 5px 0; }
    .vital-card { background-color: #1e222a; padding: 15px; border-radius: 10px; margin: 5px 0; border-left: 4px solid #00ffff; }
</style>
""", unsafe_allow_html=True)

# -------------------- Initialize Session Storage --------------------
if "patient_data" not in st.session_state:
    st.session_state.patient_data = []
if "emr_updates" not in st.session_state:
    st.session_state.emr_updates = []
if "alerts" not in st.session_state:
    st.session_state.alerts = []

# -------------------- Medical Standards --------------------
VITAL_RANGES = {
    "heart_rate": {"min": 60, "max": 100, "critical_min": 40, "critical_max": 140},
    "temperature": {"min": 97.0, "max": 99.0, "critical_min": 95.0, "critical_max": 104.0},
    "oxygen": {"min": 95, "max": 100, "critical_min": 90, "critical_max": 100},
    "systolic": {"min": 90, "max": 120, "critical_min": 70, "critical_max": 180},
    "diastolic": {"min": 60, "max": 80, "critical_min": 40, "critical_max": 120}
}

# -------------------- Helper Functions --------------------
def check_abnormal_vitals(patient_id, vitals):
    """Check for abnormal vital signs and generate alerts"""
    alerts = []
    
    # Parse blood pressure
    try:
        systolic, diastolic = map(int, vitals['blood_pressure'].split('/'))
    except:
        systolic, diastolic = 120, 80
    
    # Heart Rate check
    if vitals['heart_rate'] < VITAL_RANGES["heart_rate"]["critical_min"]:
        alerts.append(("CRITICAL", f"🚨 Patient {patient_id}: Critically LOW Heart Rate ({vitals['heart_rate']} BPM)"))
    elif vitals['heart_rate'] > VITAL_RANGES["heart_rate"]["critical_max"]:
        alerts.append(("CRITICAL", f"🚨 Patient {patient_id}: Critically HIGH Heart Rate ({vitals['heart_rate']} BPM)"))
    elif vitals['heart_rate'] < VITAL_RANGES["heart_rate"]["min"]:
        alerts.append(("WARNING", f"⚠️ Patient {patient_id}: Low Heart Rate ({vitals['heart_rate']} BPM)"))
    elif vitals['heart_rate'] > VITAL_RANGES["heart_rate"]["max"]:
        alerts.append(("WARNING", f"⚠️ Patient {patient_id}: High Heart Rate ({vitals['heart_rate']} BPM)"))
    
    # Temperature check
    if vitals['temperature'] < VITAL_RANGES["temperature"]["critical_min"]:
        alerts.append(("CRITICAL", f"🚨 Patient {patient_id}: Critically LOW Temperature ({vitals['temperature']}°F)"))
    elif vitals['temperature'] > VITAL_RANGES["temperature"]["critical_max"]:
        alerts.append(("CRITICAL", f"🚨 Patient {patient_id}: Critically HIGH Temperature ({vitals['temperature']}°F)"))
    elif vitals['temperature'] < VITAL_RANGES["temperature"]["min"]:
        alerts.append(("WARNING", f"⚠️ Patient {patient_id}: Low Temperature ({vitals['temperature']}°F)"))
    elif vitals['temperature'] > VITAL_RANGES["temperature"]["max"]:
        alerts.append(("WARNING", f"⚠️ Patient {patient_id}: Fever Detected ({vitals['temperature']}°F)"))
    
    # Oxygen check
    if vitals['oxygen'] < VITAL_RANGES["oxygen"]["critical_min"]:
        alerts.append(("CRITICAL", f"🚨 Patient {patient_id}: Critically LOW Oxygen ({vitals['oxygen']}%)"))
    elif vitals['oxygen'] < VITAL_RANGES["oxygen"]["min"]:
        alerts.append(("WARNING", f"⚠️ Patient {patient_id}: Low Oxygen Saturation ({vitals['oxygen']}%)"))
    
    # Blood Pressure check
    if systolic < VITAL_RANGES["systolic"]["critical_min"] or diastolic < VITAL_RANGES["diastolic"]["critical_min"]:
        alerts.append(("CRITICAL", f"🚨 Patient {patient_id}: Critically LOW Blood Pressure ({vitals['blood_pressure']})"))
    elif systolic > VITAL_RANGES["systolic"]["critical_max"] or diastolic > VITAL_RANGES["diastolic"]["critical_max"]:
        alerts.append(("CRITICAL", f"🚨 Patient {patient_id}: Critically HIGH Blood Pressure ({vitals['blood_pressure']})"))
    elif systolic > VITAL_RANGES["systolic"]["max"] or diastolic > VITAL_RANGES["diastolic"]["max"]:
        alerts.append(("WARNING", f"⚠️ Patient {patient_id}: High Blood Pressure ({vitals['blood_pressure']})"))
    elif systolic < VITAL_RANGES["systolic"]["min"] or diastolic < VITAL_RANGES["diastolic"]["min"]:
        alerts.append(("WARNING", f"⚠️ Patient {patient_id}: Low Blood Pressure ({vitals['blood_pressure']})"))
    
    return alerts

def add_emr_update(patient_id, nurse_id, update_type, details):
    """Add EMR update entry"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.emr_updates.append({
        "Timestamp": timestamp,
        "Patient ID": patient_id,
        "Nurse ID": nurse_id,
        "Update Type": update_type,
        "Details": details
    })

def create_vitals_chart(patient_data, patient_id):
    """Create trend charts for patient vitals"""
    patient_records = [record for record in patient_data if record["Patient ID"] == patient_id]
    
    if len(patient_records) < 2:
        return None
    
    df = pd.DataFrame(patient_records)
    df['Timestamp'] = pd.to_datetime(df['Timestamp'])
    df = df.sort_values('Timestamp')
    
    fig = go.Figure()
    
    # Heart Rate trend
    fig.add_trace(go.Scatter(
        x=df['Timestamp'], 
        y=df['Heart Rate (BPM)'],
        name='Heart Rate',
        line=dict(color='#ff4444', width=3),
        mode='lines+markers'
    ))
    
    # Temperature trend
    fig.add_trace(go.Scatter(
        x=df['Timestamp'], 
        y=df['Temperature (°F)'],
        name='Temperature',
        line=dict(color='#ffaa00', width=3),
        mode='lines+markers',
        yaxis='y2'
    ))
    
    fig.update_layout(
        title=f"Vital Signs Trend - Patient {patient_id}",
        xaxis_title="Time",
        yaxis_title="Heart Rate (BPM)",
        yaxis2=dict(
            title="Temperature (°F)",
            overlaying='y',
            side='right'
        ),
        template="plotly_dark",
        height=300
    )
    
    return fig

# -------------------- Header --------------------
st.markdown("<h1 style='text-align:center;'>🏥 Digital Vitals Portal</h1>", unsafe_allow_html=True)
st.markdown("<h4 style='text-align:center; color:#00ffff;'>Real-Time Patient Monitoring & EMR System</h4>", unsafe_allow_html=True)
st.markdown("---")

# -------------------- Live Clock --------------------
clock_placeholder = st.empty()
def show_time():
    current_time = datetime.datetime.now().strftime("%A, %d %B %Y | %I:%M:%S %p")
    clock_placeholder.markdown(
        f"<h3 style='text-align:center; color:#00ffff;'>🕒 {current_time}</h3>",
        unsafe_allow_html=True
    )
show_time()

# -------------------- Alert Dashboard --------------------
if st.session_state.alerts:
    st.markdown("### 🚨 Active Alerts")
    for alert_level, alert_message in st.session_state.alerts[-5:]:  # Show last 5 alerts
        alert_class = "alert-critical" if alert_level == "CRITICAL" else "alert-warning"
        st.markdown(f'<div class="{alert_class}">{alert_message}</div>', unsafe_allow_html=True)

# -------------------- Input Section --------------------
st.subheader("Enter Patient Vitals")

col1, col2, col3 = st.columns(3)
with col1:
    patient_id = st.text_input("Patient ID")
with col2:
    nurse_id = st.text_input("Nurse ID (e.g., N001)")
with col3:
    blood_pressure = st.text_input("Blood Pressure (mmHg)", value="120/80")

col4, col5, col6 = st.columns(3)
with col4:
    heart_rate = st.number_input("Heart Rate (BPM)", min_value=30, max_value=200, value=75)
with col5:
    temperature = st.number_input("Temperature (°F)", min_value=90.0, max_value=108.0, value=98.6)
with col6:
    oxygen = st.number_input("Oxygen Saturation (%)", min_value=50, max_value=100, value=98)

# EMR Update Section
st.subheader("📝 EMR Updates")
emr_update_type = st.selectbox("Update Type", 
    ["Medication Administered", "Procedure Performed", "Condition Update", "Notes", "Other"])
emr_details = st.text_area("Update Details")

# -------------------- Save Data --------------------
col_save1, col_save2 = st.columns(2)
with col_save1:
    if st.button("💾 Save Vitals to Portal", use_container_width=True):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if not patient_id or not nurse_id:
            st.error("⚠️ Please enter both Patient ID and Nurse ID before saving.")
        else:
            # Store vitals
            st.session_state.patient_data.append({
                "Timestamp": timestamp,
                "Patient ID": patient_id,
                "Nurse ID": nurse_id,
                "Blood Pressure": blood_pressure,
                "Heart Rate (BPM)": heart_rate,
                "Temperature (°F)": temperature,
                "Oxygen Saturation (%)": oxygen
            })
            
            # Check for abnormal values and generate alerts
            vitals = {
                'heart_rate': heart_rate,
                'temperature': temperature,
                'oxygen': oxygen,
                'blood_pressure': blood_pressure
            }
            new_alerts = check_abnormal_vitals(patient_id, vitals)
            st.session_state.alerts.extend(new_alerts)
            
            st.success(f"✅ Data saved for Patient ID: {patient_id} by Nurse ID: {nurse_id}")

with col_save2:
    if st.button("📝 Add EMR Update", use_container_width=True):
        if patient_id and nurse_id and emr_details:
            add_emr_update(patient_id, nurse_id, emr_update_type, emr_details)
            st.success("✅ EMR update recorded successfully")
        else:
            st.error("Please fill all EMR update fields")

st.markdown("---")

# -------------------- Dashboard Display --------------------
tab1, tab2, tab3, tab4 = st.tabs(["📊 Patient Dashboard", "💾 Stored Vitals", "📝 EMR Updates", "📈 Analytics"])

with tab1:
    st.subheader("Patient Monitoring Dashboard")
    
    if patient_id:
        st.markdown("### 🔹 Current Entry Summary")
        colA, colB, colC, colD, colE = st.columns(5)
        colA.metric("🆔 Patient ID", patient_id)
        colB.metric("🧑‍⚕️ Nurse ID", nurse_id if nurse_id else "N/A")
        colC.metric("❤️ Heart Rate", f"{heart_rate} BPM")
        colD.metric("🌡️ Temp", f"{temperature} °F")
        colE.metric("🩸 Oxygen", f"{oxygen} %")
        
        # Vitals trend chart
        if st.session_state.patient_data:
            chart = create_vitals_chart(st.session_state.patient_data, patient_id)
            if chart:
                st.plotly_chart(chart, use_container_width=True)

with tab2:
    st.subheader("📋 Saved Patient Vitals")
    if len(st.session_state.patient_data) > 0:
        df = pd.DataFrame(st.session_state.patient_data)
        df = df.sort_values(by="Timestamp", ascending=False)
        st.dataframe(df, use_container_width=True)
        
        # Export option
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Export Vitals Data",
            data=csv,
            file_name=f"patient_vitals_{datetime.datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("No vital records saved yet. Add data and click **Save Vitals to Portal**.")

with tab3:
    st.subheader("📝 Electronic Medical Record Updates")
    if len(st.session_state.emr_updates) > 0:
        emr_df = pd.DataFrame(st.session_state.emr_updates)
        emr_df = emr_df.sort_values(by="Timestamp", ascending=False)
        
        for _, record in emr_df.iterrows():
            with st.container():
                st.markdown(f"""
                <div class="vital-card">
                    <strong>{record['Timestamp']}</strong> | Patient: {record['Patient ID']} | Nurse: {record['Nurse ID']}<br>
                    <strong>Type:</strong> {record['Update Type']}<br>
                    <strong>Details:</strong> {record['Details']}
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No EMR updates recorded yet.")

with tab4:
    st.subheader("📈 Analytics & Overview")
    
    if st.session_state.patient_data:
        df = pd.DataFrame(st.session_state.patient_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Patient activity
            patient_count = df['Patient ID'].nunique()
            nurse_count = df['Nurse ID'].nunique()
            total_readings = len(df)
            
            st.metric("Unique Patients", patient_count)
            st.metric("Active Nurses", nurse_count)
            st.metric("Total Vitals Readings", total_readings)
        
        with col2:
            # Alert statistics
            critical_alerts = len([a for a in st.session_state.alerts if a[0] == "CRITICAL"])
            warning_alerts = len([a for a in st.session_state.alerts if a[0] == "WARNING"])
            
            st.metric("🚨 Critical Alerts", critical_alerts)
            st.metric("⚠️ Warning Alerts", warning_alerts)
        
        # Recent activity chart
        if len(df) > 1:
            df['Timestamp'] = pd.to_datetime(df['Timestamp'])
            daily_counts = df.groupby(df['Timestamp'].dt.date).size()
            
            fig = px.bar(
                x=daily_counts.index, 
                y=daily_counts.values,
                title="Daily Vitals Readings",
                labels={'x': 'Date', 'y': 'Number of Readings'}
            )
            st.plotly_chart(fig, use_container_width=True)

# -------------------- Footer --------------------
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:gray;'>Developed for Smart Health Hackathon 2025 | Real-Time Digital Health Monitoring</p>",
    unsafe_allow_html=True
)