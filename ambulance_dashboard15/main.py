import streamlit as st
import sqlite3
import datetime
import random
import os

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Connect to database with error handling
try:
    conn = sqlite3.connect('ambulance_dashboard15/data/ambulance.db', check_same_thread=False)
    cursor = conn.cursor()

    # Create tables
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ambulances (
        amb_id TEXT PRIMARY KEY,
        status TEXT,
        location TEXT,
        last_updated DATETIME
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS dispatch_log (
        dispatch_id INTEGER PRIMARY KEY AUTOINCREMENT,
        amb_id TEXT,
        patient_id TEXT,
        emergency_location TEXT,
        vitals TEXT,
        eta TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    conn.commit()
    
except Exception as e:
    st.error(f"Database error: {e}")
    st.stop()

# Register ambulance
def register_ambulance(amb_id, location):
    try:
        cursor.execute('INSERT OR REPLACE INTO ambulances (amb_id, status, location, last_updated) VALUES (?, ?, ?, ?)',
                       (amb_id, 'Available', location, datetime.datetime.now()))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Registration failed: {e}")
        return False

# Dispatch ambulance
def dispatch_ambulance(amb_id, pid, location, vitals):
    try:
        eta = f"{random.randint(5, 15)} min"
        cursor.execute('UPDATE ambulances SET status = ?, location = ?, last_updated = ? WHERE amb_id = ?',
                       ('Busy', location, datetime.datetime.now(), amb_id))
        cursor.execute('INSERT INTO dispatch_log (amb_id, patient_id, emergency_location, vitals, eta) VALUES (?, ?, ?, ?, ?)',
                       (amb_id, pid, location, vitals, eta))
        conn.commit()
        return eta
    except Exception as e:
        st.error(f"Dispatch failed: {e}")
        return None

# Get available ambulances
def get_available_ambulances():
    try:
        cursor.execute('SELECT amb_id FROM ambulances WHERE status = "Available"')
        return cursor.fetchall()
    except Exception as e:
        st.error(f"Error fetching ambulances: {e}")
        return []

# Get all ambulances
def get_all_ambulances():
    try:
        cursor.execute('SELECT * FROM ambulances ORDER BY amb_id')
        return cursor.fetchall()
    except Exception as e:
        st.error(f"Error fetching fleet: {e}")
        return []

# Get dispatch logs
def get_dispatch_logs():
    try:
        cursor.execute('SELECT * FROM dispatch_log ORDER BY timestamp DESC')
        return cursor.fetchall()
    except Exception as e:
        st.error(f"Error fetching logs: {e}")
        return []

# Streamlit UI
st.set_page_config(page_title="Ambulance Dispatch", layout="wide")
st.title("🚑 Ambulance Dispatch & Tracking Dashboard")

# Add some sample data button for testing
if st.sidebar.button("Add Sample Ambulances"):
    sample_ambulances = [
        ('AMB001', 'Available', 'Central Hospital', datetime.datetime.now()),
        ('AMB002', 'Available', 'North Station', datetime.datetime.now()),
        ('AMB003', 'Busy', 'Downtown', datetime.datetime.now())
    ]
    for amb in sample_ambulances:
        cursor.execute('INSERT OR REPLACE INTO ambulances (amb_id, status, location, last_updated) VALUES (?, ?, ?, ?)', amb)
    conn.commit()
    st.sidebar.success("Sample ambulances added!")

menu = st.sidebar.radio("Choose Action", ["Register Ambulance", "Dispatch Emergency", "Live Fleet Status", "Dispatch Logs"])

if menu == "Register Ambulance":
    st.subheader("Register New Ambulance")
    
    col1, col2 = st.columns(2)
    with col1:
        amb_id = st.text_input("Ambulance ID", placeholder="e.g., AMB001")
    with col2:
        location = st.text_input("Current Location", placeholder="e.g., Central Hospital")
    
    if st.button("Register Ambulance", type="primary"):
        if amb_id and location:
            if register_ambulance(amb_id, location):
                st.success(f"✅ Ambulance {amb_id} registered at {location}")
                amb_id = ""
                location = ""
        else:
            st.error("Please fill in all fields")

elif menu == "Dispatch Emergency":
    st.subheader("Dispatch Ambulance to Emergency")
    
    col1, col2 = st.columns(2)
    with col1:
        pid = st.text_input("Patient ID", placeholder="e.g., PAT123")
        location = st.text_input("Emergency Location", placeholder="e.g., 123 Main Street")
    with col2:
        vitals = st.text_area("Patient Vitals", placeholder="e.g., BP: 120/80, Pulse: 72")
    
    # Show available ambulances
    available_ambulances = get_available_ambulances()
    
    if available_ambulances:
        st.info(f"🚑 {len(available_ambulances)} ambulance(s) available")
        
        # Let user choose which ambulance to dispatch
        amb_options = [amb[0] for amb in available_ambulances]
        selected_amb = st.selectbox("Select Ambulance to Dispatch", amb_options)
        
        if st.button("Dispatch Selected Ambulance", type="primary"):
            if pid and location:
                eta = dispatch_ambulance(selected_amb, pid, location, vitals)
                if eta:
                    st.success(f"✅ Ambulance {selected_amb} dispatched!")
                    st.info(f"📍 Emergency Location: {location}")
                    st.info(f"⏱️ Estimated Arrival: {eta}")
                    st.info(f"👤 Patient ID: {pid}")
            else:
                st.error("Please fill in Patient ID and Emergency Location")
    else:
        st.error("❌ No available ambulances at the moment")
        st.info("Register more ambulances or wait for current ones to become available")

elif menu == "Live Fleet Status":
    st.subheader("🚨 Live Fleet Overview")
    
    fleet = get_all_ambulances()
    
    if fleet:
        # Calculate metrics
        available = sum(1 for f in fleet if f[1] == "Available")
        busy = sum(1 for f in fleet if f[1] == "Busy")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Ambulances", len(fleet))
        with col2:
            st.metric("Available", available, delta=f"Ready to dispatch")
        with col3:
            st.metric("Busy", busy, delta=f"On active duty", delta_color="inverse")
        
        st.subheader("Ambulance Details")
        for amb_id, status, loc, updated in fleet:
            status_icon = "🟢" if status == "Available" else "🔴"
            col1, col2, col3, col4 = st.columns([1, 1, 2, 3])
            with col1:
                st.write(f"**{amb_id}**")
            with col2:
                st.write(f"{status_icon} {status}")
            with col3:
                st.write(f"📍 {loc}")
            with col4:
                st.write(f"🕒 {updated}")
            st.markdown("---")
    else:
        st.info("No ambulances registered yet. Use 'Register Ambulance' to add some.")

elif menu == "Dispatch Logs":
    st.subheader("📋 Dispatch History")
    
    logs = get_dispatch_logs()
    
    if logs:
        st.info(f"Total dispatch records: {len(logs)}")
        
        for log in logs:
            dispatch_id, amb_id, patient_id, location, vitals, eta, timestamp = log
            
            with st.expander(f"Dispatch #{dispatch_id} - {timestamp}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Ambulance:** 🚑 {amb_id}")
                    st.write(f"**Patient:** 👤 {patient_id}")
                    st.write(f"**ETA:** ⏱️ {eta}")
                with col2:
                    st.write(f"**Location:** 📍 {location}")
                    st.write(f"**Time:** 🕒 {timestamp}")
                    if vitals:
                        st.write(f"**Vitals:** 💓 {vitals}")
    else:
        st.info("No dispatch records yet. Emergency dispatches will appear here.")

# Add refresh button
if st.sidebar.button("Refresh Data"):
    st.rerun()

# Add footer
st.sidebar.markdown("---")
st.sidebar.info("🚑 Ambulance Dispatch System v1.0")

# Close connection when done
# Note: In production, you'd want to manage connections properly