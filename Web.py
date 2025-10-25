import streamlit as st
from collections import deque
import random
import pandas as pd
import datetime
import time
from datetime import timedelta

# ------------------- Data -------------------
modules_data = [
    {
        "id": 1,
        "category": "Clinical",
        "name": "Clinical Module",
        "modules": [
            {"id": 1, "name": "Unified Digital Registration & Appointment Scheduler"},
            {"id": 2, "name": "Digital Vitals Logging Module"},
            {"id": 3, "name": "Complaint & Query Management Portal"},
            {"id": 4, "name": "Consultation & E-Prescription Platform"},
            {"id": 5, "name": "Pharmacy Information System (PIS)"},
            {"id": 6, "name": "Triage Management Software"},
            {"id": 7, "name": "Diagnostics & Laboratory Information System (LIS)"},
            {"id": 8, "name": "Diagnostics & Therapeutic Information System (DTIS)"},
            {"id": 9, "name": "Hospital Billing Management Software"},
            {"id": 10, "name": "Drug Interactions & ADR Reporting Module"},
        ],
    },
    {
        "id": 2,
        "category": "Emergency",
        "name": "Emergency & Legal Modules",
        "modules": [
            {"id": 11, "name": "Emergency Case Management Software"},
            {"id": 12, "name": "Admission and Bed Management System"},
            {"id": 13, "name": "Medico-Legal Case (MLC) Documentation System"},
            {"id": 14, "name": "AMA (Against Medical Advice) Workflow Automation"},
            {"id": 15, "name": "Brought Dead Record System"},
            {"id": 16, "name": "Digital Security Logging System"},
        ],
    },
]

# ------------------- Streamlit App -------------------
st.set_page_config(page_title="Hospital Modules Dashboard", layout="wide")
st.title("🏥 Hospital Modules Dashboard")

# Sidebar
category_names = [cat["category"] for cat in modules_data]
selected_category = st.sidebar.selectbox("Select Module Category", category_names)
category = next((cat for cat in modules_data if cat["category"] == selected_category), None)

# ------------------- Queue Setup -------------------
DEFAULT_PATIENTS = 5
def initialize_session_state(num_patients):
    patient_ids = list(range(1, num_patients + 1))
    st.session_state.main_queue = deque(patient_ids)
    st.session_state.missed_queue = deque()
    st.session_state.served = []
    st.session_state.current_patient = None
    st.session_state.num_patients = num_patients

if "main_queue" not in st.session_state:
    initialize_session_state(DEFAULT_PATIENTS)

def call_next():
    if not st.session_state.main_queue:
        st.session_state.current_patient = None
        st.info("✅ All patients served or in missed queue.")
        return
    st.session_state.current_patient = st.session_state.main_queue.popleft()
    st.success(f"Calling Patient *{st.session_state.current_patient}*...")

def mark_absent():
    if st.session_state.current_patient is not None:
        if st.session_state.current_patient not in st.session_state.missed_queue:
            st.session_state.missed_queue.append(st.session_state.current_patient)
            st.warning(f"Patient *{st.session_state.current_patient}* marked absent.")
        st.session_state.current_patient = None

def mark_served():
    if st.session_state.current_patient is not None:
        st.session_state.served.append(st.session_state.current_patient)
        st.session_state.served.sort()
        st.success(f"Patient *{st.session_state.current_patient}* served successfully.")
        st.session_state.current_patient = None

# ------------------- Complaints -------------------
if "complaints" not in st.session_state:
    st.session_state.complaints = []

COMPLAINT_TIME = {
    "Bedsheet Change": 15,
    "Pillow Change": 10,
    "Water Problem": 25,
    "Cleaning Issue": 20,
    "Food Delivery Delay": 30,
    "AC / Fan Issue": 45,
    "Other": 30
}

def add_complaint(patient_id, room_no, complaint_type, description):
    allotted_time = COMPLAINT_TIME.get(complaint_type, 30)
    start_time = datetime.datetime.now()
    expected_completion = start_time + timedelta(minutes=allotted_time)
    complaint = {
        "Patient ID": patient_id,
        "Room No": room_no,
        "Complaint Type": complaint_type,
        "Description": description,
        "Allotted Time (min)": allotted_time,
        "Time Raised": start_time.strftime("%Y-%m-%d %H:%M:%S"),
        "Expected Completion": expected_completion.strftime("%Y-%m-%d %H:%M:%S"),
        "Status": "Pending"
    }
    st.session_state.complaints.append(complaint)

# ------------------- Vitals Data -------------------
if "patient_data" not in st.session_state:
    st.session_state.patient_data = []

# ------------------- LIS Data -------------------
if "lab_results" not in st.session_state:
    st.session_state.lab_results = []

# ------------------- TRIAGE -------------------
def calculate_risk_score(symptoms_count, vitals_score, history_factor):
    base_score = (symptoms_count * 5) + (vitals_score * 10)
    return int(base_score * history_factor)

# ------------------- MAIN MODULE DISPLAY -------------------
if category:
    st.header(f"{category['name']}")
    for module in category["modules"]:
        with st.expander(f"{module['id']}. {module['name']}"):
            st.write(f"Details about *{module['name']}* can be added here.")

            # --- Module 7: Diagnostics & Laboratory Information System (LIS) ---
            if module["id"] == 7:
                st.subheader("🧪 Diagnostics & Laboratory Information System (LIS)")
                st.markdown("Manage patient lab tests, record results, and track report status.")

                # Add New Lab Test Entry
                with st.form("lab_entry_form"):
                    pid = st.text_input("Patient ID", placeholder="Enter Patient ID (e.g., P001)")
                    test_name = st.selectbox("Select Test", [
                        "Complete Blood Count (CBC)",
                        "Blood Glucose",
                        "Liver Function Test (LFT)",
                        "Kidney Function Test (KFT)",
                        "X-Ray",
                        "MRI Scan",
                        "Urine Test",
                        "COVID-19 RTPCR",
                        "Other"
                    ])
                    lab_tech = st.text_input("Lab Technician ID (e.g., LT01)")
                    status = st.selectbox("Status", ["Sample Collected", "In Progress", "Completed"])
                    remarks = st.text_area("Remarks / Observations", "")
                    submitted = st.form_submit_button("Add Test Record")

                    if submitted:
                        if pid and lab_tech:
                            st.session_state.lab_results.append({
                                "Timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "Patient ID": pid,
                                "Test Name": test_name,
                                "Technician ID": lab_tech,
                                "Status": status,
                                "Remarks": remarks
                            })
                            st.success(f"✅ Test '{test_name}' added for Patient {pid}")
                        else:
                            st.error("⚠ Please fill all mandatory fields.")

                # Show Lab Results
                if st.session_state.lab_results:
                    st.markdown("### 🧾 Lab Test Records")
                    df = pd.DataFrame(st.session_state.lab_results).sort_values(by="Timestamp", ascending=False)
                    st.dataframe(df, use_container_width=True)

                # Download Lab Records
                if st.session_state.lab_results:
                    csv = pd.DataFrame(st.session_state.lab_results).to_csv(index=False).encode("utf-8")
                    st.download_button(
                        "⬇️ Download All Lab Reports (CSV)",
                        data=csv,
                        file_name="lab_records.csv",
                        mime="text/csv"
                    )

            # Existing Modules Continue Below (Vitals, Queue, Complaints, etc.)
            # --- Module 1: Queue ---
            elif module["id"] == 1:
                st.subheader("🎯 Unified Digital Registration & Appointment Scheduler")
                n_patients = st.sidebar.number_input("Number of Patients", 1, 100, DEFAULT_PATIENTS)
                if st.sidebar.button("Reset Simulation 🔄"):
                    initialize_session_state(n_patients)
                if st.button("Call Next ▶"):
                    call_next()
                if st.session_state.current_patient:
                    st.info(f"🧑‍⚕ Current Patient: {st.session_state.current_patient}")
                    colA, colB = st.columns(2)
                    with colA:
                        if st.button("Absent ❌"):
                            mark_absent()
                    with colB:
                        if st.button("Served ✅"):
                            mark_served()
                st.write("*Main Queue:*", list(st.session_state.main_queue))
                st.write("*Missed:*", list(st.session_state.missed_queue))
                st.write("*Served:*", st.session_state.served)

            # --- Module 2: Vitals ---
            elif module["id"] == 2:
                st.subheader("💓 Digital Vitals Logging Module (Dark Mode)")
                st.markdown("""
                <style>
                    .stApp {background-color:#0e1117;color:#fafafa;}
                    h1,h2,h3,h4{color:#00ffff !important;}
                    div[data-testid="stMetricValue"]{color:#00ffb3 !important;}
                    .stTextInput,.stNumberInput,.stSelectbox,textarea{
                        background-color:#1e222a !important;color:white !important;
                    }
                </style>
                """, unsafe_allow_html=True)
                clock_placeholder = st.empty()
                def show_time():
                    current_time = datetime.datetime.now().strftime("%A, %d %B %Y | %I:%M:%S %p")
                    clock_placeholder.markdown(
                        f"<h4 style='text-align:center;color:#00ffff;'>🕒 {current_time}</h4>",unsafe_allow_html=True)
                show_time()
                col1,col2,col3=st.columns(3)
                with col1: pid=st.text_input("Patient ID")
                with col2: nid=st.text_input("Nurse ID (e.g., N001)")
                with col3: bp=st.text_input("Blood Pressure (mmHg)","120/80")
                col4,col5,col6=st.columns(3)
                with col4: hr=st.number_input("Heart Rate (BPM)",30,200,75)
                with col5: temp=st.number_input("Temperature (°F)",90.0,108.0,98.6)
                with col6: oxy=st.number_input("Oxygen (%)",50,100,98)
                if st.button("💾 Save Vitals"):
                    if not pid or not nid: st.error("⚠ Enter Patient ID and Nurse ID!")
                    else:
                        st.session_state.patient_data.append({
                            "Timestamp":datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "Patient ID":pid,"Nurse ID":nid,
                            "Blood Pressure":bp,"Heart Rate":hr,
                            "Temperature":temp,"Oxygen Saturation":oxy
                        })
                        st.success(f"✅ Saved for {pid} by Nurse {nid}")
                        show_time()
                if st.session_state.patient_data:
                    st.dataframe(pd.DataFrame(st.session_state.patient_data).sort_values(by="Timestamp",ascending=False))

else:
    st.warning("No category selected.")

st.markdown("---")
st.caption("Developed with ❤️ using Streamlit | Unified Clinical Dashboard (Queue + Vitals + Complaints + Pharmacy + LIS + Triage)")
