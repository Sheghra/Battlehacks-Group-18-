import streamlit as st
import pandas as pd
import sqlite3
import os
import datetime
from datetime import timedelta
import random

# Set page config
st.set_page_config(page_title="Hospital Staff Schedule System", layout="wide")

# Create data directory
os.makedirs('data', exist_ok=True)

# Initialize database with doctor tables
def init_database():
    conn = sqlite3.connect('data/hospital_schedule.db', check_same_thread=False)
    cursor = conn.cursor()
    
    # Existing tables (nurses, shifts, etc.)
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
    
    # Doctor table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS doctors (
        doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_name TEXT NOT NULL,
        specialization TEXT NOT NULL,
        qualification TEXT,
        department TEXT,
        contact_number TEXT,
        email TEXT,
        status TEXT DEFAULT 'Active',
        max_consultations INTEGER DEFAULT 20,
        preferred_shift TEXT,
        weekly_hours_limit INTEGER DEFAULT 48,
        emergency_contact TEXT
    )
    ''')
    
    # Doctor availability table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS doctor_availability (
        availability_id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER,
        day_of_week TEXT,
        start_time TIME,
        end_time TIME,
        available BOOLEAN DEFAULT TRUE,
        recurring BOOLEAN DEFAULT TRUE,
        valid_from DATE,
        valid_until DATE,
        FOREIGN KEY (doctor_id) REFERENCES doctors (doctor_id)
    )
    ''')
    
    # Doctor schedules table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS doctor_schedules (
        schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER,
        schedule_date DATE,
        shift_type TEXT,
        start_time TIME,
        end_time TIME,
        department TEXT,
        room_number TEXT,
        max_appointments INTEGER,
        current_appointments INTEGER DEFAULT 0,
        status TEXT DEFAULT 'Scheduled',
        emergency_cover BOOLEAN DEFAULT FALSE,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (doctor_id) REFERENCES doctors (doctor_id)
    )
    ''')
    
    # Emergency requests table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS emergency_requests (
        request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT,
        urgency_level TEXT,
        required_specialization TEXT,
        request_time DATETIME DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'Pending',
        assigned_doctor_id INTEGER,
        completion_time DATETIME,
        notes TEXT,
        FOREIGN KEY (assigned_doctor_id) REFERENCES doctors (doctor_id)
    )
    ''')
    
    # Doctor preferences table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS doctor_preferences (
        preference_id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER,
        preference_type TEXT,
        preference_value TEXT,
        priority INTEGER DEFAULT 1,
        FOREIGN KEY (doctor_id) REFERENCES doctors (doctor_id)
    )
    ''')
    
    # Existing tables (shifts, nursing_schedules, etc.)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS shifts (
        shift_id INTEGER PRIMARY KEY AUTOINCREMENT,
        shift_name TEXT NOT NULL,
        start_time TIME,
        end_time TIME,
        duration_hours INTEGER
    )
    ''')
    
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
    
    # Add sample doctor data if empty
    cursor.execute('SELECT COUNT(*) FROM doctors')
    if cursor.fetchone()[0] == 0:
        doctors = [
            ('Dr. Sarah Wilson', 'Cardiology', 'MD', 'Cardiology', '555-0201', 'sarah.wilson@hospital.com', 'Active', 25, 'Morning', 48, '555-0001'),
            ('Dr. Michael Chen', 'Neurology', 'MD, PhD', 'Neurology', '555-0202', 'michael.chen@hospital.com', 'Active', 20, 'Day', 42, '555-0002'),
            ('Dr. Priya Patel', 'Pediatrics', 'MD', 'Pediatrics', '555-0203', 'priya.patel@hospital.com', 'Active', 30, 'Morning', 45, '555-0003'),
            ('Dr. Robert Kim', 'Emergency Medicine', 'MD', 'Emergency', '555-0204', 'robert.kim@hospital.com', 'Active', 15, 'Night', 50, '555-0004'),
            ('Dr. Maria Garcia', 'Orthopedics', 'MD', 'Orthopedics', '555-0205', 'maria.garcia@hospital.com', 'Active', 22, 'Evening', 40, '555-0005')
        ]
        for doctor in doctors:
            cursor.execute('''
                INSERT INTO doctors 
                (doctor_name, specialization, qualification, department, contact_number, email, status, max_consultations, preferred_shift, weekly_hours_limit, emergency_contact)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', doctor)
        
        # Add sample availability
        doctor_ids = [1, 2, 3, 4, 5]
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        
        for doc_id in doctor_ids:
            for day in days:
                cursor.execute('''
                    INSERT INTO doctor_availability 
                    (doctor_id, day_of_week, start_time, end_time, available, recurring)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (doc_id, day, '09:00', '17:00', True, True))
    
    # Add existing sample data for nurses, shifts, etc.
    cursor.execute('SELECT COUNT(*) FROM nurses')
    if cursor.fetchone()[0] == 0:
        # ... (existing nurse sample data)
        nurses = [
            ('Sarah Johnson', 'RN', 'Medical-Surgical', 8, '555-0101', 'sarah@hospital.com', 'Active', 6, 'Morning'),
            ('Michael Chen', 'RN', 'ICU', 12, '555-0102', 'michael@hospital.com', 'Active', 4, 'Night'),
            ('Priya Patel', 'LPN', 'Pediatrics', 5, '555-0103', 'priya@hospital.com', 'Active', 8, 'Evening'),
        ]
        for nurse in nurses:
            cursor.execute('''
                INSERT INTO nurses 
                (nurse_name, qualification, specialization, experience_years, contact_number, email, status, max_patients, preferred_shift)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', nurse)
        
        shifts = [
            ('Morning Shift', '07:00', '15:00', 8),
            ('Evening Shift', '15:00', '23:00', 8),
            ('Night Shift', '23:00', '07:00', 8),
        ]
        for shift in shifts:
            cursor.execute('INSERT INTO shifts (shift_name, start_time, end_time, duration_hours) VALUES (?, ?, ?, ?)', shift)
    
    conn.commit()
    return conn, cursor

def calculate_doctor_workload(doctor_id, date, cursor):
    """Calculate current workload for a doctor"""
    cursor.execute('''
        SELECT COUNT(*) FROM doctor_schedules 
        WHERE doctor_id = ? AND schedule_date = ? AND status = "Scheduled"
    ''', (doctor_id, date))
    scheduled_shifts = cursor.fetchone()[0]
    
    cursor.execute('''
        SELECT current_appointments FROM doctor_schedules 
        WHERE doctor_id = ? AND schedule_date = ?
    ''', (doctor_id, date))
    appointments = cursor.fetchall()
    total_appointments = sum(appt[0] for appt in appointments) if appointments else 0
    
    return scheduled_shifts * 8 + total_appointments  # Weighted score

def check_doctor_availability(doctor_id, date, start_time, end_time, cursor):
    """Check if doctor is available at given time"""
    day_of_week = date.strftime('%A')
    
    cursor.execute('''
        SELECT available FROM doctor_availability 
        WHERE doctor_id = ? AND day_of_week = ? AND recurring = 1
    ''', (doctor_id, day_of_week))
    availability = cursor.fetchone()
    
    if not availability or not availability[0]:
        return False
    
    cursor.execute('''
        SELECT COUNT(*) FROM doctor_schedules 
        WHERE doctor_id = ? AND schedule_date = ? 
        AND status = "Scheduled"
        AND ((start_time <= ? AND end_time >= ?) OR (start_time <= ? AND end_time >= ?))
    ''', (doctor_id, date, start_time, start_time, end_time, end_time))
    
    conflicts = cursor.fetchone()[0]
    return conflicts == 0

def generate_ai_doctor_roster(department, start_date, end_date, cursor, conn):
    """AI-powered doctor roster generation"""
    
    # Get available doctors in department
    cursor.execute('''
        SELECT doctor_id, doctor_name, specialization, max_consultations, weekly_hours_limit 
        FROM doctors 
        WHERE department = ? AND status = "Active"
    ''', (department,))
    doctors = cursor.fetchall()
    
    schedules = []
    current_date = start_date
    
    while current_date <= end_date:
        day_of_week = current_date.strftime('%A')
        
        for doctor in doctors:
            doctor_id, name, specialization, max_consults, hours_limit = doctor
            
            # Check availability for this day
            if check_doctor_availability(doctor_id, current_date, '09:00', '17:00', cursor):
                # Calculate current workload
                current_workload = calculate_doctor_workload(doctor_id, current_date, cursor)
                
                # AI logic: assign shift if workload is manageable
                if current_workload < hours_limit * 0.8:  # 80% capacity threshold
                    schedules.append({
                        'doctor_id': doctor_id,
                        'doctor_name': name,
                        'date': current_date,
                        'shift_type': 'Day Shift',
                        'start_time': '09:00',
                        'end_time': '17:00',
                        'department': department,
                        'max_appointments': max_consults
                    })
        
        current_date += timedelta(days=1)
    
    return schedules

def assign_emergency_doctor(specialization, urgency, cursor, conn):
    """AI-powered emergency doctor assignment"""
    
    cursor.execute('''
        SELECT d.doctor_id, d.doctor_name, d.specialization,
               COUNT(ds.schedule_id) as current_assignments
        FROM doctors d
        LEFT JOIN doctor_schedules ds ON d.doctor_id = ds.doctor_id 
            AND ds.schedule_date = date('now') 
            AND ds.status = "Scheduled"
        WHERE d.specialization = ? AND d.status = "Active"
        GROUP BY d.doctor_id
        ORDER BY current_assignments ASC
    ''', (specialization,))
    
    available_doctors = cursor.fetchall()
    
    if available_doctors:
        # Select doctor with least current assignments
        best_doctor = available_doctors[0]
        return best_doctor[0], best_doctor[1]  # doctor_id, doctor_name
    
    return None, None

def main():
    st.title("🏥 AI Hospital Staff Schedule System")
    st.markdown("### Doctor & Nurse Rostering • Availability Tracking • Emergency Management")
    
    # Initialize database
    conn, cursor = init_database()
    
    # Navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", [
        "📊 Dashboard",
        "👥 Staff Management", 
        "👨‍⚕️ Doctor Rostering",
        "👩‍⚕️ Nurse Rostering",
        "🚨 Emergency Management",
        "📅 Schedules & Availability",
        "📈 Analytics & Reports"
    ])
    
    # Page routing
    if page == "📊 Dashboard":
        show_dashboard(cursor)
    elif page == "👥 Staff Management":
        show_staff_management(cursor, conn)
    elif page == "👨‍⚕️ Doctor Rostering":
        show_doctor_rostering(cursor, conn)
    elif page == "👩‍⚕️ Nurse Rostering":
        show_nurse_rostering(cursor, conn)
    elif page == "🚨 Emergency Management":
        show_emergency_management(cursor, conn)
    elif page == "📅 Schedules & Availability":
        show_schedules_availability(cursor, conn)
    elif page == "📈 Analytics & Reports":
        show_analytics_reports(cursor)
    
    conn.close()

def show_dashboard(cursor):
    st.header("📊 Hospital Staff Dashboard")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    cursor.execute('SELECT COUNT(*) FROM doctors WHERE status = "Active"')
    active_doctors = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM nurses WHERE status = "Active"')
    active_nurses = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM emergency_requests WHERE status = "Pending"')
    pending_emergencies = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM doctor_schedules WHERE schedule_date = date("now")')
    today_schedules = cursor.fetchone()[0]
    
    with col1:
        st.metric("Active Doctors", active_doctors)
    with col2:
        st.metric("Active Nurses", active_nurses)
    with col3:
        st.metric("Pending Emergencies", pending_emergencies)
    with col4:
        st.metric("Today's Schedules", today_schedules)
    
    # Today's doctor schedule
    st.subheader("👨‍⚕️ Today's Doctor Schedule")
    
    today = datetime.date.today()
    cursor.execute('''
        SELECT d.doctor_name, ds.department, ds.shift_type, ds.start_time, ds.end_time, ds.current_appointments
        FROM doctor_schedules ds
        JOIN doctors d ON ds.doctor_id = d.doctor_id
        WHERE ds.schedule_date = ?
        ORDER BY ds.start_time
    ''', (today,))
    
    doctor_schedule = cursor.fetchall()
    
    if doctor_schedule:
        schedule_data = []
        for name, dept, shift, start, end, appointments in doctor_schedule:
            schedule_data.append({
                'Doctor': name,
                'Department': dept,
                'Shift': shift,
                'Time': f"{start} - {end}",
                'Appointments': appointments
            })
        
        st.dataframe(pd.DataFrame(schedule_data), use_container_width=True)
    else:
        st.info("No doctor schedules for today.")

def show_staff_management(cursor, conn):
    st.header("👥 Staff Management")
    
    tab1, tab2, tab3 = st.tabs(["Doctor Directory", "Add Doctor", "Availability Setup"])
    
    with tab1:
        st.subheader("Doctor Directory")
        
        cursor.execute('''
            SELECT doctor_id, doctor_name, specialization, department, 
                   contact_number, status, max_consultations
            FROM doctors
            ORDER BY doctor_name
        ''')
        doctors = cursor.fetchall()
        
        if doctors:
            for doc_id, name, spec, dept, contact, status, max_consults in doctors:
                with st.expander(f"👨‍⚕️ {name} - {spec} ({dept})"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Department:** {dept}")
                        st.write(f"**Contact:** {contact}")
                        st.write(f"**Status:** {status}")
                    
                    with col2:
                        st.write(f"**Max Consultations:** {max_consults}")
                        
                        if st.button("View Schedule", key=f"doc_schedule_{doc_id}"):
                            st.session_state.view_doctor = doc_id
                        
                        if st.button("Deactivate", key=f"deactivate_doc_{doc_id}"):
                            cursor.execute('UPDATE doctors SET status = "Inactive" WHERE doctor_id = ?', (doc_id,))
                            conn.commit()
                            st.success(f"Doctor {name} deactivated!")
                            st.rerun()
    
    with tab2:
        st.subheader("Add New Doctor")
        
        with st.form("new_doctor_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                doctor_name = st.text_input("Full Name*")
                specialization = st.selectbox("Specialization*", 
                    ["Cardiology", "Neurology", "Pediatrics", "Emergency Medicine", 
                     "Orthopedics", "Surgery", "Internal Medicine", "Radiology"])
                department = st.selectbox("Department*",
                    ["Cardiology", "Neurology", "Pediatrics", "Emergency", 
                     "Orthopedics", "Surgery", "Internal Medicine"])
                qualification = st.text_input("Qualification*", value="MD")
            
            with col2:
                contact_number = st.text_input("Contact Number*")
                email = st.text_input("Email Address*")
                max_consultations = st.number_input("Max Daily Consultations", min_value=1, max_value=50, value=20)
                weekly_hours_limit = st.number_input("Weekly Hours Limit", min_value=10, max_value=80, value=48)
                preferred_shift = st.selectbox("Preferred Shift", 
                    ["Morning", "Evening", "Night", "Day", "No Preference"])
            
            if st.form_submit_button("Add Doctor", type="primary"):
                if doctor_name and specialization and department:
                    cursor.execute('''
                        INSERT INTO doctors 
                        (doctor_name, specialization, department, qualification,
                         contact_number, email, max_consultations, weekly_hours_limit, preferred_shift)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (doctor_name, specialization, department, qualification,
                          contact_number, email, max_consultations, weekly_hours_limit, preferred_shift))
                    
                    conn.commit()
                    st.success(f"✅ Doctor {doctor_name} added successfully!")
                else:
                    st.error("❌ Please fill in all required fields")
    
    with tab3:
        st.subheader("Doctor Availability Setup")
        
        cursor.execute('SELECT doctor_id, doctor_name FROM doctors WHERE status = "Active"')
        doctors = cursor.fetchall()
        doctor_options = {name: doc_id for doc_id, name in doctors}
        
        selected_doctor = st.selectbox("Select Doctor", list(doctor_options.keys()))
        doctor_id = doctor_options[selected_doctor]
        
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        for day in days:
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                st.write(f"**{day}**")
            with col2:
                start_time = st.time_input(f"Start {day}", datetime.time(9, 0), key=f"start_{day}")
                end_time = st.time_input(f"End {day}", datetime.time(17, 0), key=f"end_{day}")
            with col3:
                available = st.checkbox("Available", value=True, key=f"avail_{day}")
            
            if st.button(f"Save {day} Availability", key=f"save_{day}"):
                cursor.execute('''
                    INSERT OR REPLACE INTO doctor_availability 
                    (doctor_id, day_of_week, start_time, end_time, available, recurring)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (doctor_id, day, start_time, end_time, available, True))
                conn.commit()
                st.success(f"Availability for {day} saved!")

def show_doctor_rostering(cursor, conn):
    st.header("👨‍⚕️ AI Doctor Rostering")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Doctor Roster")
        
        with st.form("doctor_roster_form"):
            start_date = st.date_input("Start Date*", datetime.date.today())
            end_date = st.date_input("End Date*", datetime.date.today() + timedelta(days=7))
            department = st.selectbox("Department*", 
                ["Cardiology", "Neurology", "Pediatrics", "Emergency", "Orthopedics", "Surgery"])
            
            submitted = st.form_submit_button("🤖 Generate AI Roster", type="primary")
        
        if submitted:
            schedules = generate_ai_doctor_roster(department, start_date, end_date, cursor, conn)
            
            if schedules:
                st.success(f"✅ AI Roster Generated with {len(schedules)} shifts!")
                
                schedule_data = []
                for schedule in schedules:
                    schedule_data.append({
                        'Doctor': schedule['doctor_name'],
                        'Date': schedule['date'],
                        'Shift': schedule['shift_type'],
                        'Time': f"{schedule['start_time']} - {schedule['end_time']}",
                        'Max Appointments': schedule['max_appointments']
                    })
                
                st.dataframe(pd.DataFrame(schedule_data), use_container_width=True)
                
                if st.button("💾 Save Doctor Roster"):
                    for schedule in schedules:
                        cursor.execute('''
                            INSERT INTO doctor_schedules 
                            (doctor_id, schedule_date, shift_type, start_time, end_time, 
                             department, max_appointments)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (schedule['doctor_id'], schedule['date'], schedule['shift_type'],
                              schedule['start_time'], schedule['end_time'], 
                              schedule['department'], schedule['max_appointments']))
                    
                    conn.commit()
                    st.success("✅ Doctor roster saved successfully!")
                    st.rerun()
            else:
                st.error("❌ No available doctors found for the selected criteria.")
    
    with col2:
        st.subheader("Current Doctor Workload")
        
        cursor.execute('''
            SELECT d.doctor_name, d.specialization, 
                   COUNT(ds.schedule_id) as scheduled_shifts,
                   SUM(ds.current_appointments) as total_appointments
            FROM doctors d
            LEFT JOIN doctor_schedules ds ON d.doctor_id = ds.doctor_id 
                AND ds.schedule_date >= date('now') 
                AND ds.schedule_date <= date('now', '+7 days')
            WHERE d.status = "Active"
            GROUP BY d.doctor_id
            ORDER BY total_appointments DESC
        ''')
        
        workload_data = cursor.fetchall()
        
        if workload_data:
            workload_df = []
            for name, spec, shifts, appointments in workload_data:
                workload_df.append({
                    'Doctor': name,
                    'Specialization': spec,
                    'Scheduled Shifts': shifts,
                    'Appointments': appointments
                })
            
            st.dataframe(pd.DataFrame(workload_df), use_container_width=True)

def show_nurse_rostering(cursor, conn):
    st.header("👩‍⚕️ Nurse Rostering")
    # ... (your existing nurse rostering code)
    show_ai_rostering(cursor, conn)

def show_emergency_management(cursor, conn):
    st.header("🚨 Emergency Management")
    
    tab1, tab2 = st.tabs(["Emergency Requests", "Quick Assignment"])
    
    with tab1:
        st.subheader("New Emergency Request")
        
        with st.form("emergency_form"):
            patient_name = st.text_input("Patient Name*")
            urgency_level = st.selectbox("Urgency Level*", 
                ["Low", "Medium", "High", "Critical"])
            required_specialization = st.selectbox("Required Specialization*",
                ["Emergency Medicine", "Cardiology", "Neurology", "Surgery", "Orthopedics"])
            notes = st.text_area("Case Details")
            
            if st.form_submit_button("🚨 Submit Emergency Request", type="primary"):
                cursor.execute('''
                    INSERT INTO emergency_requests 
                    (patient_name, urgency_level, required_specialization, notes)
                    VALUES (?, ?, ?, ?)
                ''', (patient_name, urgency_level, required_specialization, notes))
                
                conn.commit()
                st.success("✅ Emergency request submitted!")
                
                # Auto-assign doctor for critical cases
                if urgency_level == "Critical":
                    doctor_id, doctor_name = assign_emergency_doctor(required_specialization, urgency_level, cursor, conn)
                    if doctor_id:
                        cursor.execute('''
                            UPDATE emergency_requests 
                            SET assigned_doctor_id = ?, status = "Assigned" 
                            WHERE request_id = (SELECT MAX(request_id) FROM emergency_requests)
                        ''', (doctor_id,))
                        conn.commit()
                        st.success(f"🚑 Critical case automatically assigned to Dr. {doctor_name}")
    
    with tab2:
        st.subheader("Pending Emergency Requests")
        
        cursor.execute('''
            SELECT er.request_id, er.patient_name, er.urgency_level, 
                   er.required_specialization, er.request_time, er.status,
                   d.doctor_name
            FROM emergency_requests er
            LEFT JOIN doctors d ON er.assigned_doctor_id = d.doctor_id
            WHERE er.status = "Pending"
            ORDER BY 
                CASE er.urgency_level 
                    WHEN 'Critical' THEN 1
                    WHEN 'High' THEN 2
                    WHEN 'Medium' THEN 3
                    WHEN 'Low' THEN 4
                END,
                er.request_time
        ''')
        
        emergencies = cursor.fetchall()
        
        if emergencies:
            for req_id, patient, urgency, spec, req_time, status, doctor in emergencies:
                with st.expander(f"🚨 {patient} - {urgency} Urgency"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Required:** {spec}")
                        st.write(f"**Request Time:** {req_time}")
                        st.write(f"**Status:** {status}")
                    
                    with col2:
                        if not doctor:
                            if st.button("Assign Doctor", key=f"assign_{req_id}"):
                                doctor_id, doctor_name = assign_emergency_doctor(spec, urgency, cursor, conn)
                                if doctor_id:
                                    cursor.execute('''
                                        UPDATE emergency_requests 
                                        SET assigned_doctor_id = ?, status = "Assigned" 
                                        WHERE request_id = ?
                                    ''', (doctor_id, req_id))
                                    conn.commit()
                                    st.success(f"Assigned to Dr. {doctor_name}")
                                    st.rerun()
                                else:
                                    st.error("No available doctors found!")
                        else:
                            st.write(f"**Assigned Doctor:** {doctor}")
                            if st.button("Mark Complete", key=f"complete_{req_id}"):
                                cursor.execute('''
                                    UPDATE emergency_requests 
                                    SET status = "Completed", completion_time = datetime('now')
                                    WHERE request_id = ?
                                ''', (req_id,))
                                conn.commit()
                                st.success("Emergency case completed!")
                                st.rerun()

def show_schedules_availability(cursor, conn):
    st.header("📅 Schedules & Availability")
    
    tab1, tab2 = st.tabs(["Doctor Schedules", "Real-time Availability"])
    
    with tab1:
        st.subheader("Doctor Schedules")
        
        view_date = st.date_input("View Schedule for Date", datetime.date.today())
        
        cursor.execute('''
            SELECT d.doctor_name, d.specialization, ds.shift_type, 
                   ds.start_time, ds.end_time, ds.department, ds.current_appointments,
                   ds.max_appointments
            FROM doctor_schedules ds
            JOIN doctors d ON ds.doctor_id = d.doctor_id
            WHERE ds.schedule_date = ?
            ORDER BY ds.start_time
        ''', (view_date,))
        
        schedules = cursor.fetchall()
        
        if schedules:
            schedule_data = []
            for name, spec, shift, start, end, dept, current, max_appt in schedules:
                utilization = (current / max_appt * 100) if max_appt > 0 else 0
                schedule_data.append({
                    'Doctor': name,
                    'Specialization': spec,
                    'Department': dept,
                    'Shift': shift,
                    'Time': f"{start} - {end}",
                    'Appointments': f"{current}/{max_appt}",
                    'Utilization': f"{utilization:.1f}%"
                })
            
            st.dataframe(pd.DataFrame(schedule_data), use_container_width=True)
        else:
            st.info("No schedules found for selected date.")
    
    with tab2:
        st.subheader("Real-time Doctor Availability")
        
        cursor.execute('''
            SELECT d.doctor_name, d.specialization, d.department,
                   GROUP_CONCAT(da.day_of_week || ': ' || da.start_time || '-' || da.end_time) as availability
            FROM doctors d
            LEFT JOIN doctor_availability da ON d.doctor_id = da.doctor_id AND da.available = 1
            WHERE d.status = "Active"
            GROUP BY d.doctor_id
        ''')
        
        availability_data = cursor.fetchall()
        
        if availability_data:
            avail_df = []
            for name, spec, dept, avail in availability_data:
                avail_df.append({
                    'Doctor': name,
                    'Specialization': spec,
                    'Department': dept,
                    'Availability': avail if avail else "Not set"
                })
            
            st.dataframe(pd.DataFrame(avail_df), use_container_width=True)

def show_analytics_reports(cursor):
    st.header("📈 Analytics & Reports")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Doctor Utilization")
        
        cursor.execute('''
            SELECT d.doctor_name, 
                   SUM(ds.current_appointments) as total_appointments,
                   SUM(ds.max_appointments) as max_appointments,
                   CASE WHEN SUM(ds.max_appointments) > 0 
                        THEN (SUM(ds.current_appointments) * 100.0 / SUM(ds.max_appointments)) 
                        ELSE 0 END as utilization_rate
            FROM doctors d
            LEFT JOIN doctor_schedules ds ON d.doctor_id = ds.doctor_id 
                AND ds.schedule_date >= date('now', '-30 days')
            WHERE d.status = "Active"
            GROUP BY d.doctor_id
            ORDER BY utilization_rate DESC
        ''')
        
        utilization_data = cursor.fetchall()
        
        if utilization_data:
            util_df = []
            for name, current, max_appt, utilization in utilization_data:
                util_df.append({
                    'Doctor': name,
                    'Appointments': f"{current}/{max_appt}",
                    'Utilization Rate': f"{utilization:.1f}%"
                })
            
            st.dataframe(pd.DataFrame(util_df), use_container_width=True)
    
    with col2:
        st.subheader("Emergency Response Metrics")
        
        cursor.execute('''
            SELECT urgency_level, COUNT(*) as count,
                   AVG((julianday(completion_time) - julianday(request_time)) * 24) as avg_response_hours
            FROM emergency_requests 
            WHERE status = "Completed"
            GROUP BY urgency_level
        ''')
        
        emergency_stats = cursor.fetchall()
        
        if emergency_stats:
            emergency_df = []
            for urgency, count, avg_hours in emergency_stats:
                emergency_df.append({
                    'Urgency Level': urgency,
                    'Cases Completed': count,
                    'Avg Response Time (hours)': f"{avg_hours:.1f}" if avg_hours else "N/A"
                })
            
            st.dataframe(pd.DataFrame(emergency_df), use_container_width=True)

# Keep your existing nurse rostering function but rename it
def show_ai_rostering(cursor, conn):
    st.header("👩‍⚕️ AI-Powered Nurse Rostering")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Roster")
        
        with st.form("roster_form"):
            schedule_date = st.date_input("Schedule Date*", datetime.date.today())
            ward = st.selectbox("Ward*", 
                ["Medical-Surgical", "ICU", "Pediatrics", "Emergency", "Cardiac", "Geriatrics"])
            
            submitted = st.form_submit_button("🤖 Generate AI Roster", type="primary")
        
        if submitted:
            assignments = generate_ai_doctor_roster(ward, schedule_date, cursor, conn)
            
            if assignments:
                st.success("✅ AI Roster Generated Successfully!")
                
                assignment_data = []
                for assignment in assignments:
                    assignment_data.append({
                        'Patient': assignment['patient'],
                        'Nurse': assignment['nurse_name'],
                        'Acuity': assignment['acuity']
                    })
                
                st.dataframe(pd.DataFrame(assignment_data), use_container_width=True)
                
                if st.button("💾 Save Roster to Schedule"):
                    cursor.execute('DELETE FROM nursing_schedules WHERE schedule_date = ? AND assigned_ward = ?', 
                                 (schedule_date, ward))
                    
                    nurse_assignments = {}
                    for assignment in assignments:
                        nurse_id = assignment['nurse_id']
                        if nurse_id not in nurse_assignments:
                            nurse_assignments[nurse_id] = []
                        nurse_assignments[nurse_id].append(assignment['patient'])
                    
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
        # ... (rest of your existing nurse rostering code)

if __name__ == "__main__":
    main()