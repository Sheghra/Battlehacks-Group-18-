import streamlit as st
import pandas as pd
import datetime
import json
import os
import sqlite3
import base64
from PIL import Image
import io

# Set page config
st.set_page_config(page_title="ICU Digital Charting", layout="wide")

# Create data directory
os.makedirs('data/icu', exist_ok=True)

# Initialize database
def init_database():
    conn = sqlite3.connect('23/data/icu/icu_charting.db', check_same_thread=False)
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS patient_records (
        record_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id TEXT,
        patient_name TEXT,
        timestamp DATETIME,
        vital_signs TEXT,
        lab_results TEXT,
        ventilator_data TEXT,
        medications TEXT,
        nurse_notes TEXT,
        risk_score INTEGER,
        alerts TEXT,
        image_data TEXT,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS icu_alerts (
        alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id TEXT,
        alert_type TEXT,
        severity TEXT,
        message TEXT,
        timestamp DATETIME,
        resolved BOOLEAN DEFAULT FALSE,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Add sample data if empty
    cursor.execute('SELECT COUNT(*) FROM patient_records')
    if cursor.fetchone()[0] == 0:
        sample_data = [
            ('ICU-001', 'John Smith', '2024-01-15 08:30:00', 
             '{"bp": "120/80", "hr": 72, "rr": 16, "temp": 37.0, "spo2": 98}', 
             '{"wbc": 8.5, "hgb": 14.2}', '{}', '[]', 'Patient stable, resting comfortably', 2, '[]', ''),
            ('ICU-002', 'Maria Garcia', '2024-01-15 09:15:00',
             '{"bp": "90/60", "hr": 115, "rr": 22, "temp": 38.2, "spo2": 92}',
             '{"wbc": 15.2, "hgb": 10.8}', '{}', '[]', 'Fever, tachycardia, monitoring closely', 7, '[["HIGH", "Hypotension"], ["HIGH", "Tachycardia"], ["MEDIUM", "Fever"]]', '')
        ]
        for data in sample_data:
            cursor.execute('''
                INSERT INTO patient_records 
                (patient_id, patient_name, timestamp, vital_signs, lab_results, 
                 ventilator_data, medications, nurse_notes, risk_score, alerts, image_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', data)
        conn.commit()
    
    return conn, cursor

def calculate_risk_score(vital_signs):
    """Calculate early warning score based on vital signs"""
    score = 0
    
    # Heart rate scoring
    hr = vital_signs.get('hr', 80)
    if hr < 40 or hr > 130: score += 3
    elif hr < 50 or hr > 120: score += 2
    elif hr < 60 or hr > 110: score += 1
    
    # BP scoring (systolic)
    if 'bp' in vital_signs:
        bp_parts = vital_signs['bp'].split('/')
        if len(bp_parts) == 2:
            systolic = int(bp_parts[0])
            if systolic < 90: score += 3
            elif systolic < 100: score += 2
            elif systolic > 200: score += 2
    
    # Respiratory rate scoring
    rr = vital_signs.get('rr', 16)
    if rr < 8 or rr > 25: score += 3
    elif rr < 10 or rr > 21: score += 2
    elif rr < 12 or rr > 17: score += 1
    
    # SpO2 scoring
    spo2 = vital_signs.get('spo2', 98)
    if spo2 < 85: score += 3
    elif spo2 < 90: score += 2
    elif spo2 < 95: score += 1
    
    # Temperature scoring
    temp = vital_signs.get('temp', 37.0)
    if temp < 35 or temp > 39: score += 2
    elif temp < 36 or temp > 38.5: score += 1
    
    return min(score, 10)

def generate_alerts(vital_signs, risk_score):
    """Generate alerts based on patient data"""
    alerts = []
    
    # Critical vital signs alerts
    if vital_signs.get('hr', 0) < 40:
        alerts.append(('CRITICAL', 'Bradycardia - Heart rate critically low'))
    elif vital_signs.get('hr', 0) > 140:
        alerts.append(('CRITICAL', 'Tachycardia - Heart rate critically high'))
    
    if vital_signs.get('spo2', 100) < 90:
        alerts.append(('HIGH', 'Hypoxia - Low oxygen saturation'))
    
    if 'bp' in vital_signs:
        bp_parts = vital_signs['bp'].split('/')
        if len(bp_parts) == 2 and int(bp_parts[0]) < 90:
            alerts.append(('HIGH', 'Hypotension - Low blood pressure'))
    
    # High risk score alert
    if risk_score >= 7:
        alerts.append(('HIGH', f'High Early Warning Score: {risk_score}'))
    elif risk_score >= 5:
        alerts.append(('MEDIUM', f'Moderate Early Warning Score: {risk_score}'))
    
    return alerts

def image_to_base64(image):
    """Convert image to base64 string for storage"""
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()

# Main application
def main():
    st.title("🏥 ICU Digital Charting System")
    st.markdown("### From Handwritten Notes to Structured Digital Records")
    
    # Initialize database
    conn, cursor = init_database()
    
    # Navigation
    st.markdown("### 📋 Navigation")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📝 Upload Notes", use_container_width=True, type="primary"):
            st.session_state.current_page = "upload"
    with col2:
        if st.button("📊 Patient Dashboard", use_container_width=True):
            st.session_state.current_page = "dashboard"
    with col3:
        if st.button("🚨 Alerts", use_container_width=True):
            st.session_state.current_page = "alerts"
    with col4:
        if st.button("📋 Reports", use_container_width=True):
            st.session_state.current_page = "reports"
    
    st.markdown("---")
    
    # Initialize session state
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "upload"
    
    # Page routing
    if st.session_state.current_page == "upload":
        show_upload_page(cursor, conn)
    elif st.session_state.current_page == "dashboard":
        show_dashboard(cursor)
    elif st.session_state.current_page == "alerts":
        show_alerts_page(cursor, conn)
    elif st.session_state.current_page == "reports":
        show_reports_page(cursor)
    
    conn.close()

def show_upload_page(cursor, conn):
    st.header("📝 Upload Handwritten ICU Notes")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Patient Information")
        patient_id = st.text_input("Patient ID*", placeholder="ICU-001")
        patient_name = st.text_input("Patient Name*", placeholder="John Doe")
        
        # FIXED: Use separate date and time inputs
        record_date = st.date_input("Record Date*", datetime.date.today())
        record_time = st.time_input("Record Time*", datetime.datetime.now().time())
        # Combine date and time
        timestamp = datetime.datetime.combine(record_date, record_time)
        
        st.subheader("Upload Handwritten Note (Optional)")
        uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png'])
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Handwritten Note", use_column_width=True)
            image_base64 = image_to_base64(image)
        else:
            image_base64 = ""
    
    with col2:
        st.subheader("📋 Enter Patient Data")
        st.info("Enter the data from the handwritten note below:")
        
        with st.form("patient_data_form"):
            st.write("**Vital Signs**")
            col1, col2 = st.columns(2)
            with col1:
                bp = st.text_input("Blood Pressure*", "120/80")
                hr = st.number_input("Heart Rate*", min_value=0, max_value=200, value=72)
            with col2:
                rr = st.number_input("Respiratory Rate*", min_value=0, max_value=60, value=16)
                temp = st.number_input("Temperature °C*", min_value=30.0, max_value=45.0, value=37.0)
            
            spo2 = st.slider("SpO2 %*", min_value=0, max_value=100, value=98)
            gcs = st.slider("GCS Score", min_value=3, max_value=15, value=15)
            
            st.write("**Lab Results (Optional)**")
            col1, col2 = st.columns(2)
            with col1:
                wbc = st.number_input("WBC", min_value=0.0, value=8.5)
                hgb = st.number_input("HGB", min_value=0.0, value=14.0)
            with col2:
                platelets = st.number_input("Platelets", min_value=0, value=250)
                glucose = st.number_input("Glucose", min_value=0, value=100)
            
            st.write("**Medications (Optional)**")
            med1 = st.text_input("Medication 1", placeholder="e.g., Paracetamol 500mg")
            med2 = st.text_input("Medication 2", placeholder="e.g., Saline 100ml")
            
            notes = st.text_area("Nurse Notes*", placeholder="Enter clinical assessment and notes here...", height=100)
            
            if st.form_submit_button("💾 Save Patient Record", type="primary"):
                if patient_id and patient_name and bp and hr and rr and temp and notes:
                    # Create structured data
                    vital_signs = {
                        'bp': bp,
                        'hr': hr,
                        'rr': rr,
                        'temp': temp,
                        'spo2': spo2,
                        'gcs': gcs
                    }
                    
                    lab_results = {
                        'wbc': wbc,
                        'hgb': hgb,
                        'platelets': platelets,
                        'glucose': glucose
                    }
                    
                    medications = []
                    if med1: medications.append(med1)
                    if med2: medications.append(med2)
                    
                    risk_score = calculate_risk_score(vital_signs)
                    alerts = generate_alerts(vital_signs, risk_score)
                    
                    # Save to database
                    cursor.execute('''
                        INSERT INTO patient_records 
                        (patient_id, patient_name, timestamp, vital_signs, lab_results, 
                         ventilator_data, medications, nurse_notes, risk_score, alerts, image_data)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        patient_id,
                        patient_name,
                        timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                        json.dumps(vital_signs),
                        json.dumps(lab_results),
                        json.dumps({}),  # Empty ventilator data for now
                        json.dumps(medications),
                        notes,
                        risk_score,
                        json.dumps(alerts),
                        image_base64
                    ))
                    
                    # Save alerts
                    for severity, message in alerts:
                        cursor.execute('''
                            INSERT INTO icu_alerts (patient_id, alert_type, severity, message, timestamp)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (patient_id, 'Auto-generated', severity, message, timestamp.strftime('%Y-%m-%d %H:%M:%S')))
                    
                    conn.commit()
                    
                    st.success("🎉 Patient record saved successfully!")
                    st.balloons()
                    
                    # Show summary
                    show_data_summary(vital_signs, lab_results, medications, risk_score, alerts)
                else:
                    st.error("❌ Please fill in all required fields (*)")

def show_data_summary(vital_signs, lab_results, medications, risk_score, alerts):
    st.subheader("📊 Record Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**Vital Signs**")
        st.write(f"• BP: {vital_signs['bp']}")
        st.write(f"• HR: {vital_signs['hr']} bpm")
        st.write(f"• RR: {vital_signs['rr']} /min")
        st.write(f"• Temp: {vital_signs['temp']}°C")
        st.write(f"• SpO2: {vital_signs['spo2']}%")
        if 'gcs' in vital_signs:
            st.write(f"• GCS: {vital_signs['gcs']}")
    
    with col2:
        st.write("**Risk Assessment**")
        risk_color = "🔴" if risk_score >= 7 else "🟡" if risk_score >= 5 else "🟢"
        st.metric("Early Warning Score", f"{risk_color} {risk_score}/10")
        
        st.write("**Alerts**")
        if alerts:
            for severity, message in alerts:
                emoji = "🔴" if severity == 'CRITICAL' else "🟡" if severity == 'HIGH' else "🔵"
                st.write(f"{emoji} {severity}: {message}")
        else:
            st.write("✅ No critical alerts")
    
    with col3:
        st.write("**Lab Results**")
        if any(lab_results.values()):
            for key, value in lab_results.items():
                if value > 0:
                    st.write(f"• {key.upper()}: {value}")
        else:
            st.write("No lab results")
        
        st.write("**Medications**")
        if medications:
            for med in medications:
                st.write(f"• {med}")
        else:
            st.write("No medications")

def show_dashboard(cursor):
    st.header("📊 ICU Patient Dashboard")
    
    # Get all patients
    cursor.execute('SELECT DISTINCT patient_id, patient_name FROM patient_records ORDER BY timestamp DESC')
    patients = cursor.fetchall()
    
    if patients:
        patient_options = [f"{pid} - {name}" for pid, name in patients]
        selected_patient = st.selectbox("Select Patient", patient_options)
        patient_id = selected_patient.split(" - ")[0]
        
        # Get patient records
        cursor.execute('''
            SELECT * FROM patient_records 
            WHERE patient_id = ? 
            ORDER BY timestamp DESC 
            LIMIT 10
        ''', (patient_id,))
        records = cursor.fetchall()
        
        if records:
            # Latest record
            latest = records[0]
            st.subheader(f"Latest Record - {latest[3]}")
            
            # Display data in columns
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.write("**Vital Signs**")
                vital_signs = json.loads(latest[4])
                for key, value in vital_signs.items():
                    st.write(f"• {key.upper()}: {value}")
            
            with col2:
                st.write("**Risk Assessment**")
                risk_score = latest[9]
                risk_color = "🔴" if risk_score >= 7 else "🟡" if risk_score >= 5 else "🟢"
                st.metric("Early Warning Score", f"{risk_color} {risk_score}/10")
                
                alerts = json.loads(latest[10])
                if alerts:
                    st.write("**Active Alerts:**")
                    for severity, message in alerts:
                        emoji = "🔴" if severity == 'CRITICAL' else "🟡" if severity == 'HIGH' else "🔵"
                        st.write(f"{emoji} {message}")
            
            with col3:
                st.write("**Clinical Notes**")
                st.info(latest[8])
                
                # Show uploaded image if available
                if latest[11]:  # image_data
                    st.write("**Uploaded Note Image:**")
                    try:
                        image_data = base64.b64decode(latest[11])
                        image = Image.open(io.BytesIO(image_data))
                        st.image(image, use_column_width=True)
                    except:
                        st.write("Image not available")
            
            # Show history table
            st.subheader("📈 Record History")
            history_data = []
            for record in records:
                vital_signs = json.loads(record[4])
                history_data.append({
                    'Timestamp': record[3],
                    'BP': vital_signs.get('bp', 'N/A'),
                    'HR': vital_signs.get('hr', 'N/A'),
                    'RR': vital_signs.get('rr', 'N/A'),
                    'SpO2': vital_signs.get('spo2', 'N/A'),
                    'Temp': vital_signs.get('temp', 'N/A'),
                    'Risk Score': record[9]
                })
            
            df = pd.DataFrame(history_data)
            st.dataframe(df, use_container_width=True)
            
    else:
        st.info("No patient records found. Add some records using the Upload Notes page.")

def show_alerts_page(cursor, conn):
    st.header("🚨 ICU Alerts & Early Warnings")
    
    # Get unresolved alerts
    cursor.execute('''
        SELECT * FROM icu_alerts 
        WHERE resolved = FALSE 
        ORDER BY 
            CASE severity 
                WHEN 'CRITICAL' THEN 1
                WHEN 'HIGH' THEN 2
                WHEN 'MEDIUM' THEN 3
                WHEN 'LOW' THEN 4
            END,
            timestamp DESC
    ''')
    alerts = cursor.fetchall()
    
    if alerts:
        st.error(f"🔴 {len(alerts)} Active Alerts")
        
        for alert in alerts:
            alert_id, patient_id, alert_type, severity, message, timestamp, resolved, created = alert
            
            # Create alert card
            if severity == 'CRITICAL':
                st.error(f"**🔴 CRITICAL ALERT** - {patient_id}\n{message}\n*{timestamp}*")
            elif severity == 'HIGH':
                st.warning(f"**🟡 HIGH ALERT** - {patient_id}\n{message}\n*{timestamp}*")
            else:
                st.info(f"**🔵 {severity} ALERT** - {patient_id}\n{message}\n*{timestamp}*")
            
            if st.button(f"Mark Resolved", key=f"resolve_{alert_id}"):
                cursor.execute('UPDATE icu_alerts SET resolved = TRUE WHERE alert_id = ?', (alert_id,))
                conn.commit()
                st.success("Alert marked as resolved!")
                st.rerun()
            
            st.markdown("---")
    else:
        st.success("✅ No active alerts!")

def show_reports_page(cursor):
    st.header("📋 ICU Reports & Analytics")
    
    # Summary statistics
    cursor.execute('SELECT COUNT(DISTINCT patient_id) FROM patient_records')
    total_patients = cursor.fetchone()[0] or 0
    
    cursor.execute('SELECT AVG(risk_score) FROM patient_records')
    avg_risk = cursor.fetchone()[0] or 0
    
    cursor.execute('SELECT COUNT(*) FROM icu_alerts WHERE resolved = FALSE')
    active_alerts = cursor.fetchone()[0] or 0
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Patients", total_patients)
    with col2:
        st.metric("Average Risk Score", f"{avg_risk:.1f}")
    with col3:
        st.metric("Active Alerts", active_alerts)
    
    # Export functionality
    st.subheader("📤 Export Data")
    if st.button("Export All Records to CSV"):
        cursor.execute('SELECT * FROM patient_records')
        records = cursor.fetchall()
        
        if records:
            # Create DataFrame
            data = []
            for record in records:
                data.append({
                    'Patient ID': record[1],
                    'Patient Name': record[2],
                    'Timestamp': record[3],
                    'Risk Score': record[9],
                    'Nurse Notes': record[8]
                })
            
            df = pd.DataFrame(data)
            csv = df.to_csv(index=False)
            
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="icu_records_export.csv",
                mime="text/csv"
            )

if __name__=="__main__":
    main()