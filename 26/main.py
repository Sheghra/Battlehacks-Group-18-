import streamlit as st
import pandas as pd
import sqlite3
import os
import datetime
from datetime import timedelta
import random

# Set page config
st.set_page_config(page_title="Nursing Schedule System", layout="wide")

# Create data directory
os.makedirs('data', exist_ok=True)

# Initialize database
def init_database():
    conn = sqlite3.connect('26/data/nursing_schedule.db', check_same_thread=False)
    cursor = conn.cursor()
    
    # Nurses table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS nurses (
        nurse_id INTEGER PRIMARY KEY AUTOINCREMENT,
        nurse_name TEXT NOT NULL,
        qualification TEXT,
        specialization TEXT,
        experience_years INTEGER,
        contact_number TEXT,
        email TEXT,
        status TEXT DEFAULT 'Active',
        max_patients INTEGER DEFAULT 6,
        preferred_shift TEXT
    )
    ''')
    
    # Shifts table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS shifts (
        shift_id INTEGER PRIMARY KEY AUTOINCREMENT,
        shift_name TEXT NOT NULL,
        start_time TIME,
        end_time TIME,
        duration_hours INTEGER
    )
    ''')
    
    # Nursing schedules table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS nursing_schedules (
        schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
        nurse_id INTEGER,
        shift_id INTEGER,
        schedule_date DATE,
        assigned_ward TEXT,
        patient_count INTEGER DEFAULT 0,
        status TEXT DEFAULT 'Scheduled',
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (nurse_id) REFERENCES nurses (nurse_id),
        FOREIGN KEY (shift_id) REFERENCES shifts (shift_id)
    )
    ''')
    
    # Patient acuity table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS patient_acuity (
        acuity_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT NOT NULL,
        room_number TEXT,
        acuity_level TEXT,
        required_care TEXT,
        special_requirements TEXT,
        admission_date DATE,
        estimated_discharge DATE
    )
    ''')
    
    # Nursing tasks table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS nursing_tasks (
        task_id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_name TEXT NOT NULL,
        task_category TEXT,
        estimated_duration INTEGER,
        priority_level TEXT,
        required_qualification TEXT,
        frequency TEXT
    )
    ''')
    
    # Task assignments table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS task_assignments (
        assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        nurse_id INTEGER,
        patient_name TEXT,
        task_id INTEGER,
        assigned_date DATE,
        scheduled_time TIME,
        status TEXT DEFAULT 'Pending',
        completed_time DATETIME,
        notes TEXT,
        FOREIGN KEY (nurse_id) REFERENCES nurses (nurse_id),
        FOREIGN KEY (task_id) REFERENCES nursing_tasks (task_id)
    )
    ''')
    
    # Shift handovers table (SBAR format)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS shift_handovers (
        handover_id INTEGER PRIMARY KEY AUTOINCREMENT,
        from_nurse_id INTEGER,
        to_nurse_id INTEGER,
        handover_date DATE,
        shift_type TEXT,
        situation TEXT,
        background TEXT,
        assessment TEXT,
        recommendation TEXT,
        critical_alerts TEXT,
        status TEXT DEFAULT 'Pending',
        acknowledged BOOLEAN DEFAULT FALSE,
        FOREIGN KEY (from_nurse_id) REFERENCES nurses (nurse_id),
        FOREIGN KEY (to_nurse_id) REFERENCES nurses (nurse_id)
    )
    ''')
    
    # Care logs table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS care_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        nurse_id INTEGER,
        patient_name TEXT,
        log_date DATE,
        log_time TIME,
        activity_type TEXT,
        details TEXT,
        vital_signs TEXT,
        medications_administered TEXT,
        concerns_notes TEXT,
        FOREIGN KEY (nurse_id) REFERENCES nurses (nurse_id)
    )
    ''')
    
    # Add sample data if empty
    cursor.execute('SELECT COUNT(*) FROM nurses')
    if cursor.fetchone()[0] == 0:
        # Add sample nurses
        nurses = [
            ('Sarah Johnson', 'RN', 'Medical-Surgical', 8, '555-0101', 'sarah@hospital.com', 'Active', 6, 'Morning'),
            ('Michael Chen', 'RN', 'ICU', 12, '555-0102', 'michael@hospital.com', 'Active', 4, 'Night'),
            ('Priya Patel', 'LPN', 'Pediatrics', 5, '555-0103', 'priya@hospital.com', 'Active', 8, 'Evening'),
            ('David Kim', 'RN', 'Emergency', 7, '555-0104', 'david@hospital.com', 'Active', 6, 'Morning'),
            ('Maria Garcia', 'CNA', 'Geriatrics', 3, '555-0105', 'maria@hospital.com', 'Active', 10, 'Day'),
            ('James Wilson', 'RN', 'Cardiac', 10, '555-0106', 'james@hospital.com', 'Active', 5, 'Night')
        ]
        for nurse in nurses:
            cursor.execute('''
                INSERT INTO nurses 
                (nurse_name, qualification, specialization, experience_years, contact_number, email, status, max_patients, preferred_shift)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', nurse)
        
        # Add shifts
        shifts = [
            ('Morning Shift', '07:00', '15:00', 8),
            ('Evening Shift', '15:00', '23:00', 8),
            ('Night Shift', '23:00', '07:00', 8),
            ('Day Shift', '08:00', '20:00', 12)
        ]
        for shift in shifts:
            cursor.execute('INSERT INTO shifts (shift_name, start_time, end_time, duration_hours) VALUES (?, ?, ?, ?)', shift)
        
        # Add patient acuity levels
        patients = [
            ('John Smith', '301A', 'High', 'Q1H vitals, IV antibiotics', 'Diabetic, Fall risk', '2024-01-15', '2024-01-25'),
            ('Maria Rodriguez', '205B', 'Medium', 'Q4H vitals, wound care', 'Hypertension', '2024-01-18', '2024-01-22'),
            ('Robert Brown', 'ICU-2', 'Critical', 'Continuous monitoring, ventilator', 'Post-op cardiac surgery', '2024-01-20', '2024-01-30'),
            ('Lisa Wang', '104C', 'Low', 'Daily assessment, medication', 'Stable condition', '2024-01-19', '2024-01-21')
        ]
        for patient in patients:
            cursor.execute('''
                INSERT INTO patient_acuity 
                (patient_name, room_number, acuity_level, required_care, special_requirements, admission_date, estimated_discharge)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', patient)
        
        # Add common nursing tasks
        tasks = [
            ('Vital Signs Monitoring', 'Assessment', 15, 'High', 'Any', 'Q4H'),
            ('Medication Administration', 'Medication', 30, 'High', 'RN/LPN', 'Scheduled'),
            ('Wound Dressing Change', 'Procedure', 45, 'Medium', 'RN', 'Daily'),
            ('Patient Assessment', 'Assessment', 20, 'High', 'RN', 'Q8H'),
            ('IV Line Care', 'Procedure', 25, 'Medium', 'RN', 'Daily'),
            ('Blood Glucose Check', 'Assessment', 10, 'Medium', 'Any', 'Q6H'),
            ('Patient Hygiene', 'Care', 30, 'Low', 'CNA', 'Daily'),
            ('Documentation', 'Administrative', 20, 'Medium', 'Any', 'Continuous'),
            ('Emergency Response', 'Emergency', 60, 'Critical', 'RN', 'As needed')
        ]
        for task in tasks:
            cursor.execute('''
                INSERT INTO nursing_tasks 
                (task_name, task_category, estimated_duration, priority_level, required_qualification, frequency)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', task)
        
        conn.commit()
    
    return conn, cursor

def calculate_nurse_workload(nurse_id, date, cursor):
    """Calculate current workload for a nurse"""
    cursor.execute('''
        SELECT COUNT(*) FROM task_assignments 
        WHERE nurse_id = ? AND assigned_date = ? AND status = "Pending"
    ''', (nurse_id, date))
    pending_tasks = cursor.fetchone()[0]
    
    cursor.execute('''
        SELECT patient_count FROM nursing_schedules 
        WHERE nurse_id = ? AND schedule_date = ?
    ''', (nurse_id, date))
    schedule = cursor.fetchone()
    patient_count = schedule[0] if schedule else 0
    
    return pending_tasks + (patient_count * 2)  # Weighted score

def generate_ai_roster(ward, date, cursor, conn):
    """AI-powered roster generation based on patient acuity and nurse availability"""
    
    # Get all active nurses
    cursor.execute('SELECT nurse_id, nurse_name, qualification, specialization, max_patients FROM nurses WHERE status = "Active"')
    nurses = cursor.fetchall()
    
    # Get patient acuity for the ward
    cursor.execute('SELECT patient_name, acuity_level FROM patient_acuity')
    patients = cursor.fetchall()
    
    # Calculate acuity scores (Critical=3, High=2, Medium=1, Low=0.5)
    acuity_scores = {'Critical': 3, 'High': 2, 'Medium': 1, 'Low': 0.5}
    total_acuity_score = sum(acuity_scores.get(acuity, 1) for _, acuity in patients)
    
    # Simple AI logic for assignment
    assignments = []
    available_nurses = nurses.copy()
    
    for patient_name, acuity in patients:
        if not available_nurses:
            break
            
        # Find best nurse match based on qualification and current workload
        best_nurse = None
        best_score = -1
        
        for nurse in available_nurses:
            nurse_id, name, qual, spec, max_patients = nurse
            
            # Calculate suitability score
            score = 0
            if acuity == 'Critical' and 'ICU' in spec:
                score += 3
            elif acuity == 'High' and 'RN' in qual:
                score += 2
            
            # Consider current workload
            current_workload = calculate_nurse_workload(nurse_id, date, cursor)
            workload_factor = max(0, 10 - current_workload) / 10  # Higher score for lower workload
            
            total_score = score + workload_factor
            
            if total_score > best_score:
                best_score = total_score
                best_nurse = nurse
        
        if best_nurse:
            assignments.append({
                'patient': patient_name,
                'nurse_id': best_nurse[0],
                'nurse_name': best_nurse[1],
                'acuity': acuity
            })
            available_nurses.remove(best_nurse)
    
    return assignments

def main():
    st.title("👩‍⚕️ AI Nursing Schedule & Task Management System")
    st.markdown("### Automated Rostering • Digital Handovers • Care Logs")
    
    # Initialize database
    conn, cursor = init_database()
    
    # Navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", [
        "📊 Dashboard",
        "👥 Nurse Management", 
        "📅 AI Rostering",
        "✅ Task Assignment",
        "🔄 Shift Handovers",
        "📝 Digital Care Logs",
        "📈 Compliance Analytics"
    ])
    
    # Page routing
    if page == "📊 Dashboard":
        show_dashboard(cursor)
    elif page == "👥 Nurse Management":
        show_nurse_management(cursor, conn)
    elif page == "📅 AI Rostering":
        show_ai_rostering(cursor, conn)
    elif page == "✅ Task Assignment":
        show_task_assignment(cursor, conn)
    elif page == "🔄 Shift Handovers":
        show_shift_handovers(cursor, conn)
    elif page == "📝 Digital Care Logs":
        show_care_logs(cursor, conn)
    elif page == "📈 Compliance Analytics":
        show_compliance_analytics(cursor)
    
    conn.close()

def show_dashboard(cursor):
    st.header("📊 Nursing Operations Dashboard")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    cursor.execute('SELECT COUNT(*) FROM nurses WHERE status = "Active"')
    active_nurses = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM task_assignments WHERE status = "Pending"')
    pending_tasks = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM patient_acuity')
    total_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM shift_handovers WHERE status = "Pending"')
    pending_handovers = cursor.fetchone()[0]
    
    with col1:
        st.metric("Active Nurses", active_nurses)
    with col2:
        st.metric("Pending Tasks", pending_tasks)
    with col3:
        st.metric("Total Patients", total_patients)
    with col4:
        st.metric("Pending Handovers", pending_handovers)
    
    # Today's schedule
    st.subheader("📅 Today's Nursing Schedule")
    
    today = datetime.date.today()
    cursor.execute('''
        SELECT n.nurse_name, s.shift_name, ns.assigned_ward, ns.patient_count
        FROM nursing_schedules ns
        JOIN nurses n ON ns.nurse_id = n.nurse_id
        JOIN shifts s ON ns.shift_id = s.shift_id
        WHERE ns.schedule_date = ?
        ORDER BY s.start_time
    ''', (today,))
    
    today_schedule = cursor.fetchall()
    
    if today_schedule:
        schedule_data = []
        for name, shift, ward, patients in today_schedule:
            schedule_data.append({
                'Nurse': name,
                'Shift': shift,
                'Ward': ward,
                'Patients': patients
            })
        
        df = pd.DataFrame(schedule_data)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No schedules for today. Generate roster in AI Rostering section.")
    
    # Task completion status
    st.subheader("✅ Task Completion Status")
    
    cursor.execute('''
        SELECT status, COUNT(*) as count 
        FROM task_assignments 
        WHERE assigned_date = ?
        GROUP BY status
    ''', (today,))
    
    task_status = cursor.fetchall()
    
    if task_status:
        status_data = []
        for status, count in task_status:
            status_data.append({
                'Status': status,
                'Count': count
            })
        
        status_df = pd.DataFrame(status_data)
        st.dataframe(status_df, use_container_width=True)

def show_nurse_management(cursor, conn):
    st.header("👥 Nurse Management")
    
    tab1, tab2 = st.tabs(["Nurse Directory", "Add New Nurse"])
    
    with tab1:
        st.subheader("Nurse Directory")
        
        cursor.execute('''
            SELECT nurse_id, nurse_name, qualification, specialization, 
                   experience_years, contact_number, status, max_patients
            FROM nurses
            ORDER BY nurse_name
        ''')
        nurses = cursor.fetchall()
        
        if nurses:
            for nid, name, qual, spec, exp, contact, status, max_patients in nurses:
                with st.expander(f"👩‍⚕️ {name} ({qual}) - {spec}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Experience:** {exp} years")
                        st.write(f"**Contact:** {contact}")
                        st.write(f"**Status:** {status}")
                    
                    with col2:
                        st.write(f"**Max Patients:** {max_patients}")
                        
                        # Quick actions
                        if st.button("View Schedule", key=f"schedule_{nid}"):
                            st.session_state.view_nurse = nid
                        
                        if st.button("Deactivate", key=f"deactivate_{nid}"):
                            cursor.execute('UPDATE nurses SET status = "Inactive" WHERE nurse_id = ?', (nid,))
                            conn.commit()
                            st.success(f"{name} deactivated!")
                            st.rerun()
        else:
            st.info("No nurses found in the system.")
    
    with tab2:
        st.subheader("Add New Nurse")
        
        with st.form("new_nurse_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                nurse_name = st.text_input("Full Name*")
                qualification = st.selectbox("Qualification*", 
                    ["RN", "LPN", "CNA", "NP", "Other"])
                specialization = st.selectbox("Specialization*",
                    ["Medical-Surgical", "ICU", "Pediatrics", "Emergency", 
                     "Cardiac", "Geriatrics", "Oncology", "General"])
            
            with col2:
                experience_years = st.number_input("Years of Experience*", min_value=0, max_value=50)
                contact_number = st.text_input("Contact Number*")
                email = st.text_input("Email Address")
                max_patients = st.slider("Maximum Patients", min_value=1, max_value=12, value=6)
                preferred_shift = st.selectbox("Preferred Shift", 
                    ["Morning", "Evening", "Night", "Day", "No Preference"])
            
            if st.form_submit_button("Add Nurse", type="primary"):
                if nurse_name and qualification and specialization and contact_number:
                    cursor.execute('''
                        INSERT INTO nurses 
                        (nurse_name, qualification, specialization, experience_years, 
                         contact_number, email, max_patients, preferred_shift)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (nurse_name, qualification, specialization, experience_years,
                          contact_number, email, max_patients, preferred_shift))
                    
                    conn.commit()
                    st.success(f"✅ Nurse {nurse_name} added successfully!")
                else:
                    st.error("❌ Please fill in all required fields")

def show_ai_rostering(cursor, conn):
    st.header("📅 AI-Powered Nurse Rostering")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Roster")
        
        with st.form("roster_form"):
            schedule_date = st.date_input("Schedule Date*", datetime.date.today())
            ward = st.selectbox("Ward*", 
                ["Medical-Surgical", "ICU", "Pediatrics", "Emergency", "Cardiac", "Geriatrics"])
            
            submitted = st.form_submit_button("🤖 Generate AI Roster", type="primary")
            
        # Move the assignments display and save button outside the form
        if submitted:
            # Generate AI-based roster
            assignments = generate_ai_roster(ward, schedule_date, cursor, conn)
            
            if assignments:
                st.success("✅ AI Roster Generated Successfully!")
                
                # Display assignments
                assignment_data = []
                for assignment in assignments:
                    assignment_data.append({
                        'Patient': assignment['patient'],
                        'Nurse': assignment['nurse_name'],
                        'Acuity': assignment['acuity']
                    })
                
                st.dataframe(pd.DataFrame(assignment_data), use_container_width=True)
                
                # Save to schedule - moved outside the form
                if st.button("💾 Save Roster to Schedule"):
                    # Clear existing schedule for this date/ward
                    cursor.execute('DELETE FROM nursing_schedules WHERE schedule_date = ? AND assigned_ward = ?', 
                                 (schedule_date, ward))
                    
                    # Group assignments by nurse
                    nurse_assignments = {}
                    for assignment in assignments:
                        nurse_id = assignment['nurse_id']
                        if nurse_id not in nurse_assignments:
                            nurse_assignments[nurse_id] = []
                        nurse_assignments[nurse_id].append(assignment['patient'])
                    
                    # Assign morning shift by default
                    cursor.execute('SELECT shift_id FROM shifts WHERE shift_name = "Morning Shift"')
                    shift_id = cursor.fetchone()[0]
                    
                    for nurse_id, patients in nurse_assignments.items():
                        cursor.execute('''
                            INSERT INTO nursing_schedules 
                            (nurse_id, shift_id, schedule_date, assigned_ward, patient_count)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (nurse_id, shift_id, schedule_date, ward, len(patients)))
                    
                    conn.commit()
                    st.success("✅ Roster saved to schedule!")
                    st.rerun()
            else:
                st.error("❌ Unable to generate roster. Check nurse and patient data.")
    
    with col2:
        st.subheader("Current Patient Acuity")
        
        cursor.execute('SELECT patient_name, room_number, acuity_level, required_care FROM patient_acuity')
        patients = cursor.fetchall()
        
        if patients:
            patient_data = []
            for name, room, acuity, care in patients:
                patient_data.append({
                    'Patient': name,
                    'Room': room,
                    'Acuity': acuity,
                    'Care Required': care
                })
            
            df = pd.DataFrame(patient_data)
            st.dataframe(df, use_container_width=True)
            
            # Acuity distribution
            st.subheader("Acuity Distribution")
            acuity_counts = df['Acuity'].value_counts()
            st.bar_chart(acuity_counts)
        else:
            st.info("No patient data available.")

def show_task_assignment(cursor, conn):
    st.header("✅ Dynamic Task Assignment")
    
    tab1, tab2 = st.tabs(["Assign Tasks", "Task Board"])
    
    with tab1:
        st.subheader("Assign New Task")
        
        with st.form("task_assignment_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                # Get active nurses
                cursor.execute('SELECT nurse_id, nurse_name FROM nurses WHERE status = "Active"')
                nurses = cursor.fetchall()
                nurse_options = {name: nid for nid, name in nurses}
                selected_nurse = st.selectbox("Assign to Nurse*", list(nurse_options.keys()))
                nurse_id = nurse_options[selected_nurse]
                
                # Get patients
                cursor.execute('SELECT patient_name FROM patient_acuity')
                patients = [row[0] for row in cursor.fetchall()]
                patient_name = st.selectbox("Patient*", patients)
            
            with col2:
                # Get tasks
                cursor.execute('SELECT task_id, task_name FROM nursing_tasks')
                tasks = cursor.fetchall()
                task_options = {name: tid for tid, name in tasks}
                selected_task = st.selectbox("Task*", list(task_options.keys()))
                task_id = task_options[selected_task]
                
                assigned_date = st.date_input("Date*", datetime.date.today())
                scheduled_time = st.time_input("Scheduled Time*", datetime.time(9, 0))
            
            priority = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
            special_instructions = st.text_area("Special Instructions")
            
            if st.form_submit_button("Assign Task", type="primary"):
                cursor.execute('''
                    INSERT INTO task_assignments 
                    (nurse_id, patient_name, task_id, assigned_date, scheduled_time, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (nurse_id, patient_name, task_id, assigned_date, scheduled_time, 
                      f"Priority: {priority}. {special_instructions}"))
                
                conn.commit()
                st.success("✅ Task assigned successfully!")
    
    with tab2:
        st.subheader("Task Board - Today's Assignments")
        
        today = datetime.date.today()
        cursor.execute('''
            SELECT ta.assignment_id, n.nurse_name, ta.patient_name, t.task_name, 
                   ta.scheduled_time, ta.status, ta.notes
            FROM task_assignments ta
            JOIN nurses n ON ta.nurse_id = n.nurse_id
            JOIN nursing_tasks t ON ta.task_id = t.task_id
            WHERE ta.assigned_date = ?
            ORDER BY 
                CASE ta.status 
                    WHEN 'Pending' THEN 1
                    WHEN 'In Progress' THEN 2
                    WHEN 'Completed' THEN 3
                END,
                ta.scheduled_time
        ''', (today,))
        
        tasks = cursor.fetchall()
        
        if tasks:
            # Create columns for different statuses
            col1, col2, col3 = st.columns(3)
            
            pending_tasks = [t for t in tasks if t[5] == 'Pending']
            in_progress_tasks = [t for t in tasks if t[5] == 'In Progress']
            completed_tasks = [t for t in tasks if t[5] == 'Completed']
            
            with col1:
                st.subheader("📋 Pending")
                for task_id, nurse, patient, task, time, status, notes in pending_tasks:
                    with st.container():
                        st.write(f"**{task}**")
                        st.write(f"👩‍⚕️ {nurse}")
                        st.write(f"👤 {patient}")
                        st.write(f"⏰ {time}")
                        if st.button("Start", key=f"start_{task_id}"):
                            cursor.execute('UPDATE task_assignments SET status = "In Progress" WHERE assignment_id = ?', (task_id,))
                            conn.commit()
                            st.rerun()
            
            with col2:
                st.subheader("🔄 In Progress")
                for task_id, nurse, patient, task, time, status, notes in in_progress_tasks:
                    with st.container():
                        st.write(f"**{task}**")
                        st.write(f"👩‍⚕️ {nurse}")
                        st.write(f"👤 {patient}")
                        if st.button("Complete", key=f"complete_{task_id}"):
                            cursor.execute('''
                                UPDATE task_assignments 
                                SET status = "Completed", completed_time = datetime('now')
                                WHERE assignment_id = ?
                            ''', (task_id,))
                            conn.commit()
                            st.rerun()
            
            with col3:
                st.subheader("✅ Completed")
                for task_id, nurse, patient, task, time, status, notes in completed_tasks:
                    with st.container():
                        st.write(f"**{task}**")
                        st.write(f"👩‍⚕️ {nurse}")
                        st.write(f"👤 {patient}")
                        st.success("Completed")
        else:
            st.info("No tasks assigned for today.")

def show_shift_handovers(cursor, conn):
    st.header("🔄 Digital Shift Handovers (SBAR Format)")
    
    tab1, tab2 = st.tabs(["Create Handover", "Handover Reports"])
    
    with tab1:
        st.subheader("Create Shift Handover")
        
        with st.form("handover_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                # Get nurses for handover
                cursor.execute('SELECT nurse_id, nurse_name FROM nurses WHERE status = "Active"')
                nurses = cursor.fetchall()
                nurse_options = {name: nid for nid, name in nurses}
                
                from_nurse = st.selectbox("From Nurse*", list(nurse_options.keys()))
                from_nurse_id = nurse_options[from_nurse]
                
                to_nurse = st.selectbox("To Nurse*", [n for n in nurse_options.keys() if n != from_nurse])
                to_nurse_id = nurse_options[to_nurse]
            
            with col2:
                handover_date = st.date_input("Handover Date*", datetime.date.today())
                shift_type = st.selectbox("Shift Type*", ["Morning", "Evening", "Night", "Day"])
            
            st.subheader("SBAR Format")
            
            situation = st.text_area("Situation*", 
                placeholder="Brief statement of the problem...")
            
            background = st.text_area("Background*",
                placeholder="Relevant clinical background, context...")
            
            assessment = st.text_area("Assessment*",
                placeholder="Current assessment, analysis...")
            
            recommendation = st.text_area("Recommendation*",
                placeholder="Recommended actions, requests...")
            
            critical_alerts = st.text_area("Critical Alerts",
                placeholder="Any critical issues requiring immediate attention...")
            
            if st.form_submit_button("📋 Create Handover Report", type="primary"):
                if situation and background and assessment and recommendation:
                    cursor.execute('''
                        INSERT INTO shift_handovers 
                        (from_nurse_id, to_nurse_id, handover_date, shift_type,
                         situation, background, assessment, recommendation, critical_alerts)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (from_nurse_id, to_nurse_id, handover_date, shift_type,
                          situation, background, assessment, recommendation, critical_alerts))
                    
                    conn.commit()
                    st.success("✅ Shift handover report created successfully!")
                else:
                    st.error("❌ Please fill in all SBAR sections")
    
    with tab2:
        st.subheader("Handover Reports")
        
        cursor.execute('''
            SELECT sh.handover_id, fn.nurse_name, tn.nurse_name, sh.handover_date, 
                   sh.shift_type, sh.status, sh.acknowledged
            FROM shift_handovers sh
            JOIN nurses fn ON sh.from_nurse_id = fn.nurse_id
            JOIN nurses tn ON sh.to_nurse_id = tn.nurse_id
            ORDER BY sh.handover_date DESC
            LIMIT 10
        ''')
        handovers = cursor.fetchall()
        
        if handovers:
            for hid, from_nurse, to_nurse, date, shift, status, acknowledged in handovers:
                with st.expander(f"🔄 {from_nurse} → {to_nurse} ({date} - {shift})"):
                    # Get full handover details
                    cursor.execute('SELECT situation, background, assessment, recommendation, critical_alerts FROM shift_handovers WHERE handover_id = ?', (hid,))
                    details = cursor.fetchone()
                    
                    st.write("**Situation:**")
                    st.write(details[0])
                    
                    st.write("**Background:**")
                    st.write(details[1])
                    
                    st.write("**Assessment:**")
                    st.write(details[2])
                    
                    st.write("**Recommendation:**")
                    st.write(details[3])
                    
                    if details[4]:
                        st.write("**Critical Alerts:**")
                        st.warning(details[4])
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Status:** {status}")
                    with col2:
                        if not acknowledged and st.button("Acknowledge", key=f"ack_{hid}"):
                            cursor.execute('UPDATE shift_handovers SET acknowledged = TRUE WHERE handover_id = ?', (hid,))
                            conn.commit()
                            st.success("Handover acknowledged!")
                            st.rerun()
        else:
            st.info("No handover reports found.")

def show_care_logs(cursor, conn):
    st.header("📝 Digital Care Logs")
    
    with st.form("care_log_form"):
        st.subheader("Log Patient Care Activity")
        
        col1, col2 = st.columns(2)
        
        with col1:
            cursor.execute('SELECT nurse_id, nurse_name FROM nurses WHERE status = "Active"')
            nurses = cursor.fetchall()
            nurse_options = {name: nid for nid, name in nurses}
            selected_nurse = st.selectbox("Nurse*", list(nurse_options.keys()))
            nurse_id = nurse_options[selected_nurse]
            
            cursor.execute('SELECT patient_name FROM patient_acuity')
            patients = [row[0] for row in cursor.fetchall()]
            patient_name = st.selectbox("Patient*", patients)
            
            log_date = st.date_input("Date*", datetime.date.today())
            log_time = st.time_input("Time*", datetime.datetime.now().time())
        
        with col2:
            activity_type = st.selectbox("Activity Type*",
                ["Assessment", "Medication", "Procedure", "Care", "Education", "Documentation"])
            
            vital_signs = st.text_input("Vital Signs", placeholder="BP: 120/80, HR: 72, Temp: 37.0")
            medications = st.text_input("Medications Administered", placeholder="Medication, dose, time...")
        
        details = st.text_area("Care Details*", 
            placeholder="Detailed description of care provided, observations, patient response...")
        
        concerns = st.text_area("Concerns & Notes",
            placeholder="Any concerns, changes in condition, follow-up needed...")
        
        if st.form_submit_button("💾 Save Care Log", type="primary"):
            if details:
                cursor.execute('''
                    INSERT INTO care_logs 
                    (nurse_id, patient_name, log_date, log_time, activity_type, 
                     details, vital_signs, medications_administered, concerns_notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (nurse_id, patient_name, log_date, log_time, activity_type,
                      details, vital_signs, medications, concerns))
                
                conn.commit()
                st.success("✅ Care log saved successfully!")
            else:
                st.error("❌ Please provide care details")
    
    # Recent care logs
    st.subheader("Recent Care Logs")
    
    cursor.execute('''
        SELECT cl.patient_name, n.nurse_name, cl.log_date, cl.log_time, 
               cl.activity_type, cl.details
        FROM care_logs cl
        JOIN nurses n ON cl.nurse_id = n.nurse_id
        ORDER BY cl.log_date DESC, cl.log_time DESC
        LIMIT 10
    ''')
    recent_logs = cursor.fetchall()
    
    if recent_logs:
        log_data = []
        for patient, nurse, date, time, activity, details in recent_logs:
            log_data.append({
                'Patient': patient,
                'Nurse': nurse,
                'Date': date,
                'Time': time,
                'Activity': activity,
                'Details': details[:100] + "..." if len(details) > 100 else details
            })
        
        st.dataframe(pd.DataFrame(log_data), use_container_width=True)
    else:
        st.info("No care logs found.")

def show_compliance_analytics(cursor):
    st.header("📈 Compliance & Performance Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Task Completion Rates")
        
        cursor.execute('''
            SELECT status, COUNT(*) as count 
            FROM task_assignments 
            WHERE assigned_date >= date('now', '-7 days')
            GROUP BY status
        ''')
        task_stats = cursor.fetchall()
        
        if task_stats:
            task_data = []
            for status, count in task_stats:
                task_data.append({
                    'Status': status,
                    'Count': count
                })
            
            task_df = pd.DataFrame(task_data)
            st.dataframe(task_df, use_container_width=True)
            
            # Calculate completion rate
            total_tasks = sum(count for _, count in task_stats)
            completed_tasks = sum(count for status, count in task_stats if status == 'Completed')
            completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            
            st.metric("7-Day Completion Rate", f"{completion_rate:.1f}%")
    
    with col2:
        st.subheader("Nurse Workload Distribution")
        
        cursor.execute('''
            SELECT n.nurse_name, COUNT(ta.assignment_id) as task_count
            FROM nurses n
            LEFT JOIN task_assignments ta ON n.nurse_id = ta.nurse_id 
                AND ta.assigned_date >= date('now', '-7 days')
            WHERE n.status = "Active"
            GROUP BY n.nurse_name
            ORDER BY task_count DESC
        ''')
        workload_stats = cursor.fetchall()
        
        if workload_stats:
            workload_data = []
            for nurse, count in workload_stats:
                workload_data.append({
                    'Nurse': nurse,
                    'Tasks (7 days)': count
                })
            
            workload_df = pd.DataFrame(workload_data)
            st.dataframe(workload_df, use_container_width=True)
    
    # Handover compliance
    st.subheader("Shift Handover Compliance")
    
    cursor.execute('''
        SELECT shift_type, COUNT(*) as total, 
               SUM(CASE WHEN acknowledged = 1 THEN 1 ELSE 0 END) as acknowledged
        FROM shift_handovers 
        WHERE handover_date >= date('now', '-30 days')
        GROUP BY shift_type
    ''')
    handover_stats = cursor.fetchall()
    
    if handover_stats:
        handover_data = []
        for shift_type, total, acknowledged in handover_stats:
            compliance_rate = (acknowledged / total * 100) if total > 0 else 0
            handover_data.append({
                'Shift': shift_type,
                'Total': total,
                'Acknowledged': acknowledged,
                'Compliance Rate': f"{compliance_rate:.1f}%"
            })
        
        st.dataframe(pd.DataFrame(handover_data), use_container_width=True)

if __name__ == "__main__":
    main()