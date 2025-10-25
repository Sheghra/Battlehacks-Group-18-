import streamlit as st
import pandas as pd
import sqlite3
import os
import datetime
from datetime import timedelta
import random

# Set page config
st.set_page_config(page_title="Health Check-up Management", layout="wide")

# Create data directory
os.makedirs('data', exist_ok=True)

# Initialize database
def init_database():
    conn = sqlite3.connect('25/data/health_checkup.db', check_same_thread=False)
    cursor = conn.cursor()
    
    # Health packages table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS health_packages (
        package_id INTEGER PRIMARY KEY AUTOINCREMENT,
        package_name TEXT NOT NULL,
        package_description TEXT,
        tests_included TEXT,
        price DECIMAL(10,2),
        duration_hours INTEGER,
        target_age_group TEXT,
        recommended_frequency TEXT,
        is_active BOOLEAN DEFAULT TRUE
    )
    ''')
    
    # Bookings table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS package_bookings (
        booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT NOT NULL,
        patient_age INTEGER,
        patient_gender TEXT,
        patient_contact TEXT,
        patient_email TEXT,
        package_id INTEGER,
        booking_date DATE,
        preferred_date DATE,
        preferred_time TIME,
        status TEXT DEFAULT 'Scheduled',
        total_amount DECIMAL(10,2),
        payment_status TEXT DEFAULT 'Pending',
        assigned_doctor TEXT,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (package_id) REFERENCES health_packages (package_id)
    )
    ''')
    
    # Test results table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS test_results (
        result_id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER,
        test_name TEXT NOT NULL,
        test_category TEXT,
        result_value TEXT,
        normal_range TEXT,
        units TEXT,
        status TEXT DEFAULT 'Pending',
        result_date DATE,
        lab_technician TEXT,
        notes TEXT,
        FOREIGN KEY (booking_id) REFERENCES package_bookings (booking_id)
    )
    ''')
    
    # Clinical findings table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS clinical_findings (
        finding_id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER,
        doctor_name TEXT,
        examination_date DATE,
        blood_pressure TEXT,
        heart_rate INTEGER,
        respiratory_rate INTEGER,
        temperature DECIMAL(4,2),
        bmi DECIMAL(4,2),
        clinical_notes TEXT,
        risk_assessment TEXT,
        FOREIGN KEY (booking_id) REFERENCES package_bookings (booking_id)
    )
    ''')
    
    # Final reports table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS final_reports (
        report_id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER,
        generated_date DATE,
        overall_health_status TEXT,
        risk_level TEXT,
        recommendations TEXT,
        follow_up_required BOOLEAN DEFAULT FALSE,
        follow_up_date DATE,
        doctor_signature TEXT,
        report_url TEXT,
        is_delivered BOOLEAN DEFAULT FALSE,
        delivery_date DATE
    )
    ''')
    
    # Add sample health packages if empty
    cursor.execute('SELECT COUNT(*) FROM health_packages')
    if cursor.fetchone()[0] == 0:
        packages = [
            ('Basic Health Check', 'Essential health screening for adults', 
             '["Complete Blood Count", "Blood Sugar", "Liver Function", "Kidney Function", "ECG"]',
             1500.00, 3, '18-45', 'Annual'),
            
            ('Executive Health Check', 'Comprehensive health assessment for executives',
             '["Complete Blood Count", "Lipid Profile", "Thyroid Function", "Diabetes Panel", "Cardiac Markers", "Chest X-Ray", "Ultrasound Abdomen", "Treadmill Test"]',
             5000.00, 6, '35-60', 'Annual'),
            
            ('Senior Citizen Package', 'Specialized screening for senior citizens',
             '["Complete Blood Count", "Bone Density", "Vitamin D", "Prostate Specific Antigen", "Eye Checkup", "Hearing Test", "Cardiac Evaluation"]',
             3500.00, 4, '60+', 'Bi-Annual'),
            
            ('Women Wellness Package', 'Comprehensive health check for women',
             '["Complete Blood Count", "Thyroid Profile", "Calcium Levels", "Mammogram", "Pap Smear", "Bone Density", "Vitamin Levels"]',
             4000.00, 5, '25-65', 'Annual'),
            
            ('Cardiac Care Package', 'Focused cardiac health assessment',
             '["ECG", "Echocardiogram", "Stress Test", "Cardiac Markers", "Lipid Profile", "Blood Pressure Monitoring"]',
             4500.00, 4, '40+', 'As recommended')
        ]
        
        for package in packages:
            cursor.execute('''
                INSERT INTO health_packages 
                (package_name, package_description, tests_included, price, duration_hours, target_age_group, recommended_frequency)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', package)
        
        # Add sample bookings
        sample_bookings = [
            ('Rajesh Kumar', 42, 'Male', '9876543210', 'rajesh@email.com', 2, 
             '2024-01-15', '2024-01-20', '09:00', 'Completed', 5000.00, 'Paid', 'Dr. Sharma'),
            
            ('Priya Singh', 35, 'Female', '9876543211', 'priya@email.com', 4,
             '2024-01-16', '2024-01-22', '10:30', 'In Progress', 4000.00, 'Paid', 'Dr. Gupta'),
            
            ('Amit Patel', 68, 'Male', '9876543212', 'amit@email.com', 3,
             '2024-01-17', '2024-01-25', '11:00', 'Scheduled', 3500.00, 'Pending', 'Dr. Reddy')
        ]
        
        for booking in sample_bookings:
            cursor.execute('''
                INSERT INTO package_bookings 
                (patient_name, patient_age, patient_gender, patient_contact, patient_email, 
                 package_id, booking_date, preferred_date, preferred_time, status, total_amount, payment_status, assigned_doctor)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', booking)
        
        conn.commit()
    
    return conn, cursor

def main():
    st.title("🏥 Health Check-up Package Management System")
    st.markdown("### Digital Tracking for Comprehensive Health Assessments")
    
    # Initialize database
    conn, cursor = init_database()
    
    # Navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", [
        "📊 Dashboard",
        "📦 Package Management", 
        "📅 Book Health Check",
        "🔬 Test Tracking",
        "📋 Clinical Findings",
        "📄 Report Generation",
        "📈 Analytics & Insights"
    ])
    
    # Page routing
    if page == "📊 Dashboard":
        show_dashboard(cursor)
    elif page == "📦 Package Management":
        show_package_management(cursor, conn)
    elif page == "📅 Book Health Check":
        show_booking_management(cursor, conn)
    elif page == "🔬 Test Tracking":
        show_test_tracking(cursor, conn)
    elif page == "📋 Clinical Findings":
        show_clinical_findings(cursor, conn)
    elif page == "📄 Report Generation":
        show_report_generation(cursor, conn)
    elif page == "📈 Analytics & Insights":
        show_analytics(cursor)
    
    conn.close()

def show_dashboard(cursor):
    st.header("📊 Health Check-up Dashboard")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    cursor.execute('SELECT COUNT(*) FROM package_bookings WHERE status = "Completed"')
    completed_checkups = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM package_bookings WHERE status = "In Progress"')
    in_progress = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM package_bookings')
    total_bookings = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM health_packages WHERE is_active = TRUE')
    active_packages = cursor.fetchone()[0]
    
    with col1:
        st.metric("Completed Check-ups", completed_checkups)
    with col2:
        st.metric("In Progress", in_progress)
    with col3:
        st.metric("Total Bookings", total_bookings)
    with col4:
        st.metric("Active Packages", active_packages)
    
    # Recent bookings
    st.subheader("Recent Bookings")
    cursor.execute('''
        SELECT pb.booking_id, pb.patient_name, hp.package_name, pb.preferred_date, 
               pb.status, pb.assigned_doctor
        FROM package_bookings pb
        JOIN health_packages hp ON pb.package_id = hp.package_id
        ORDER BY pb.preferred_date DESC
        LIMIT 10
    ''')
    recent_bookings = cursor.fetchall()
    
    if recent_bookings:
        booking_data = []
        for bid, patient, package, date, status, doctor in recent_bookings:
            booking_data.append({
                'Booking ID': bid,
                'Patient': patient,
                'Package': package,
                'Date': date,
                'Status': status,
                'Doctor': doctor
            })
        
        df = pd.DataFrame(booking_data)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No bookings found.")

def show_package_management(cursor, conn):
    st.header("📦 Health Package Management")
    
    tab1, tab2 = st.tabs(["View Packages", "Create New Package"])
    
    with tab1:
        st.subheader("Available Health Packages")
        
        cursor.execute('SELECT * FROM health_packages WHERE is_active = TRUE')
        packages = cursor.fetchall()
        
        if packages:
            for pkg_id, name, desc, tests, price, duration, age_group, frequency, active in packages:
                with st.expander(f"🏥 {name} - ₹{price}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Description:** {desc}")
                        st.write(f"**Target Age Group:** {age_group}")
                        st.write(f"**Recommended Frequency:** {frequency}")
                        st.write(f"**Duration:** {duration} hours")
                    
                    with col2:
                        st.write("**Tests Included:**")
                        tests_list = eval(tests) if tests else []
                        for test in tests_list:
                            st.write(f"• {test}")
                    
                    if st.button("Edit Package", key=f"edit_{pkg_id}"):
                        st.session_state.edit_package = pkg_id
                    
                    if st.button("Deactivate", key=f"deactivate_{pkg_id}"):
                        cursor.execute('UPDATE health_packages SET is_active = FALSE WHERE package_id = ?', (pkg_id,))
                        conn.commit()
                        st.success("Package deactivated!")
                        st.rerun()
        else:
            st.info("No health packages available.")
    
    with tab2:
        st.subheader("Create New Health Package")
        
        with st.form("new_package_form"):
            package_name = st.text_input("Package Name*")
            package_description = st.text_area("Package Description*")
            
            col1, col2 = st.columns(2)
            with col1:
                price = st.number_input("Price (₹)*", min_value=0.0, value=1000.0)
                duration_hours = st.number_input("Duration (hours)*", min_value=1, value=3)
            with col2:
                target_age_group = st.selectbox("Target Age Group*", 
                    ["18-30", "30-45", "45-60", "60+", "All Ages"])
                recommended_frequency = st.selectbox("Recommended Frequency*",
                    ["Annual", "Bi-Annual", "Quarterly", "As recommended"])
            
            st.write("**Tests Included**")
            common_tests = [
                "Complete Blood Count", "Blood Sugar", "Liver Function", "Kidney Function",
                "Lipid Profile", "Thyroid Function", "ECG", "Chest X-Ray", "Ultrasound",
                "Vitamin D", "Bone Density", "Mammogram", "Pap Smear", "Cardiac Markers"
            ]
            
            selected_tests = []
            for test in common_tests:
                if st.checkbox(test):
                    selected_tests.append(test)
            
            custom_test = st.text_input("Add Custom Test")
            if custom_test:
                selected_tests.append(custom_test)
            
            if st.form_submit_button("Create Package", type="primary"):
                if package_name and package_description and selected_tests:
                    cursor.execute('''
                        INSERT INTO health_packages 
                        (package_name, package_description, tests_included, price, 
                         duration_hours, target_age_group, recommended_frequency)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (package_name, package_description, str(selected_tests), 
                          price, duration_hours, target_age_group, recommended_frequency))
                    
                    conn.commit()
                    st.success("✅ Health package created successfully!")
                else:
                    st.error("❌ Please fill in all required fields")

def show_booking_management(cursor, conn):
    st.header("📅 Book Health Check-up")
    
    tab1, tab2 = st.tabs(["New Booking", "Manage Bookings"])
    
    with tab1:
        st.subheader("Book New Health Check-up")
        
        # Get active packages
        cursor.execute('SELECT package_id, package_name, price FROM health_packages WHERE is_active = TRUE')
        packages = cursor.fetchall()
        
        if packages:
            package_options = {f"{name} - ₹{price}": pid for pid, name, price in packages}
            
            with st.form("booking_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    patient_name = st.text_input("Patient Name*")
                    patient_age = st.number_input("Age*", min_value=1, max_value=120)
                    patient_gender = st.selectbox("Gender*", ["Male", "Female", "Other"])
                
                with col2:
                    patient_contact = st.text_input("Contact Number*")
                    patient_email = st.text_input("Email Address")
                    assigned_doctor = st.text_input("Assigned Doctor*")
                
                selected_package = st.selectbox("Select Health Package*", list(package_options.keys()))
                package_id = package_options[selected_package]
                
                preferred_date = st.date_input("Preferred Date*", datetime.date.today() + timedelta(days=1))
                preferred_time = st.time_input("Preferred Time*", datetime.time(9, 0))
                
                # Show package details
                cursor.execute('SELECT package_description, tests_included FROM health_packages WHERE package_id = ?', (package_id,))
                pkg_details = cursor.fetchone()
                
                if pkg_details:
                    st.info(f"**Package Includes:** {pkg_details[0]}")
                    tests = eval(pkg_details[1]) if pkg_details[1] else []
                    st.write("**Tests:** " + ", ".join(tests))
                
                if st.form_submit_button("Confirm Booking", type="primary"):
                    if patient_name and patient_contact and assigned_doctor:
                        # Calculate total amount
                        cursor.execute('SELECT price FROM health_packages WHERE package_id = ?', (package_id,))
                        package_price = cursor.fetchone()[0]
                        
                        cursor.execute('''
                            INSERT INTO package_bookings 
                            (patient_name, patient_age, patient_gender, patient_contact, patient_email,
                             package_id, booking_date, preferred_date, preferred_time, total_amount, assigned_doctor)
                            VALUES (?, ?, ?, ?, ?, ?, date('now'), ?, ?, ?, ?)
                        ''', (patient_name, patient_age, patient_gender, patient_contact, patient_email,
                              package_id, preferred_date, preferred_time, package_price, assigned_doctor))
                        
                        conn.commit()
                        st.success("✅ Health check-up booked successfully!")
                        st.balloons()
                    else:
                        st.error("❌ Please fill in all required fields")
        else:
            st.info("No active health packages available.")
    
    with tab2:
        st.subheader("Manage Bookings")
        
        cursor.execute('''
            SELECT pb.booking_id, pb.patient_name, hp.package_name, pb.preferred_date, 
                   pb.status, pb.payment_status, pb.total_amount
            FROM package_bookings pb
            JOIN health_packages hp ON pb.package_id = hp.package_id
            ORDER BY pb.preferred_date
        ''')
        all_bookings = cursor.fetchall()
        
        if all_bookings:
            for bid, patient, package, date, status, payment, amount in all_bookings:
                col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
                
                with col1:
                    st.write(f"**{patient}**")
                    st.write(f"{package}")
                
                with col2:
                    st.write(f"**Date:** {date}")
                    st.write(f"**Amount:** ₹{amount}")
                
                with col3:
                    st.write(f"**Status:** {status}")
                    st.write(f"**Payment:** {payment}")
                
                with col4:
                    new_status = st.selectbox("Update Status", 
                        ["Scheduled", "In Progress", "Completed", "Cancelled"],
                        index=["Scheduled", "In Progress", "Completed", "Cancelled"].index(status) 
                        if status in ["Scheduled", "In Progress", "Completed", "Cancelled"] else 0,
                        key=f"status_{bid}")
                    
                    if st.button("Update", key=f"update_{bid}"):
                        cursor.execute('UPDATE package_bookings SET status = ? WHERE booking_id = ?', (new_status, bid))
                        conn.commit()
                        st.success("Status updated!")
                        st.rerun()
                
                st.markdown("---")

def show_test_tracking(cursor, conn):
    st.header("🔬 Test Results Tracking")
    
    # Get bookings that are in progress or completed
    cursor.execute('''
        SELECT pb.booking_id, pb.patient_name, hp.package_name
        FROM package_bookings pb
        JOIN health_packages hp ON pb.package_id = hp.package_id
        WHERE pb.status IN ('In Progress', 'Completed')
        ORDER BY pb.preferred_date
    ''')
    active_bookings = cursor.fetchall()
    
    if active_bookings:
        selected_booking = st.selectbox("Select Booking", 
            [f"{patient} - {package} (ID: {bid})" for bid, patient, package in active_bookings])
        
        booking_id = int(selected_booking.split("ID: ")[1].split(")")[0])
        
        # Get package tests
        cursor.execute('''
            SELECT hp.tests_included 
            FROM package_bookings pb
            JOIN health_packages hp ON pb.package_id = hp.package_id
            WHERE pb.booking_id = ?
        ''', (booking_id,))
        package_tests = cursor.fetchone()
        
        if package_tests:
            tests_list = eval(package_tests[0]) if package_tests[0] else []
            
            st.subheader("Test Results")
            for test in tests_list:
                with st.expander(f"🧪 {test}"):
                    # Check if result already exists
                    cursor.execute('SELECT * FROM test_results WHERE booking_id = ? AND test_name = ?', (booking_id, test))
                    existing_result = cursor.fetchone()
                    
                    with st.form(f"test_result_{test}_{booking_id}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            result_value = st.text_input("Result Value*", 
                                value=existing_result[3] if existing_result else "")
                            normal_range = st.text_input("Normal Range*",
                                value=existing_result[4] if existing_result else "")
                            units = st.text_input("Units",
                                value=existing_result[5] if existing_result else "")
                        
                        with col2:
                            status = st.selectbox("Status", 
                                ["Pending", "Completed", "Abnormal"],
                                index=["Pending", "Completed", "Abnormal"].index(existing_result[6]) 
                                if existing_result and existing_result[6] in ["Pending", "Completed", "Abnormal"] else 0)
                            lab_technician = st.text_input("Lab Technician",
                                value=existing_result[8] if existing_result else "")
                        
                        notes = st.text_area("Notes", 
                            value=existing_result[10] if existing_result else "")
                        
                        if st.form_submit_button("Save Result", type="primary"):
                            if result_value and normal_range:
                                if existing_result:
                                    cursor.execute('''
                                        UPDATE test_results 
                                        SET result_value = ?, normal_range = ?, units = ?, status = ?, 
                                            lab_technician = ?, notes = ?, result_date = date('now')
                                        WHERE booking_id = ? AND test_name = ?
                                    ''', (result_value, normal_range, units, status, lab_technician, notes, booking_id, test))
                                else:
                                    cursor.execute('''
                                        INSERT INTO test_results 
                                        (booking_id, test_name, result_value, normal_range, units, status, lab_technician, notes, result_date)
                                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, date('now'))
                                    ''', (booking_id, test, result_value, normal_range, units, status, lab_technician, notes))
                                
                                conn.commit()
                                st.success(f"✅ {test} result saved!")
                            else:
                                st.error("Please fill in required fields")
    else:
        st.info("No active bookings for test tracking.")

def show_clinical_findings(cursor, conn):
    st.header("📋 Clinical Findings & Risk Assessment")
    
    # Get completed bookings
    cursor.execute('''
        SELECT pb.booking_id, pb.patient_name, hp.package_name
        FROM package_bookings pb
        JOIN health_packages hp ON pb.package_id = hp.package_id
        WHERE pb.status = 'Completed'
        ORDER BY pb.preferred_date DESC
    ''')
    completed_bookings = cursor.fetchall()
    
    if completed_bookings:
        selected_booking = st.selectbox("Select Completed Booking", 
            [f"{patient} - {package} (ID: {bid})" for bid, patient, package in completed_bookings])
        
        booking_id = int(selected_booking.split("ID: ")[1].split(")")[0])
        
        # Check for existing clinical findings
        cursor.execute('SELECT * FROM clinical_findings WHERE booking_id = ?', (booking_id,))
        existing_findings = cursor.fetchone()
        
        with st.form("clinical_findings_form"):
            st.subheader("Clinical Examination")
            
            col1, col2 = st.columns(2)
            
            with col1:
                doctor_name = st.text_input("Examining Doctor*",
                    value=existing_findings[2] if existing_findings else "")
                blood_pressure = st.text_input("Blood Pressure*",
                    value=existing_findings[4] if existing_findings else "120/80")
                heart_rate = st.number_input("Heart Rate (bpm)*", 
                    value=existing_findings[5] if existing_findings else 72)
            
            with col2:
                examination_date = st.date_input("Examination Date*",
                    value=datetime.date.today() if not existing_findings else 
                    datetime.datetime.strptime(existing_findings[3], '%Y-%m-%d').date())
                respiratory_rate = st.number_input("Respiratory Rate*",
                    value=existing_findings[6] if existing_findings else 16)
                temperature = st.number_input("Temperature (°C)*",
                    value=float(existing_findings[7]) if existing_findings else 37.0)
                bmi = st.number_input("BMI", 
                    value=float(existing_findings[8]) if existing_findings else 22.5)
            
            clinical_notes = st.text_area("Clinical Notes & Observations*",
                value=existing_findings[9] if existing_findings else "",
                placeholder="Document clinical findings, observations, and patient history...")
            
            risk_assessment = st.selectbox("Overall Risk Assessment*",
                ["Low Risk", "Moderate Risk", "High Risk", "Critical"],
                index=0 if not existing_findings else 
                ["Low Risk", "Moderate Risk", "High Risk", "Critical"].index(existing_findings[10])
                if existing_findings[10] in ["Low Risk", "Moderate Risk", "High Risk", "Critical"] else 0)
            
            if st.form_submit_button("💾 Save Clinical Findings", type="primary"):
                if doctor_name and clinical_notes:
                    if existing_findings:
                        cursor.execute('''
                            UPDATE clinical_findings 
                            SET doctor_name = ?, examination_date = ?, blood_pressure = ?, heart_rate = ?,
                                respiratory_rate = ?, temperature = ?, bmi = ?, clinical_notes = ?, risk_assessment = ?
                            WHERE booking_id = ?
                        ''', (doctor_name, examination_date, blood_pressure, heart_rate, 
                              respiratory_rate, temperature, bmi, clinical_notes, risk_assessment, booking_id))
                    else:
                        cursor.execute('''
                            INSERT INTO clinical_findings 
                            (booking_id, doctor_name, examination_date, blood_pressure, heart_rate,
                             respiratory_rate, temperature, bmi, clinical_notes, risk_assessment)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (booking_id, doctor_name, examination_date, blood_pressure, heart_rate,
                              respiratory_rate, temperature, bmi, clinical_notes, risk_assessment))
                    
                    conn.commit()
                    st.success("✅ Clinical findings saved successfully!")
                else:
                    st.error("❌ Please fill in all required fields")
    else:
        st.info("No completed bookings available for clinical findings.")

def show_report_generation(cursor, conn):
    st.header("📄 Consolidated Report Generation")
    
    # Get bookings with completed tests and clinical findings
    cursor.execute('''
        SELECT DISTINCT pb.booking_id, pb.patient_name, hp.package_name
        FROM package_bookings pb
        JOIN health_packages hp ON pb.package_id = hp.package_id
        WHERE pb.status = 'Completed'
        AND EXISTS (SELECT 1 FROM test_results tr WHERE tr.booking_id = pb.booking_id)
        AND EXISTS (SELECT 1 FROM clinical_findings cf WHERE cf.booking_id = pb.booking_id)
    ''')
    report_ready_bookings = cursor.fetchall()
    
    if report_ready_bookings:
        selected_booking = st.selectbox("Select Booking for Report", 
            [f"{patient} - {package} (ID: {bid})" for bid, patient, package in report_ready_bookings])
        
        booking_id = int(selected_booking.split("ID: ")[1].split(")")[0])
        
        # Check if report already exists
        cursor.execute('SELECT * FROM final_reports WHERE booking_id = ?', (booking_id,))
        existing_report = cursor.fetchone()
        
        # Get patient and test data for preview
        cursor.execute('''
            SELECT pb.patient_name, pb.patient_age, pb.patient_gender, hp.package_name,
                   cf.risk_assessment, cf.clinical_notes
            FROM package_bookings pb
            JOIN health_packages hp ON pb.package_id = hp.package_id
            JOIN clinical_findings cf ON pb.booking_id = cf.booking_id
            WHERE pb.booking_id = ?
        ''', (booking_id,))
        patient_data = cursor.fetchone()
        
        cursor.execute('SELECT test_name, result_value, normal_range, units, status FROM test_results WHERE booking_id = ?', (booking_id,))
        test_results = cursor.fetchall()
        
        # Report Preview
        st.subheader("Report Preview")
        
        if patient_data:
            patient_name, age, gender, package, risk, clinical_notes = patient_data
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"**Patient:** {patient_name}")
                st.write(f"**Age:** {age} years")
                st.write(f"**Gender:** {gender}")
            with col2:
                st.write(f"**Package:** {package}")
                st.write(f"**Risk Level:** {risk}")
                st.write(f"**Report Date:** {datetime.date.today()}")
            with col3:
                st.write("**Overall Health Status:**")
                status_emoji = "✅ Good" if risk == "Low Risk" else "⚠️ Needs Attention" if risk == "Moderate Risk" else "🚨 Requires Care"
                st.write(status_emoji)
        
        # Test Results Summary
        st.subheader("Test Results Summary")
        if test_results:
            result_data = []
            for test, value, normal, units, status in test_results:
                result_data.append({
                    'Test': test,
                    'Result': value,
                    'Normal Range': normal,
                    'Units': units,
                    'Status': status
                })
            st.dataframe(pd.DataFrame(result_data), use_container_width=True)
        
        # Generate Report
        st.subheader("Generate Final Report")
        
        with st.form("final_report_form"):
            overall_status = st.selectbox("Overall Health Status*",
                ["Excellent", "Good", "Fair", "Poor", "Critical"])
            
            recommendations = st.text_area("Recommendations & Follow-up Plan*",
                value=existing_report[5] if existing_report else "",
                placeholder="Provide detailed recommendations, lifestyle advice, medication instructions...")
            
            follow_up_required = st.checkbox("Follow-up Required", 
                value=existing_report[6] if existing_report else False)
            
            follow_up_date = st.date_input("Recommended Follow-up Date",
                value=datetime.date.today() + timedelta(days=30) if not existing_report or not existing_report[7] else
                datetime.datetime.strptime(existing_report[7], '%Y-%m-%d').date())
            
            doctor_signature = st.text_input("Doctor's Signature*",
                value=existing_report[8] if existing_report else "")
            
            if st.form_submit_button("📄 Generate & Deliver Report", type="primary"):
                if recommendations and doctor_signature:
                    if existing_report:
                        cursor.execute('''
                            UPDATE final_reports 
                            SET overall_health_status = ?, recommendations = ?, follow_up_required = ?,
                                follow_up_date = ?, doctor_signature = ?, is_delivered = TRUE, delivery_date = date('now')
                            WHERE booking_id = ?
                        ''', (overall_status, recommendations, follow_up_required, follow_up_date, doctor_signature, booking_id))
                    else:
                        cursor.execute('''
                            INSERT INTO final_reports 
                            (booking_id, generated_date, overall_health_status, risk_level, recommendations,
                             follow_up_required, follow_up_date, doctor_signature, is_delivered, delivery_date)
                            VALUES (?, date('now'), ?, ?, ?, ?, ?, ?, TRUE, date('now'))
                        ''', (booking_id, overall_status, risk, recommendations, follow_up_required, follow_up_date, doctor_signature))
                    
                    conn.commit()
                    st.success("🎉 Health report generated and delivered successfully!")
                    st.balloons()
                    
                    # Show delivery confirmation
                    st.info(f"📧 Report delivered to patient on {datetime.date.today()}")
                else:
                    st.error("❌ Please fill in all required fields")
    else:
        st.info("No bookings ready for report generation. Complete tests and clinical findings first.")

def show_analytics(cursor):
    st.header("📈 Health Check-up Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Package Popularity")
        
        cursor.execute('''
            SELECT hp.package_name, COUNT(pb.booking_id) as booking_count
            FROM health_packages hp
            LEFT JOIN package_bookings pb ON hp.package_id = pb.package_id
            GROUP BY hp.package_name
            ORDER BY booking_count DESC
        ''')
        package_stats = cursor.fetchall()
        
        if package_stats:
            package_data = []
            for package, count in package_stats:
                package_data.append({
                    'Package': package,
                    'Bookings': count
                })
            st.dataframe(pd.DataFrame(package_data), use_container_width=True)
    
    with col2:
        st.subheader("Risk Assessment Distribution")
        
        cursor.execute('''
            SELECT cf.risk_assessment, COUNT(*) as count
            FROM clinical_findings cf
            GROUP BY cf.risk_assessment
        ''')
        risk_stats = cursor.fetchall()
        
        if risk_stats:
            risk_data = []
            for risk, count in risk_stats:
                risk_data.append({
                    'Risk Level': risk,
                    'Count': count
                })
            st.dataframe(pd.DataFrame(risk_data), use_container_width=True)
    
    # Monthly trends
    st.subheader("Monthly Check-up Trends")
    
    cursor.execute('''
        SELECT strftime('%Y-%m', preferred_date) as month, COUNT(*) as bookings
        FROM package_bookings
        GROUP BY strftime('%Y-%m', preferred_date)
        ORDER BY month
    ''')
    monthly_trends = cursor.fetchall()
    
    if monthly_trends:
        trend_data = []
        for month, bookings in monthly_trends:
            trend_data.append({
                'Month': month,
                'Bookings': bookings
            })
        st.line_chart(pd.DataFrame(trend_data).set_index('Month'))

if __name__ == "__main__":
    main()