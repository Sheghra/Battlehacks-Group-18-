import streamlit as st
import pandas as pd
import datetime
import random
from datetime import timedelta

# ------------------ PAGE CONFIG ------------------
st.set_page_config(
    page_title="Discharge & Transcription Workflow",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------ CUSTOM DARK THEME CSS ------------------
st.markdown("""
<style>
body {
    background-color: #0e1117;
    color: #f0f2f6;
}
[data-testid="stAppViewContainer"] {
    background-color: #0e1117;
}
[data-testid="stHeader"] {
    background: rgba(0,0,0,0);
}
.block-container {
    padding-top: 1.5rem;
}
.card {
    background: rgba(255, 255, 255, 0.05);
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 4px 8px rgba(0,0,0,0.3);
    margin-bottom: 20px;
}
.metric-card {
    text-align: center;
    padding: 15px;
    border-radius: 15px;
    background: linear-gradient(145deg, #1a1d23, #21252b);
    color: #f0f2f6;
    box-shadow: inset 2px 2px 5px #0a0c10, inset -2px -2px 5px #2c313a;
}
</style>
""", unsafe_allow_html=True)

# ------------------ PAGE HEADER ------------------
st.title("🏥 Discharge & Medical Transcription Workflow System")
st.caption("Automating patient discharge clearances, tracking, and transcription management.")

# ------------------ DATE & TIME ------------------
col_dt1, col_dt2 = st.columns(2)
with col_dt1:
    st.markdown(f"**📅 Date:** {datetime.datetime.now().strftime('%A, %d %B %Y')}")
with col_dt2:
    st.markdown(f"**🕒 Time:** {datetime.datetime.now().strftime('%I:%M:%S %p')}")

# ------------------ SESSION STATE INIT ------------------
if 'discharge_data' not in st.session_state:
    st.session_state.discharge_data = pd.DataFrame(columns=[
        "Patient ID", "Discharge Order Time", "Pharmacy Clearance", 
        "Billing Clearance", "Nursing Clearance", "Final Authorization", "Status", "Transcript"
    ])

# ------------------ SIDEBAR ------------------
st.sidebar.header("➕ Add New Discharge Order")
patient_id = st.sidebar.text_input("Enter Patient ID")
add_btn = st.sidebar.button("Add to Workflow")

if add_btn:
    if patient_id:
        new_entry = pd.DataFrame([{
            "Patient ID": patient_id,
            "Discharge Order Time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Pharmacy Clearance": "Pending",
            "Billing Clearance": "Pending",
            "Nursing Clearance": "Pending",
            "Final Authorization": "Pending",
            "Status": "In Progress",
            "Transcript": ""
        }])
        st.session_state.discharge_data = pd.concat(
            [st.session_state.discharge_data, new_entry], ignore_index=True
        )
        st.sidebar.success(f"✅ Discharge initiated for {patient_id}")
    else:
        st.sidebar.error("⚠️ Please enter a valid Patient ID.")

# ------------------ MAIN SECTION ------------------
st.markdown('<div class="card">', unsafe_allow_html=True)
st.subheader("🔁 Department Clearance Workflow")

def simulate_clearance(patient_id):
    df = st.session_state.discharge_data
    idx = df[df["Patient ID"] == patient_id].index
    if not idx.empty:
        index = idx[0]
        df.loc[index, "Pharmacy Clearance"] = "Cleared"
        df.loc[index, "Billing Clearance"] = "Cleared"
        df.loc[index, "Nursing Clearance"] = "Cleared"
        df.loc[index, "Final Authorization"] = "Approved"
        df.loc[index, "Status"] = "Completed"
        df.loc[index, "Transcript"] = f"Discharge approved on {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        st.success(f"🎉 Discharge clearance completed for Patient {patient_id}")

selected_patient = st.selectbox(
    "Select a patient to simulate clearance workflow:",
    st.session_state.discharge_data["Patient ID"].unique() if not st.session_state.discharge_data.empty else [],
    key="patient_select"
)
if st.button("🚀 Run Workflow Simulation"):
    if selected_patient:
        simulate_clearance(selected_patient)
st.markdown('</div>', unsafe_allow_html=True)

# ------------------ DATA DISPLAY ------------------
st.markdown('<div class="card">', unsafe_allow_html=True)
st.subheader("📋 Discharge Records Table")
st.dataframe(
    st.session_state.discharge_data.style.set_properties(
        **{'background-color': '#161a20', 'color': '#f0f2f6', 'border-color': '#333'}
    ),
    use_container_width=True
)
st.markdown('</div>', unsafe_allow_html=True)

# ------------------ ANALYTICS ------------------
st.markdown('<div class="card">', unsafe_allow_html=True)
st.subheader("📊 Performance Analytics Dashboard")

if not st.session_state.discharge_data.empty:
    completed = len(st.session_state.discharge_data[st.session_state.discharge_data["Status"] == "Completed"])
    pending = len(st.session_state.discharge_data[st.session_state.discharge_data["Status"] != "Completed"])
    total = len(st.session_state.discharge_data)
    completion_rate = round((completed / total) * 100, 1) if total > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="metric-card"><h4>📋 Total Cases</h4><h2>{total}</h2></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><h4>✅ Completed</h4><h2>{completed}</h2></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><h4>⏳ Pending</h4><h2>{pending}</h2></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><h4>📈 Completion Rate</h4><h2>{completion_rate}%</h2></div>', unsafe_allow_html=True)

    st.progress(completion_rate / 100)
else:
    st.info("No discharge data available yet.")
st.markdown('</div>', unsafe_allow_html=True)

# ------------------ FOOTER ------------------
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown("""
**Input:** Discharge orders, department clearances, voice transcriptions.  
**Processing:** Workflow orchestration, real-time tracking, transcription.  
**Output:** Clearance status, final authorization, performance analytics.
""")
st.caption("© 2025 Smart Hospital Workflow System | Designed in Streamlit")
