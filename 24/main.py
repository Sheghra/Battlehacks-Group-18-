import streamlit as st
import pandas as pd
import sqlite3
import os
import random
import string
import datetime

# Set page config
st.set_page_config(page_title="Ward Management System", layout="wide")


# Initialize database - SIMPLIFIED VERSION
def init_database():
    conn = sqlite3.connect('24/data/ward_system.db', check_same_thread=False)
    cursor = conn.cursor()
    
    # Simple tables without complex relationships
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS wards (
        ward_id INTEGER PRIMARY KEY,
        ward_name TEXT,
        total_beds INTEGER,
        available_beds INTEGER
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS patients (
        patient_id INTEGER PRIMARY KEY,
        patient_name TEXT,
        age INTEGER,
        gender TEXT,
        ward_id INTEGER,
        bed_number TEXT,
        condition TEXT,
        status TEXT DEFAULT 'Admitted'
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS nursing_tasks (
        task_id INTEGER PRIMARY KEY,
        patient_name TEXT,
        task_description TEXT,
        assigned_nurse TEXT,
        status TEXT DEFAULT 'Pending'
    )
    ''')
    
    # Add sample data
    cursor.execute('SELECT COUNT(*) FROM wards')
    if cursor.fetchone()[0] == 0:
        # Add sample wards
        wards = [
            (1, 'Ward A - General Medicine', 20, 18),
            (2, 'Ward B - Surgical', 15, 12),
            (3, 'Ward C - ICU', 10, 8),
            (4, 'Ward D - Pediatrics', 12, 10)
        ]
        for ward in wards:
            cursor.execute('INSERT INTO wards VALUES (?, ?, ?, ?)', ward)
        
        # Add sample patients
        patients = [
            (1, 'John Smith', 65, 'Male', 1, 'Bed-01', 'Pneumonia', 'Admitted'),
            (2, 'Maria Garcia', 45, 'Female', 2, 'Bed-05', 'Appendectomy', 'Admitted'),
            (3, 'David Chen', 72, 'Male', 3, 'Bed-ICU1', 'Cardiac Monitoring', 'Admitted'),
            (4, 'Sarah Johnson', 8, 'Female', 4, 'Bed-P01', 'Asthma', 'Admitted')
        ]
        for patient in patients:
            cursor.execute('INSERT INTO patients VALUES (?, ?, ?, ?, ?, ?, ?, ?)', patient)
        
        # Add sample tasks
        tasks = [
            (1, 'John Smith', 'Administer morning medication', 'Nurse Patel', 'Pending'),
            (2, 'Maria Garcia', 'Change surgical dressing', 'Nurse Kumar', 'Pending'),
            (3, 'David Chen', 'Monitor vital signs hourly', 'Nurse Sharma', 'Pending'),
            (4, 'Sarah Johnson', 'Assist with breathing exercises', 'Nurse Reddy', 'Pending')
        ]
        for task in tasks:
            cursor.execute('INSERT INTO nursing_tasks VALUES (?, ?, ?, ?, ?)', task)
        
        conn.commit()
    
    return conn, cursor

def main():
    st.title("🏥 Ward Management System")
    st.markdown("### Centralized Patient Care Management")
    
    # Initialize database
    conn, cursor = init_database()
    
    # Simple navigation
    menu = st.sidebar.selectbox("Navigation", [
        "🏥 Dashboard",
        "👤 Patient Management", 
        "💊 Nursing Tasks",
        "📦 Inventory"
    ])
    
    if menu == "🏥 Dashboard":
        show_dashboard(cursor)
    elif menu == "👤 Patient Management":
        show_patient_management(cursor, conn)
    elif menu == "💊 Nursing Tasks":
        show_nursing_tasks(cursor, conn)
    elif menu == "📦 Inventory":
        show_inventory(cursor, conn)
    
    conn.close()

def show_dashboard(cursor):
    st.header("🏥 Ward Dashboard")
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    
    cursor.execute('SELECT COUNT(*) FROM patients WHERE status = "Admitted"')
    total_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT SUM(available_beds) FROM wards')
    available_beds = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM nursing_tasks WHERE status = "Pending"')
    pending_tasks = cursor.fetchone()[0]
    
    with col1:
        st.metric("Total Patients", total_patients)
    with col2:
        st.metric("Available Beds", available_beds)
    with col3:
        st.metric("Pending Tasks", pending_tasks)
    with col4:
        st.metric("Wards", 4)
    
    # Current patients
    st.subheader("Current Patients")
    cursor.execute('''
        SELECT p.patient_name, p.age, p.gender, w.ward_name, p.bed_number, p.condition 
        FROM patients p
        JOIN wards w ON p.ward_id = w.ward_id
        WHERE p.status = "Admitted"
    ''')
    patients = cursor.fetchall()
    
    if patients:
        patient_data = []
        for name, age, gender, ward, bed, condition in patients:
            patient_data.append({
                'Patient': name,
                'Age': age,
                'Gender': gender,
                'Ward': ward,
                'Bed': bed,
                'Condition': condition
            })
        
        df = pd.DataFrame(patient_data)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No patients currently admitted.")

def show_patient_management(cursor, conn):
    st.header("👤 Patient Management")
    
    tab1, tab2 = st.tabs(["Admit Patient", "Patient List"])
    
    with tab1:
        st.subheader("Admit New Patient")
        
        with st.form("admit_patient"):
            col1, col2 = st.columns(2)
            
            with col1:
                patient_name = st.text_input("Patient Name")
                age = st.number_input("Age", min_value=0, max_value=120)
                gender = st.selectbox("Gender", ["Male", "Female", "Other"])
                condition = st.text_input("Medical Condition")
            
            with col2:
                # Get available wards
                cursor.execute('SELECT ward_id, ward_name, available_beds FROM wards WHERE available_beds > 0')
                wards = cursor.fetchall()
                
                if wards:
                    ward_options = [f"{name} ({beds} beds available)" for _, name, beds in wards]
                    ward_ids = [wid for wid, _, _ in wards]
                    
                    selected_ward = st.selectbox("Select Ward", ward_options)
                    ward_id = ward_ids[ward_options.index(selected_ward)]
                    
                    bed_number = st.text_input("Bed Number", placeholder="e.g., Bed-15")
                else:
                    st.error("No available beds in any ward!")
                    ward_id = None
            
            if st.form_submit_button("Admit Patient"):
                if patient_name and age and condition and ward_id and bed_number:
                    try:
                        # Get next patient ID
                        cursor.execute('SELECT MAX(patient_id) FROM patients')
                        max_id = cursor.fetchone()[0]
                        new_id = (max_id or 0) + 1
                        
                        # Admit patient
                        cursor.execute('''
                            INSERT INTO patients (patient_id, patient_name, age, gender, ward_id, bed_number, condition)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (new_id, patient_name, age, gender, ward_id, bed_number, condition))
                        
                        # Update available beds
                        cursor.execute('UPDATE wards SET available_beds = available_beds - 1 WHERE ward_id = ?', (ward_id,))
                        
                        conn.commit()
                        st.success(f"✅ Patient {patient_name} admitted successfully!")
                        
                    except Exception as e:
                        st.error(f"Error: {e}")
                else:
                    st.error("Please fill in all fields")
    
    with tab2:
        st.subheader("All Patients")
        cursor.execute('''
            SELECT p.patient_name, p.age, p.gender, w.ward_name, p.bed_number, p.condition, p.status
            FROM patients p
            JOIN wards w ON p.ward_id = w.ward_id
        ''')
        all_patients = cursor.fetchall()
        
        if all_patients:
            patient_data = []
            for name, age, gender, ward, bed, condition, status in all_patients:
                patient_data.append({
                    'Patient': name,
                    'Age': age,
                    'Gender': gender,
                    'Ward': ward,
                    'Bed': bed,
                    'Condition': condition,
                    'Status': status
                })
            
            df = pd.DataFrame(patient_data)
            st.dataframe(df, use_container_width=True)

def show_nursing_tasks(cursor, conn):
    st.header("💊 Nursing Tasks")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Add New Task")
        
        cursor.execute('SELECT patient_name FROM patients WHERE status = "Admitted"')
        patients = [row[0] for row in cursor.fetchall()]
        
        with st.form("add_task"):
            patient_name = st.selectbox("Select Patient", patients)
            task_description = st.text_area("Task Description")
            assigned_nurse = st.text_input("Assigned Nurse")
            
            if st.form_submit_button("Add Task"):
                if patient_name and task_description and assigned_nurse:
                    cursor.execute('SELECT MAX(task_id) FROM nursing_tasks')
                    max_id = cursor.fetchone()[0]
                    new_id = (max_id or 0) + 1
                    
                    cursor.execute('''
                        INSERT INTO nursing_tasks (task_id, patient_name, task_description, assigned_nurse)
                        VALUES (?, ?, ?, ?)
                    ''', (new_id, patient_name, task_description, assigned_nurse))
                    
                    conn.commit()
                    st.success("✅ Task added successfully!")
    
    with col2:
        st.subheader("Pending Tasks")
        
        cursor.execute('SELECT task_id, patient_name, task_description, assigned_nurse FROM nursing_tasks WHERE status = "Pending"')
        tasks = cursor.fetchall()
        
        if tasks:
            for task_id, patient, description, nurse in tasks:
                with st.expander(f"📋 {patient}: {description}"):
                    st.write(f"**Assigned to:** {nurse}")
                    if st.button("Mark Complete", key=f"complete_{task_id}"):
                        cursor.execute('UPDATE nursing_tasks SET status = "Completed" WHERE task_id = ?', (task_id,))
                        conn.commit()
                        st.success("Task completed!")
                        st.rerun()
        else:
            st.info("No pending tasks")

def show_inventory(cursor, conn):
    st.header("📦 Ward Inventory")
    
    # Simple inventory management
    st.subheader("Inventory Items")
    
    # Sample inventory data
    inventory_data = {
        'Item': ['Syringes', 'IV Fluids', 'Bandages', 'Gloves', 'Medications'],
        'Current Stock': [150, 80, 75, 200, 45],
        'Minimum Stock': [50, 30, 40, 100, 20],
        'Status': ['Adequate', 'Adequate', 'Adequate', 'Adequate', 'Adequate']
    }
    
    df = pd.DataFrame(inventory_data)
    
    # Check for low stock
    for i in range(len(df)):
        if df.loc[i, 'Current Stock'] < df.loc[i, 'Minimum Stock']:
            df.loc[i, 'Status'] = 'LOW STOCK'
    
    st.dataframe(df, use_container_width=True)
    
    # Low stock alerts
    low_stock_items = df[df['Status'] == 'LOW STOCK']
    if not low_stock_items.empty:
        st.warning("🚨 Low Stock Alert!")
        st.dataframe(low_stock_items, use_container_width=True)

if __name__ == "__main__":
    main()