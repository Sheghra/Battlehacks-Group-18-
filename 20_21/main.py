import streamlit as st
import pandas as pd
import datetime
import json
import sqlite3
import os
from PIL import Image
import io
import base64

# Set page config
st.set_page_config(page_title="PT & OT Management System", layout="wide")

# Create data directory
os.makedirs('data/therapy', exist_ok=True)

# Initialize database
def init_database():
    conn = sqlite3.connect('20_21/data/therapy/therapy_management.db', check_same_thread=False)
    cursor = conn.cursor()
    
    # Patients table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS patients (
        patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        contact TEXT,
        medical_history TEXT,
        referral_source TEXT,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Therapy preferences table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS therapy_preferences (
        preference_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        accepts_physiotherapy BOOLEAN,
        accepts_occupational_therapy BOOLEAN,
        consent_date DATETIME,
        FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
    )
    ''')
    
    # Physiotherapy sessions table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS physiotherapy_sessions (
        session_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        therapist_name TEXT,
        session_date DATE,
        session_type TEXT,
        duration_minutes INTEGER,
        exercises_performed TEXT,
        pain_level INTEGER,
        progress_notes TEXT,
        next_session_date DATE,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
    )
    ''')
    
    # Occupational therapy assessments table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ot_assessments (
        assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        therapist_name TEXT,
        assessment_date DATE,
        copm_performance_score INTEGER,
        copm_satisfaction_score INTEGER,
        fim_score INTEGER,
        functional_goals TEXT,
        recommended_equipment TEXT,
        assessment_notes TEXT,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
    )
    ''')
    
    # OT treatment sessions table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ot_sessions (
        session_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        therapist_name TEXT,
        session_date DATE,
        activities_performed TEXT,
        activity_difficulty TEXT,
        equipment_used TEXT,
        progress_notes TEXT,
        goal_achievement_percent INTEGER,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
    )
    ''')
    
    # Exercise library table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS exercise_library (
        exercise_id INTEGER PRIMARY KEY AUTOINCREMENT,
        exercise_name TEXT,
        category TEXT,
        description TEXT,
        video_url TEXT,
        difficulty_level TEXT,
        body_part TEXT
    )
    ''')
    
    # Add sample data if empty
    cursor.execute('SELECT COUNT(*) FROM patients')
    if cursor.fetchone()[0] == 0:
        # Add sample patients
        sample_patients = [
            ('John Smith', 65, 'Male', '555-0101', 'Hypertension, Diabetes', 'Cardiology'),
            ('Maria Garcia', 72, 'Female', '555-0102', 'Stroke, Arthritis', 'Neurology'),
            ('David Chen', 45, 'Male', '555-0103', 'Work injury, Back pain', 'Orthopedics')
        ]
        for patient in sample_patients:
            cursor.execute('''
                INSERT INTO patients (patient_name, age, gender, contact, medical_history, referral_source)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', patient)
        
        # Add sample exercise library
        sample_exercises = [
            ('Shoulder Flexion', 'ROM', 'Raise arm forward and upward', 'https://example.com/shoulder_flexion', 'Beginner', 'Shoulder'),
            ('Knee Extension', 'Strengthening', 'Straighten knee against resistance', 'https://example.com/knee_extension', 'Intermediate', 'Knee'),
            ('Balance Training', 'Balance', 'Stand on one leg with support', 'https://example.com/balance', 'Beginner', 'Lower Body'),
            ('Fine Motor Skills', 'OT', 'Buttoning and unbuttoning practice', 'https://example.com/fine_motor', 'Beginner', 'Hands'),
            ('Transfer Training', 'Functional', 'Practice bed to chair transfers', 'https://example.com/transfers', 'Intermediate', 'Full Body')
        ]
        for exercise in sample_exercises:
            cursor.execute('''
                INSERT INTO exercise_library (exercise_name, category, description, video_url, difficulty_level, body_part)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', exercise)
        
        conn.commit()
    
    return conn, cursor

def main():
    st.title("🏥 Integrated Physiotherapy & Occupational Therapy Management System")
    st.markdown("### Digital Platform for Comprehensive Rehabilitation Care")
    
    # Initialize database
    conn, cursor = init_database()
    
    # Navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", [
        "Patient Registration",
        "Therapy Preferences", 
        "Physiotherapy Sessions",
        "Occupational Therapy",
        "Progress Dashboard",
        "Exercise Library",
        "Reports & Discharge"
    ])
    
    # Page routing
    if page == "Patient Registration":
        show_patient_registration(cursor, conn)
    elif page == "Therapy Preferences":
        show_therapy_preferences(cursor, conn)
    elif page == "Physiotherapy Sessions":
        show_physiotherapy_sessions(cursor, conn)
    elif page == "Occupational Therapy":
        show_occupational_therapy(cursor, conn)
    elif page == "Progress Dashboard":
        show_progress_dashboard(cursor)
    elif page == "Exercise Library":
        show_exercise_library(cursor, conn)
    elif page == "Reports & Discharge":
        show_reports_discharge(cursor)
    
    conn.close()

def show_patient_registration(cursor, conn):
    st.header("👤 Patient Registration & Referral Management")
    
    with st.form("patient_registration_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            patient_name = st.text_input("Patient Full Name*")
            age = st.number_input("Age*", min_value=0, max_value=120, value=30)
            gender = st.selectbox("Gender*", ["Male", "Female", "Other"])
            contact = st.text_input("Contact Number*")
        
        with col2:
            referral_source = st.selectbox("Referral Source*", 
                ["Cardiology", "Neurology", "Orthopedics", "General Medicine", "Surgery", "Self-referral"])
            medical_history = st.text_area("Medical History & Conditions", 
                placeholder="List relevant medical conditions, surgeries, etc.")
        
        if st.form_submit_button("Register Patient", type="primary"):
            if patient_name and age and gender and contact and referral_source:
                cursor.execute('''
                    INSERT INTO patients (patient_name, age, gender, contact, medical_history, referral_source)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (patient_name, age, gender, contact, medical_history, referral_source))
                conn.commit()
                st.success(f"✅ Patient {patient_name} registered successfully!")
            else:
                st.error("❌ Please fill in all required fields (*)")

def show_therapy_preferences(cursor, conn):
    st.header("✅ Therapy Consent & Preferences")
    
    # Get all patients
    cursor.execute('SELECT patient_id, patient_name FROM patients ORDER BY patient_name')
    patients = cursor.fetchall()
    
    if patients:
        patient_options = {f"{name} (ID: {pid})": pid for pid, name in patients}
        selected_patient = st.selectbox("Select Patient", list(patient_options.keys()))
        patient_id = patient_options[selected_patient]
        
        st.subheader("Therapy Options")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🏃‍♂️ Physiotherapy")
            st.info("Focuses on movement, strength, and physical function")
            accepts_pt = st.checkbox("Accept Physiotherapy", value=True)
            
        with col2:
            st.markdown("#### 🛠️ Occupational Therapy")
            st.info("Focuses on daily living activities and functional independence")
            accepts_ot = st.checkbox("Accept Occupational Therapy", value=True)
        
        consent_date = st.date_input("Consent Date", datetime.date.today())
        
        if st.button("Save Therapy Preferences", type="primary"):
            # Check if preferences already exist
            cursor.execute('SELECT * FROM therapy_preferences WHERE patient_id = ?', (patient_id,))
            existing = cursor.fetchone()
            
            if existing:
                cursor.execute('''
                    UPDATE therapy_preferences 
                    SET accepts_physiotherapy = ?, accepts_occupational_therapy = ?, consent_date = ?
                    WHERE patient_id = ?
                ''', (accepts_pt, accepts_ot, consent_date, patient_id))
            else:
                cursor.execute('''
                    INSERT INTO therapy_preferences (patient_id, accepts_physiotherapy, accepts_occupational_therapy, consent_date)
                    VALUES (?, ?, ?, ?)
                ''', (patient_id, accepts_pt, accepts_ot, consent_date))
            
            conn.commit()
            
            # Show summary
            st.success("✅ Therapy preferences saved successfully!")
            st.subheader("Selected Therapies:")
            if accepts_pt:
                st.write("✅ **Physiotherapy**: Movement, strength, and physical function training")
            if accepts_ot:
                st.write("✅ **Occupational Therapy**: Daily living activities and functional independence")
            
            if not accepts_pt and not accepts_ot:
                st.warning("⚠️ No therapies selected. Patient will not receive rehabilitation services.")
    
    else:
        st.info("No patients registered. Please register patients first.")

def show_physiotherapy_sessions(cursor, conn):
    st.header("🏃‍♂️ Physiotherapy Session Management")
    
    # Get patients who accept physiotherapy
    cursor.execute('''
        SELECT p.patient_id, p.patient_name 
        FROM patients p
        JOIN therapy_preferences tp ON p.patient_id = tp.patient_id
        WHERE tp.accepts_physiotherapy = 1
    ''')
    patients = cursor.fetchall()
    
    if patients:
        patient_options = {f"{name} (ID: {pid})": pid for pid, name in patients}
        selected_patient = st.selectbox("Select Patient", list(patient_options.keys()))
        patient_id = patient_options[selected_patient]
        
        with st.form("pt_session_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                therapist_name = st.text_input("Therapist Name*")
                session_date = st.date_input("Session Date*", datetime.date.today())
                session_type = st.selectbox("Session Type*", 
                    ["Initial Assessment", "Follow-up", "Discharge", "Review"])
                duration_minutes = st.number_input("Duration (minutes)*", min_value=5, max_value=180, value=45)
            
            with col2:
                pain_level = st.slider("Pain Level (0-10)*", 0, 10, 3)
                next_session_date = st.date_input("Next Session Date", 
                    datetime.date.today() + datetime.timedelta(days=7))
            
            # Exercise selection
            st.subheader("Exercises Performed")
            cursor.execute('SELECT exercise_name, description FROM exercise_library WHERE category IN ("ROM", "Strengthening", "Balance")')
            exercises = cursor.fetchall()
            
            selected_exercises = []
            for ex_name, description in exercises:
                if st.checkbox(f"{ex_name}: {description}"):
                    selected_exercises.append(ex_name)
            
            progress_notes = st.text_area("Progress Notes & Observations*", 
                placeholder="Document patient progress, challenges, modifications...", height=100)
            
            if st.form_submit_button("💾 Save Session", type="primary"):
                if therapist_name and progress_notes:
                    cursor.execute('''
                        INSERT INTO physiotherapy_sessions 
                        (patient_id, therapist_name, session_date, session_type, duration_minutes, 
                         exercises_performed, pain_level, progress_notes, next_session_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        patient_id, therapist_name, session_date, session_type, duration_minutes,
                        json.dumps(selected_exercises), pain_level, progress_notes, next_session_date
                    ))
                    conn.commit()
                    st.success("✅ Physiotherapy session saved successfully!")
                else:
                    st.error("❌ Please fill in all required fields (*)")
    
    else:
        st.info("No patients have consented to physiotherapy. Update therapy preferences first.")

def show_occupational_therapy(cursor, conn):
    st.header("🛠️ Occupational Therapy Management")
    
    tab1, tab2, tab3 = st.tabs(["📋 Initial Assessment", "💼 Treatment Sessions", "🎯 Goal Tracking"])
    
    with tab1:
        show_ot_assessment(cursor, conn)
    
    with tab2:
        show_ot_sessions(cursor, conn)
    
    with tab3:
        show_ot_goals(cursor)

def show_ot_assessment(cursor, conn):
    st.subheader("Occupational Therapy Initial Assessment")
    
    # Get patients who accept occupational therapy
    cursor.execute('''
        SELECT p.patient_id, p.patient_name 
        FROM patients p
        JOIN therapy_preferences tp ON p.patient_id = tp.patient_id
        WHERE tp.accepts_occupational_therapy = 1
    ''')
    patients = cursor.fetchall()
    
    if patients:
        patient_options = {f"{name} (ID: {pid})": pid for pid, name in patients}
        selected_patient = st.selectbox("Select Patient for Assessment", list(patient_options.keys()), key="ot_assess")
        patient_id = patient_options[selected_patient]
        
        with st.form("ot_assessment_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                therapist_name = st.text_input("OT Therapist Name*", key="ot_therapist")
                assessment_date = st.date_input("Assessment Date*", datetime.date.today(), key="ot_date")
                
                st.markdown("#### COPM Assessment")
                st.info("Canadian Occupational Performance Measure")
                copm_performance = st.slider("Performance Score (1-10)*", 1, 10, 5)
                copm_satisfaction = st.slider("Satisfaction Score (1-10)*", 1, 10, 5)
            
            with col2:
                st.markdown("#### FIM Assessment")
                st.info("Functional Independence Measure")
                fim_score = st.slider("FIM Score (18-126)*", 18, 126, 80)
                
                recommended_equipment = st.text_area("Recommended Equipment",
                    placeholder="Adaptive devices, assistive technology...")
            
            functional_goals = st.text_area("Functional Goals*",
                placeholder="Patient's specific goals for daily living activities...", height=80)
            
            assessment_notes = st.text_area("Assessment Notes & Recommendations*",
                placeholder="Clinical observations, treatment recommendations...", height=100)
            
            if st.form_submit_button("💾 Save OT Assessment", type="primary"):
                if therapist_name and functional_goals and assessment_notes:
                    cursor.execute('''
                        INSERT INTO ot_assessments 
                        (patient_id, therapist_name, assessment_date, copm_performance_score, 
                         copm_satisfaction_score, fim_score, functional_goals, recommended_equipment, assessment_notes)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        patient_id, therapist_name, assessment_date, copm_performance,
                        copm_satisfaction, fim_score, functional_goals, recommended_equipment, assessment_notes
                    ))
                    conn.commit()
                    st.success("✅ OT assessment saved successfully!")
                else:
                    st.error("❌ Please fill in all required fields (*)")
    
    else:
        st.info("No patients have consented to occupational therapy. Update therapy preferences first.")

def show_ot_sessions(cursor, conn):
    st.subheader("OT Treatment Sessions")
    
    # Get patients with OT assessments
    cursor.execute('''
        SELECT DISTINCT p.patient_id, p.patient_name 
        FROM patients p
        JOIN ot_assessments ota ON p.patient_id = ota.patient_id
    ''')
    patients = cursor.fetchall()
    
    if patients:
        patient_options = {f"{name} (ID: {pid})": pid for pid, name in patients}
        selected_patient = st.selectbox("Select Patient", list(patient_options.keys()), key="ot_session")
        patient_id = patient_options[selected_patient]
        
        with st.form("ot_session_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                therapist_name = st.text_input("Therapist Name*", key="ot_session_therapist")
                session_date = st.date_input("Session Date*", datetime.date.today(), key="ot_session_date")
                activity_difficulty = st.selectbox("Activity Difficulty", 
                    ["Minimal Assistance", "Moderate Assistance", "Standby Assistance", "Independent"])
            
            with col2:
                equipment_used = st.text_input("Equipment Used", placeholder="Adaptive utensils, reacher, etc.")
                goal_achievement = st.slider("Goal Achievement (%)", 0, 100, 50)
            
            # Activity selection
            st.write("**Activities Performed**")
            cursor.execute('SELECT exercise_name, description FROM exercise_library WHERE category IN ("OT", "Functional")')
            activities = cursor.fetchall()
            
            selected_activities = []
            for act_name, description in activities:
                if st.checkbox(f"{act_name}: {description}", key=f"act_{act_name}"):
                    selected_activities.append(act_name)
            
            custom_activity = st.text_input("Custom Activity", placeholder="Add activity not in library")
            if custom_activity:
                selected_activities.append(custom_activity)
            
            progress_notes = st.text_area("Session Notes & Progress*",
                placeholder="Document patient performance, challenges, achievements...", height=100)
            
            if st.form_submit_button("💾 Save OT Session", type="primary"):
                if therapist_name and progress_notes:
                    cursor.execute('''
                        INSERT INTO ot_sessions 
                        (patient_id, therapist_name, session_date, activities_performed, 
                         activity_difficulty, equipment_used, progress_notes, goal_achievement_percent)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        patient_id, therapist_name, session_date, json.dumps(selected_activities),
                        activity_difficulty, equipment_used, progress_notes, goal_achievement
                    ))
                    conn.commit()
                    st.success("✅ OT session saved successfully!")
                else:
                    st.error("❌ Please fill in all required fields (*)")
    
    else:
        st.info("No patients have OT assessments. Complete initial assessments first.")

def show_ot_goals(cursor):
    st.subheader("OT Goal Progress Tracking")
    
    # Get patients with OT assessments
    cursor.execute('''
        SELECT p.patient_id, p.patient_name, ota.functional_goals, ota.assessment_date
        FROM patients p
        JOIN ot_assessments ota ON p.patient_id = ota.patient_id
        ORDER BY ota.assessment_date DESC
    ''')
    assessments = cursor.fetchall()
    
    if assessments:
        for patient_id, patient_name, goals, assess_date in assessments:
            with st.expander(f"📋 {patient_name} - Goals from {assess_date}"):
                st.write(f"**Functional Goals:** {goals}")
                
                # Get session progress
                cursor.execute('''
                    SELECT session_date, goal_achievement_percent, progress_notes
                    FROM ot_sessions 
                    WHERE patient_id = ?
                    ORDER BY session_date
                ''', (patient_id,))
                sessions = cursor.fetchall()
                
                if sessions:
                    progress_data = []
                    for session_date, achievement, notes in sessions:
                        progress_data.append({
                            'Date': session_date,
                            'Goal Achievement %': achievement,
                            'Notes': notes
                        })
                    
                    df = pd.DataFrame(progress_data)
                    st.dataframe(df, use_container_width=True)
                    
                    # Progress chart
                    if len(progress_data) > 1:
                        chart_data = df[['Date', 'Goal Achievement %']].set_index('Date')
                        st.line_chart(chart_data)
                else:
                    st.info("No treatment sessions recorded yet.")
    
    else:
        st.info("No OT assessments found. Complete initial assessments first.")

def show_progress_dashboard(cursor):
    st.header("📊 Therapy Progress Dashboard")
    
    # Overall statistics
    col1, col2, col3, col4 = st.columns(4)
    
    cursor.execute('SELECT COUNT(*) FROM patients')
    total_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM therapy_preferences WHERE accepts_physiotherapy = 1')
    pt_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM therapy_preferences WHERE accepts_occupational_therapy = 1')
    ot_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM physiotherapy_sessions')
    pt_sessions = cursor.fetchone()[0]
    
    with col1:
        st.metric("Total Patients", total_patients)
    with col2:
        st.metric("PT Patients", pt_patients)
    with col3:
        st.metric("OT Patients", ot_patients)
    with col4:
        st.metric("PT Sessions", pt_sessions)
    
    # Patient progress overview
    st.subheader("Patient Progress Overview")
    
    cursor.execute('''
        SELECT p.patient_name, 
               COUNT(DISTINCT ps.session_id) as pt_sessions,
               COUNT(DISTINCT ots.session_id) as ot_sessions,
               MAX(COALESCE(ps.session_date, ots.session_date)) as last_session
        FROM patients p
        LEFT JOIN physiotherapy_sessions ps ON p.patient_id = ps.patient_id
        LEFT JOIN ot_sessions ots ON p.patient_id = ots.patient_id
        GROUP BY p.patient_id, p.patient_name
    ''')
    patient_progress = cursor.fetchall()
    
    if patient_progress:
        progress_data = []
        for name, pt_sess, ot_sess, last_session in patient_progress:
            progress_data.append({
                'Patient': name,
                'PT Sessions': pt_sess,
                'OT Sessions': ot_sess,
                'Last Session': last_session
            })
        
        df = pd.DataFrame(progress_data)
        st.dataframe(df, use_container_width=True)

def show_exercise_library(cursor, conn):
    st.header("💪 Exercise & Activity Library")
    
    tab1, tab2 = st.tabs(["Browse Library", "Add New Exercise"])
    
    with tab1:
        st.subheader("Exercise Library")
        
        cursor.execute('SELECT * FROM exercise_library')
        exercises = cursor.fetchall()
        
        if exercises:
            for ex_id, name, category, desc, video_url, difficulty, body_part in exercises:
                with st.expander(f"🏃‍♂️ {name} ({category}) - {difficulty}"):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.write(f"**Description:** {desc}")
                        st.write(f"**Body Part:** {body_part}")
                        st.write(f"**Difficulty:** {difficulty}")
                    
                    with col2:
                        if video_url and video_url != "https://example.com/":
                            st.video(video_url)
                        else:
                            st.info("Video demonstration not available")
        
        else:
            st.info("No exercises in library. Add some exercises!")
    
    with tab2:
        st.subheader("Add New Exercise/Activity")
        
        with st.form("new_exercise_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                exercise_name = st.text_input("Exercise/Activity Name*")
                category = st.selectbox("Category*", 
                    ["ROM", "Strengthening", "Balance", "OT", "Functional", "Cardio"])
                difficulty_level = st.selectbox("Difficulty Level*", 
                    ["Beginner", "Intermediate", "Advanced"])
            
            with col2:
                body_part = st.selectbox("Body Part*",
                    ["Upper Body", "Lower Body", "Full Body", "Hands", "Core", "Balance"])
                video_url = st.text_input("Video URL (Optional)", 
                    placeholder="https://youtube.com/...")
            
            description = st.text_area("Description & Instructions*", 
                placeholder="Detailed instructions for performing the exercise...", height=100)
            
            if st.form_submit_button("💾 Add to Library", type="primary"):
                if exercise_name and category and description and difficulty_level and body_part:
                    cursor.execute('''
                        INSERT INTO exercise_library 
                        (exercise_name, category, description, video_url, difficulty_level, body_part)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (exercise_name, category, description, video_url, difficulty_level, body_part))
                    conn.commit()
                    st.success("✅ Exercise added to library successfully!")
                else:
                    st.error("❌ Please fill in all required fields (*)")

def show_reports_discharge(cursor):
    st.header("📋 Reports & Discharge Summaries")
    
    tab1, tab2, tab3 = st.tabs(["Therapy Reports", "Discharge Planning", "Data Export"])
    
    with tab1:
        st.subheader("Therapy Utilization Reports")
        
        # PT session report
        cursor.execute('''
            SELECT p.patient_name, ps.session_date, ps.session_type, ps.therapist_name, ps.duration_minutes
            FROM physiotherapy_sessions ps
            JOIN patients p ON ps.patient_id = p.patient_id
            ORDER BY ps.session_date DESC
        ''')
        pt_sessions = cursor.fetchall()
        
        if pt_sessions:
            st.write("**Physiotherapy Sessions**")
            pt_data = []
            for name, date, type, therapist, duration in pt_sessions:
                pt_data.append({
                    'Patient': name,
                    'Date': date,
                    'Type': type,
                    'Therapist': therapist,
                    'Duration (min)': duration
                })
            st.dataframe(pd.DataFrame(pt_data), use_container_width=True)
        
        # OT session report
        cursor.execute('''
            SELECT p.patient_name, ots.session_date, ots.therapist_name, ots.goal_achievement_percent
            FROM ot_sessions ots
            JOIN patients p ON ots.patient_id = p.patient_id
            ORDER BY ots.session_date DESC
        ''')
        ot_sessions = cursor.fetchall()
        
        if ot_sessions:
            st.write("**Occupational Therapy Sessions**")
            ot_data = []
            for name, date, therapist, achievement in ot_sessions:
                ot_data.append({
                    'Patient': name,
                    'Date': date,
                    'Therapist': therapist,
                    'Goal Achievement %': achievement
                })
            st.dataframe(pd.DataFrame(ot_data), use_container_width=True)
    
    with tab2:
        st.subheader("Discharge Summary Generator")
        
        cursor.execute('SELECT patient_id, patient_name FROM patients')
        patients = cursor.fetchall()
        
        if patients:
            patient_options = {f"{name} (ID: {pid})": pid for pid, name in patients}
            selected_patient = st.selectbox("Select Patient for Discharge", list(patient_options.keys()))
            patient_id = patient_options[selected_patient]
            
            if st.button("Generate Discharge Summary", type="primary"):
                # Get patient data
                cursor.execute('SELECT * FROM patients WHERE patient_id = ?', (patient_id,))
                patient = cursor.fetchone()
                
                cursor.execute('SELECT * FROM therapy_preferences WHERE patient_id = ?', (patient_id,))
                preferences = cursor.fetchone()
                
                cursor.execute('SELECT * FROM physiotherapy_sessions WHERE patient_id = ? ORDER BY session_date', (patient_id,))
                pt_sessions = cursor.fetchall()
                
                cursor.execute('SELECT * FROM ot_assessments WHERE patient_id = ?', (patient_id,))
                ot_assessments = cursor.fetchall()
                
                cursor.execute('SELECT * FROM ot_sessions WHERE patient_id = ? ORDER BY session_date', (patient_id,))
                ot_sessions = cursor.fetchall()
                
                # Generate summary
                st.subheader(f"Discharge Summary for {patient[1]}")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**Patient Information**")
                    st.write(f"Age: {patient[2]}")
                    st.write(f"Gender: {patient[3]}")
                    st.write(f"Medical History: {patient[5]}")
                
                with col2:
                    st.write("**Therapy Summary**")
                    if preferences:
                        st.write(f"Physiotherapy: {'✅ Yes' if preferences[2] else '❌ No'}")
                        st.write(f"Occupational Therapy: {'✅ Yes' if preferences[3] else '❌ No'}")
                
                st.write("**Treatment Summary**")
                st.write(f"Total PT Sessions: {len(pt_sessions)}")
                st.write(f"Total OT Sessions: {len(ot_sessions)}")
                
                st.write("**Recommendations**")
                st.text_area("Discharge Recommendations", 
                    placeholder="Enter home exercise program, follow-up recommendations, precautions...",
                    height=150)
    
    with tab3:
        st.subheader("Data Export")
        
        if st.button("Export All Data to CSV"):
            # Export patients
            cursor.execute('SELECT * FROM patients')
            patients_data = cursor.fetchall()
            patients_df = pd.DataFrame(patients_data, 
                columns=['ID', 'Name', 'Age', 'Gender', 'Contact', 'Medical History', 'Referral', 'Created'])
            
            # Export therapy sessions
            cursor.execute('''
                SELECT p.patient_name, ps.session_date, ps.session_type, ps.duration_minutes, ps.progress_notes
                FROM physiotherapy_sessions ps
                JOIN patients p ON ps.patient_id = p.patient_id
            ''')
            pt_data = cursor.fetchall()
            pt_df = pd.DataFrame(pt_data, 
                columns=['Patient', 'Date', 'Type', 'Duration', 'Notes'])
            
            # Create download links
            st.download_button(
                label="Download Patients Data",
                data=patients_df.to_csv(index=False),
                file_name="therapy_patients.csv",
                mime="text/csv"
            )
            
            st.download_button(
                label="Download PT Sessions",
                data=pt_df.to_csv(index=False),
                file_name="physiotherapy_sessions.csv",
                mime="text/csv"
            )

if __name__ == "__main__":
    main()