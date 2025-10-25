import streamlit as st
import pandas as pd

# --- Configuration ---
# Simple Risk Scoring Function (Placeholder for a complex AI model)
def calculate_risk_score(symptoms_count, vitals_score, history_factor):
    """
    A simplified scoring logic: (Symptom Weight) + (Vitals Weight) * History Factor
    In a real system, this would be a trained AI/ML model.
    """
    base_score = (symptoms_count * 5) + (vitals_score * 10)
    final_score = base_score * history_factor
    return int(final_score)

# --- Streamlit App Layout ---
st.set_page_config(layout="centered", page_title="Pre-Hospital Triage System")

st.title("🚑 Pre-Hospital Triage Management")
st.markdown("---")

st.header("Patient Data Input (Ambulance Crew)")

# --- Input Fields ---
col1, col2 = st.columns(2)

with col1:
    patient_id = st.text_input("Patient ID", value="P-1001", max_chars=10)
    age = st.number_input("Age", min_value=0, max_value=120, value=45)
    
    # Simple Symptoms Checklist
    st.subheader("Symptoms & Condition")
    fever = st.checkbox("Severe Fever / Sepsis concern")
    chest_pain = st.checkbox("Severe Chest Pain / Difficulty Breathing")
    major_trauma = st.checkbox("Major Trauma / Uncontrolled Bleeding")
    
    symptoms_count = sum([fever, chest_pain, major_trauma]) # Calculate a simple count

with col2:
    # Vitals Input (Simulated Vitals Score)
    st.subheader("Vitals Input (GCS/RTS)")
    systolic_bp = st.number_input("Systolic BP (mmHg)", min_value=50, max_value=250, value=110)
    resp_rate = st.number_input("Respiratory Rate (breaths/min)", min_value=5, max_value=60, value=16)
    
    # Very simplified vitals scoring: lower BP or extreme RR gives higher score
    vitals_score = 0
    if systolic_bp < 90: vitals_score += 3
    if resp_rate < 10 or resp_rate > 30: vitals_score += 2

    # Medical History Factor
    st.subheader("Medical History")
    comorbidities = st.selectbox("Pre-existing Conditions", ["None", "Hypertension/Diabetes", "Known Cardiac/Respiratory Disease"])
    
    history_factor = 1.0
    if comorbidities == "Hypertension/Diabetes": history_factor = 1.2
    if comorbidities == "Known Cardiac/Respiratory Disease": history_factor = 1.5

st.markdown("---")

# --- Processing & Output ---
if st.button("Calculate Triage Score & Alert Hospital"):
    
    # 1. Processing: Calculate Risk Score
    risk_score = calculate_risk_score(symptoms_count, vitals_score, history_factor)
    
    # 2. Assign Priority Level
    if risk_score >= 40:
        priority_level = "Level 1 (Resuscitation)"
        triage_assignment = "Trauma Bay / OR Prep"
        staff_alert = "Critical Team RED Alert"
        color = "red"
    elif risk_score >= 20:
        priority_level = "Level 2 (Emergency)"
        triage_assignment = "Emergency Room (Priority Bed)"
        staff_alert = "Emergency Team YELLOW Alert"
        color = "orange"
    else:
        priority_level = "Level 3 (Urgent)"
        triage_assignment = "Urgent Care Triage"
        staff_alert = "Triage Nurse GREEN Alert"
        color = "green"

    # --- Output Display ---
    st.header("✅ Hospital Alert & Triage Assignment")
    
    st.markdown(f"**Patient ID:** `{patient_id}` | **Calculated Risk Score:** <span style='font-size:24px; color:{color};'>**{risk_score}**</span>", unsafe_allow_html=True)
    
    # EMR Update / Priority Score
    st.info(f"**Priority Score (for EMR Update):** {risk_score}")
    
    st.markdown("### Triage Queue Assignment & Staff Alerts")
    
    # Triage Queue Assignment
    st.markdown(f"""
        - **Triage Level:** **{priority_level}**
        - **Destination:** **{triage_assignment}**
        - **Staff Alert Status:** **{staff_alert}**
    """)
    
    # Staff Preparation/Instrument Ready
    if priority_level == "Level 1 (Resuscitation)":
        st.error("🚨 **Immediate Action Required:** Prepare Operating Room, Call Trauma Surgeon, Ventilator Standby.")
    elif priority_level == "Level 2 (Emergency)":
        st.warning("⚠️ **Prepare:** Cardiac Monitor ready, STAT Labs ordered, Notify Internal Medicine.")
    else:
        st.success("👍 **Prepare:** Standard Triage Assessment, Notify On-Call Physician.")

    # Data Movement Simulation
    st.subheader("Data Movement Confirmation")
    st.dataframe(pd.DataFrame({
        "Input Key": ["Patient ID", "Symptoms Count", "Vitals Score", "History Factor"],
        "Value": [patient_id, symptoms_count, vitals_score, history_factor]
    }))
    
    st.caption("This data is instantly transmitted to the hospital's EMR and Triage System.")