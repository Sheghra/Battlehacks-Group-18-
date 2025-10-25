import streamlit as st
import sqlite3
import datetime
import smtplib

# Connect to database
conn = sqlite3.connect('mlc_manager12/data/mlc.db', check_same_thread=False)
cursor = conn.cursor()

# Create tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS mlc_cases (
    case_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT,
    name TEXT,
    age INTEGER,
    triage TEXT,
    injury TEXT,
    fir TEXT,
    forensic TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'Pending'
)
''')

# Register MLC case
def register_mlc(pid, name, age, triage, injury, fir, forensic):
    cursor.execute('''
        INSERT INTO mlc_cases (patient_id, name, age, triage, injury, fir, forensic)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (pid, name, age, triage, injury, fir, forensic))
    conn.commit()

# Simulate email notification
def notify_authority(pid, email):
    # Placeholder logic — replace with real SMTP config
    print(f"Simulated email sent to {email} for patient {pid}")

# Streamlit UI
st.title("⚖️ MLC Case Documentation System")

menu = st.sidebar.radio("Choose Action", ["Register MLC Case", "View MLC Cases", "Notify Police"])

if menu == "Register MLC Case":
    st.subheader("Register New MLC Case")
    pid = st.text_input("Patient ID")
    name = st.text_input("Name")
    age = st.number_input("Age", min_value=0)
    triage = st.selectbox("Triage Level", ["Critical", "Severe", "Moderate", "Mild"])
    injury = st.text_area("Injury Description")
    fir = st.text_area("FIR Details")
    forensic = st.text_area("Forensic Opinion")
    if st.button("Register Case"):
        register_mlc(pid, name, age, triage, injury, fir, forensic)
        st.success("MLC case registered and logged.")

elif menu == "View MLC Cases":
    st.subheader("All MLC Cases")
    cursor.execute('SELECT * FROM mlc_cases ORDER BY timestamp DESC')
    cases = cursor.fetchall()
    for case in cases:
        st.markdown(f"**Case ID:** {case[0]} | **Patient:** {case[2]} | **Status:** {case[9]}")
        st.write(f"Triage: {case[4]} | Injury: {case[5]}")
        st.write(f"FIR: {case[6]} | Forensic: {case[7]}")
        st.write(f"Logged: {case[8]}")
        st.markdown("---")

elif menu == "Notify Police":
    st.subheader("Send MLC Notification")
    pid = st.text_input("Patient ID")
    email = st.text_input("Police Email")
    if st.button("Send Notification"):
        notify_authority(pid, email)
        st.success(f"Notification sent to {email} for patient {pid}")
