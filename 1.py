import streamlit as st
from collections import deque
import random
from datetime import datetime, timedelta

st.set_page_config(page_title="Patient Queue Simulator", layout="wide")

# --- Default Configuration ---
DEFAULT_PATIENTS = 5

# --- Initialize session state ---
def initialize_session_state(num_patients):
    """Resets all session state variables for a new simulation."""
    patient_ids = list(range(1, num_patients + 1))
    
    # Initialize patient data with appointment dates
    today = datetime.now().date()
    st.session_state.patient_data = {}
    for patient_id in patient_ids:
        # Assign random dates within the next 7 days for demo purposes
        days_offset = random.randint(0, 6)
        appointment_date = today + timedelta(days=days_offset)
        st.session_state.patient_data[patient_id] = {
            'original_date': appointment_date,
            'current_date': appointment_date,
            'reschedule_count': 0
        }
    
    st.session_state.main_queue = deque(patient_ids) 
    st.session_state.missed_queue = deque()
    st.session_state.served = []
    st.session_state.current_patient = None
    st.session_state.num_patients = num_patients

if "main_queue" not in st.session_state:
    initialize_session_state(DEFAULT_PATIENTS)

# --- Queue class helper functions ---
def call_next():
    if not st.session_state.main_queue:
        st.session_state.current_patient = None
        st.info("✅ All patients have been served or are in the missed queue.")
        return
    st.session_state.current_patient = st.session_state.main_queue.popleft()
    st.success(f"Calling Patient **{st.session_state.current_patient}**...")

def mark_absent():
    if st.session_state.current_patient is not None:
        if st.session_state.current_patient not in st.session_state.missed_queue:
            st.session_state.missed_queue.append(st.session_state.current_patient)
            st.warning(f"Patient **{st.session_state.current_patient}** marked absent and moved to missed queue.")
        st.session_state.current_patient = None

def mark_served():
    if st.session_state.current_patient is not None:
        st.session_state.served.append(st.session_state.current_patient)
        st.session_state.served.sort()
        st.success(f"Patient **{st.session_state.current_patient}** served successfully.")
        st.session_state.current_patient = None

def patient_returns(patient_id):
    missed_list = list(st.session_state.missed_queue)
    try:
        missed_list.remove(patient_id)
        st.session_state.missed_queue = deque(missed_list)
        st.session_state.main_queue.appendleft(patient_id)
        st.info(f"Patient **{patient_id}** returned — re-added to the front of the main queue.")
    except ValueError:
        st.error(f"Patient {patient_id} not found in missed list.")

def reschedule_patient(patient_id, new_date):
    """Reschedule a patient's appointment to a new date"""
    if patient_id in st.session_state.patient_data:
        # Update the patient's current appointment date
        st.session_state.patient_data[patient_id]['current_date'] = new_date
        st.session_state.patient_data[patient_id]['reschedule_count'] += 1
        
        # Remove patient from all queues when rescheduled
        if patient_id in st.session_state.main_queue:
            # Convert deque to list to remove the patient
            main_list = list(st.session_state.main_queue)
            main_list.remove(patient_id)
            st.session_state.main_queue = deque(main_list)
        
        if patient_id in st.session_state.missed_queue:
            missed_list = list(st.session_state.missed_queue)
            missed_list.remove(patient_id)
            st.session_state.missed_queue = deque(missed_list)
        
        # Clear current patient if this is the one being rescheduled
        if st.session_state.current_patient == patient_id:
            st.session_state.current_patient = None
            
        st.success(f"Patient **{patient_id}** rescheduled to **{new_date.strftime('%Y-%m-%d')}**")
        return True
    return False

# --- Sidebar for Configuration ---
with st.sidebar:
    st.header("⚙️ Simulation Setup")
    
    n_patients = st.number_input(
        "Enter $N$ (Number of Patients):",
        min_value=1,
        max_value=100,
        value=st.session_state.get("num_patients", DEFAULT_PATIENTS),
        step=1
    )
    
    if st.button("Start New Simulation 🔄", type="primary"):
        initialize_session_state(n_patients)
        st.success(f"Simulation reset with **{n_patients}** patients (IDs 1 to {n_patients}).")

# --- Main Layout ---
st.title("🏥 Patient Queue Management Simulator")
st.write(f"Simulate a queue for **{st.session_state.num_patients}** patients. Patient IDs are 1 to {st.session_state.num_patients}.")

col1, col2 = st.columns([2, 1])

with col1:
    st.header("🎯 Actions")
    
    if st.button("Call Next Patient ▶️", use_container_width=True):
        call_next()

    st.markdown("---")
    
    # Display and actions for the current patient
    if st.session_state.current_patient:
        current_id = st.session_state.current_patient
        patient_info = st.session_state.patient_data.get(current_id, {})
        appointment_date = patient_info.get('current_date', 'Unknown')
        reschedule_count = patient_info.get('reschedule_count', 0)
        
        st.subheader(f"🧑‍⚕️ Current Patient: **{current_id}**")
        st.write(f"**Appointment Date:** {appointment_date}")
        if reschedule_count > 0:
            st.write(f"**Rescheduled:** {reschedule_count} time(s)")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("Mark Absent ❌", use_container_width=True):
                mark_absent()
        with c2:
            if st.button("Mark Served ✅", use_container_width=True):
                mark_served()

    else:
        st.info("No current patient. Click 'Call Next Patient' to begin or continue.")

    # Section for returning patients
    if st.session_state.missed_queue:
        st.divider()
        st.subheader("🔁 Patient Returns")
        missed_list = sorted(list(st.session_state.missed_queue))
        
        patient_to_return = st.selectbox(
            "Select returning patient to rejoin the queue:", 
            options=missed_list,
            key="return_select"
        )
        
        if st.button("Rejoin Queue ↩️", use_container_width=True):
            if patient_to_return:
                 patient_returns(patient_to_return)

    # Section for rescheduling appointments
    st.divider()
    st.subheader("📅 Reschedule Appointment")
    
    # Get all patients (including those not currently in queues)
    all_patients = list(range(1, st.session_state.num_patients + 1))
    
    patient_to_reschedule = st.selectbox(
        "Select patient to reschedule:",
        options=all_patients,
        key="reschedule_select"
    )
    
    if patient_to_reschedule:
        patient_info = st.session_state.patient_data.get(patient_to_reschedule, {})
        current_date = patient_info.get('current_date', datetime.now().date())
        original_date = patient_info.get('original_date', current_date)
        reschedule_count = patient_info.get('reschedule_count', 0)
        
        st.write(f"**Current Appointment:** {current_date}")
        st.write(f"**Original Appointment:** {original_date}")
        st.write(f"**Times Rescheduled:** {reschedule_count}")
    
    # Date selector for new appointment
    min_date = datetime.now().date()
    max_date = min_date + timedelta(days=30)
    new_appointment_date = st.date_input(
        "Select new appointment date:",
        value=min_date + timedelta(days=7),
        min_value=min_date,
        max_value=max_date,
        key="new_date"
    )
    
    if st.button("Reschedule Appointment 📅", use_container_width=True):
        if patient_to_reschedule and new_appointment_date:
            reschedule_patient(patient_to_reschedule, new_appointment_date)
        else:
            st.error("Please select a patient and a new appointment date.")

with col2:
    st.header("📋 Queue Status")
    
    st.subheader("Main Queue (Waiting)")
    queue_display = []
    for patient_id in st.session_state.main_queue:
        patient_info = st.session_state.patient_data.get(patient_id, {})
        appointment_date = patient_info.get('current_date', 'Unknown')
        queue_display.append(f"{patient_id} ({appointment_date})")
    
    st.code(f"[{', '.join(queue_display)}]" if queue_display else "— Empty —")
    st.caption("Patients are served from the left (First-In, First-Out).")

    st.subheader("Missed Queue (Absent)")
    missed_display = []
    for patient_id in st.session_state.missed_queue:
        patient_info = st.session_state.patient_data.get(patient_id, {})
        appointment_date = patient_info.get('current_date', 'Unknown')
        missed_display.append(f"{patient_id} ({appointment_date})")
    
    st.code(f"[{', '.join(missed_display)}]" if missed_display else "— None —")
    st.caption("Patients here can rejoin the main queue at the front.")

    st.subheader("Served Patients")
    st.code(f"[{', '.join(map(str, st.session_state.served))}]" or "— None —")
    
    # Display patient appointment information
    st.subheader("📊 Patient Appointments")
    for patient_id in range(1, st.session_state.num_patients + 1):
        if patient_id in st.session_state.patient_data:
            info = st.session_state.patient_data[patient_id]
            status = ""
            if patient_id in st.session_state.served:
                status = "✅ Served"
            elif patient_id == st.session_state.current_patient:
                status = "🎯 Current"
            elif patient_id in st.session_state.main_queue:
                status = "⏳ Waiting"
            elif patient_id in st.session_state.missed_queue:
                status = "❌ Missed"
            else:
                status = "📅 Scheduled"
            
            reschedule_info = f" (Rescheduled {info['reschedule_count']}x)" if info['reschedule_count'] > 0 else ""
            st.write(f"**{patient_id}:** {info['current_date']} {status}{reschedule_info}")

st.divider()
st.caption("Developed with ❤️ using Streamlit | Patients can reschedule appointments as needed")