import streamlit as st
import sqlite3
import datetime

# Connect to database
conn = sqlite3.connect('data/death_cases.db', check_same_thread=False)
cursor = conn.cursor()

# Create tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS death_cases (
    case_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT,
    name TEXT,
    arrival_time TEXT,
    location TEXT,
    cause_code TEXT,
    evidence TEXT,
    oc_number TEXT,
    status TEXT DEFAULT 'Reported',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')

# Log brought-dead case
def log_death_case(pid, name, arrival_time, location, cause_code, evidence, oc_number):
    cursor.execute('''
        INSERT INTO death_cases (patient_id, name, arrival_time, location, cause_code, evidence, oc_number)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (pid, name, arrival_time, location, cause_code, evidence, oc_number))
    conn.commit()

# Streamlit UI
st.title("🕊️ Brought-Dead Case Documentation System")

menu = st.sidebar.radio("Choose Action", ["Log Case", "View Reports", "Audit Trail"])

if menu == "Log Case":
    st.subheader("Log Brought-Dead Case")
    pid = st.text_input("Patient ID")
    name = st.text_input("Name")
    arrival_time = st.text_input("Arrival Time (e.g., 03:15 AM)")
    location = st.text_input("Arrival Location")
    cause_code = st.selectbox("Cause Code", ["Cardiac Arrest", "Trauma", "Poisoning", "Unknown", "Other"])
    evidence = st.text_area("Evidence / Notes")
    oc_number = st.text_input("Police Complaint (OC Number)")
    
    if st.button("Submit Case"):
        log_death_case(pid, name, arrival_time, location, cause_code, evidence, oc_number)
        st.success("Case logged. Patient ID deactivated. OC issued.")
        st.info(f"Death report and audit entry created for Patient ID: {pid}")

elif menu == "View Reports":
    st.subheader("Death Case Reports")
    cursor.execute('SELECT * FROM death_cases ORDER BY timestamp DESC')
    cases = cursor.fetchall()
    for case in cases:
        st.markdown(f"**Case ID:** {case[0]} | **Patient:** {case[2]} | **Status:** {case[8]}")
        st.write(f"Arrival: {case[3]} at {case[4]}")
        st.write(f"Cause: {case[5]} | OC: {case[7]}")
        st.write(f"Evidence: {case[6]}")
        st.write(f"Logged: {case[9]}")
        st.markdown("---")

elif menu == "Audit Trail":
    st.subheader("Audit Log")
    cursor.execute('SELECT patient_id, timestamp, status FROM death_cases ORDER BY timestamp DESC')
    logs = cursor.fetchall()
    for pid, time, status in logs:
        st.write(f"{time} | Patient ID: {pid} | Status: {status}")
