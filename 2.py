import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="Patient Complaint Tracker", layout="wide")

# -------------------- Initialize session state --------------------
if "complaints" not in st.session_state:
    st.session_state.complaints = []

# -------------------- Complaint Time Mapping --------------------
COMPLAINT_TIME = {
    "Bedsheet Change": 15,
    "Pillow Change": 10,
    "Water Problem": 25,
    "Cleaning Issue": 20,
    "Food Delivery Delay": 30,
    "AC / Fan Issue": 45,
    "Other": 30
}

# -------------------- Helper Function --------------------
def add_complaint(patient_id, room_no, complaint_type, description):
    allotted_time = COMPLAINT_TIME.get(complaint_type, 30)  # default 30 min
    start_time = datetime.now()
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

def update_status(index, new_status):
    st.session_state.complaints[index]["Status"] = new_status

# -------------------- Sidebar --------------------
st.sidebar.title("Complaint Registration")

with st.sidebar.form("complaint_form"):
    patient_id = st.text_input("Patient ID")
    room_no = st.text_input("Room Number / Bed ID")
    complaint_type = st.selectbox(
        "Complaint Type",
        list(COMPLAINT_TIME.keys())
    )
    description = st.text_area("Additional Description (optional)")
    submitted = st.form_submit_button("Register Complaint")

    if submitted:
        if patient_id and room_no:
            add_complaint(patient_id, room_no, complaint_type, description)
            st.success(f"✅ Complaint for '{complaint_type}' registered successfully! Allotted time: {COMPLAINT_TIME[complaint_type]} minutes")
        else:
            st.error("Please fill in all required fields (Patient ID and Room Number).")

# -------------------- Main Page --------------------
st.title("🩺 Patient Complaint Tracker Dashboard")

if st.session_state.complaints:
    df = pd.DataFrame(st.session_state.complaints)
    
    st.subheader("📋 All Complaints")
    st.dataframe(df, use_container_width=True)
    
    st.subheader("🔄 Update Complaint Status")
    for i, c in enumerate(st.session_state.complaints):
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            st.write(f"**{c['Complaint Type']}** — Patient ID: {c['Patient ID']} (Room {c['Room No']})")
        with col2:
            new_status = st.selectbox(
                "Change Status",
                ["Pending", "In Progress", "Completed"],
                key=f"status_{i}",
                index=["Pending", "In Progress", "Completed"].index(c["Status"])
            )
        with col3:
            if st.button("Update", key=f"update_{i}"):
                update_status(i, new_status)
                st.success(f"Status updated to **{new_status}** for Room {c['Room No']}")
else:
    st.info("No complaints registered yet. Use the sidebar to add one.")

# -------------------- Footer --------------------
st.markdown("---")
st.caption("Developed for Hospital Operations Hackathon 🏥")