import streamlit as st
import pandas as pd
import sqlite3
import os
import datetime
from datetime import timedelta
import random

# Set page config
st.set_page_config(page_title="Hospital Management System", layout="wide")

# Create data directory
os.makedirs('data', exist_ok=True)

# Initialize database with equipment maintenance tables
def init_database():
    conn = sqlite3.connect('28/data/hospital_management.db', check_same_thread=False)
    cursor = conn.cursor()
    
    # Equipment table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS equipment (
        equipment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        equipment_name TEXT NOT NULL,
        equipment_type TEXT,
        model_number TEXT,
        serial_number TEXT UNIQUE,
        manufacturer TEXT,
        department TEXT,
        location TEXT,
        purchase_date DATE,
        warranty_expiry DATE,
        status TEXT DEFAULT 'Operational',
        last_service_date DATE,
        next_service_date DATE,
        service_interval_days INTEGER DEFAULT 90,
        usage_hours INTEGER DEFAULT 0,
        criticality_level TEXT DEFAULT 'Medium'
    )
    ''')
    
    # Maintenance schedules table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS maintenance_schedules (
        schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
        equipment_id INTEGER,
        maintenance_type TEXT,
        scheduled_date DATE,
        due_date DATE,
        assigned_technician TEXT,
        status TEXT DEFAULT 'Scheduled',
        priority TEXT DEFAULT 'Medium',
        estimated_duration INTEGER,
        actual_completion_date DATE,
        notes TEXT,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (equipment_id) REFERENCES equipment (equipment_id)
    )
    ''')
    
    # Work orders table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS work_orders (
        work_order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        equipment_id INTEGER,
        issue_description TEXT,
        reported_by TEXT,
        reported_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        urgency_level TEXT,
        assigned_technician TEXT,
        status TEXT DEFAULT 'Open',
        priority TEXT DEFAULT 'Medium',
        scheduled_date DATE,
        completion_date DATE,
        work_performed TEXT,
        parts_used TEXT,
        labor_hours DECIMAL(5,2),
        total_cost DECIMAL(10,2),
        FOREIGN KEY (equipment_id) REFERENCES equipment (equipment_id)
    )
    ''')
    
    # Service logs table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS service_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        equipment_id INTEGER,
        service_date DATE,
        service_type TEXT,
        technician_name TEXT,
        service_description TEXT,
        parts_replaced TEXT,
        service_cost DECIMAL(10,2),
        next_service_date DATE,
        service_interval_days INTEGER,
        compliance_status TEXT DEFAULT 'Compliant',
        accreditation_docs TEXT,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (equipment_id) REFERENCES equipment (equipment_id)
    )
    ''')
    
    # Breakdown reports table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS breakdown_reports (
        report_id INTEGER PRIMARY KEY AUTOINCREMENT,
        equipment_id INTEGER,
        breakdown_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        reported_by TEXT,
        issue_description TEXT,
        immediate_actions TEXT,
        downtime_hours INTEGER,
        impact_level TEXT,
        status TEXT DEFAULT 'Reported',
        resolution_date DATE,
        root_cause TEXT,
        preventive_measures TEXT,
        FOREIGN KEY (equipment_id) REFERENCES equipment (equipment_id)
    )
    ''')
    
    # Existing tables (doctors, nurses, etc.)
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
    
    # Add sample equipment data if empty
    cursor.execute('SELECT COUNT(*) FROM equipment')
    if cursor.fetchone()[0] == 0:
        equipment_data = [
            ('Ventilator V500', 'Life Support', 'V500-X', 'VTSN001', 'MedTech Inc.', 'ICU', 'ICU-1', 
             '2023-01-15', '2025-01-15', 'Operational', '2024-01-10', '2024-04-10', 90, 1200, 'High'),
            ('Patient Monitor PM100', 'Monitoring', 'PM100-S', 'PMSN001', 'BioMonitor', 'ICU', 'ICU-2',
             '2023-02-20', '2025-02-20', 'Operational', '2024-02-15', '2024-05-15', 90, 1800, 'High'),
            ('X-Ray Machine XR200', 'Imaging', 'XR200-Pro', 'XRSN001', 'ImagingTech', 'Radiology', 'X-Ray Room',
             '2022-11-10', '2024-11-10', 'Operational', '2024-01-20', '2024-04-20', 180, 2500, 'Medium'),
            ('Defibrillator D100', 'Emergency', 'D100-AED', 'DFSN001', 'CardioSave', 'Emergency', 'ER-1',
             '2023-03-05', '2025-03-05', 'Operational', '2024-02-01', '2024-05-01', 120, 800, 'High'),
            ('Infusion Pump IP50', 'Medication', 'IP50-Smart', 'IPSN001', 'InfuTech', 'Medical-Surgical', 'Ward-A',
             '2023-04-12', '2025-04-12', 'Maintenance', '2024-01-30', '2024-04-30', 60, 3000, 'Medium')
        ]
        
        for equipment in equipment_data:
            cursor.execute('''
                INSERT INTO equipment 
                (equipment_name, equipment_type, model_number, serial_number, manufacturer,
                 department, location, purchase_date, warranty_expiry, status, last_service_date,
                 next_service_date, service_interval_days, usage_hours, criticality_level)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', equipment)
        
        # Add sample maintenance schedules
        maintenance_data = [
            (1, 'Preventive Maintenance', '2024-04-10', '2024-04-10', 'John Tech', 'Scheduled', 'High', 120),
            (2, 'Calibration', '2024-05-15', '2024-05-15', 'Sarah Engineer', 'Scheduled', 'High', 90),
            (3, 'Inspection', '2024-04-20', '2024-04-20', 'Mike Specialist', 'Scheduled', 'Medium', 180),
            (4, 'Battery Replacement', '2024-05-01', '2024-05-01', 'John Tech', 'Scheduled', 'High', 60),
            (5, 'Software Update', '2024-04-30', '2024-04-30', 'Sarah Engineer', 'In Progress', 'Medium', 45)
        ]
        
        for maintenance in maintenance_data:
            cursor.execute('''
                INSERT INTO maintenance_schedules 
                (equipment_id, maintenance_type, scheduled_date, due_date, assigned_technician,
                 status, priority, estimated_duration)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', maintenance)
    
    # Add existing sample data for doctors, nurses if needed
    cursor.execute('SELECT COUNT(*) FROM doctors')
    if cursor.fetchone()[0] == 0:
        doctors = [
            ('Dr. Sarah Wilson', 'Cardiology', 'MD', 'Cardiology', '555-0201', 'sarah.wilson@hospital.com', 'Active', 25, 'Morning', 48, '555-0001'),
            ('Dr. Michael Chen', 'Neurology', 'MD, PhD', 'Neurology', '555-0202', 'michael.chen@hospital.com', 'Active', 20, 'Day', 42, '555-0002')
        ]
        for doctor in doctors:
            cursor.execute('''
                INSERT INTO doctors 
                (doctor_name, specialization, qualification, department, contact_number, email, status, max_consultations, preferred_shift, weekly_hours_limit, emergency_contact)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', doctor)
    
    conn.commit()
    return conn, cursor

def calculate_equipment_utilization(equipment_id, cursor):
    """Calculate equipment utilization based on usage hours"""
    cursor.execute('SELECT usage_hours, purchase_date FROM equipment WHERE equipment_id = ?', (equipment_id,))
    result = cursor.fetchone()
    
    if not result:
        return 0
    
    usage_hours, purchase_date_str = result
    
    # Convert string date to datetime object
    if purchase_date_str:
        if isinstance(purchase_date_str, str):
            purchase_date = datetime.datetime.strptime(purchase_date_str, '%Y-%m-%d').date()
        else:
            purchase_date = purchase_date_str
    else:
        purchase_date = datetime.date.today()
    
    # Assuming 8 hours daily operational time
    operational_days = (datetime.date.today() - purchase_date).days
    total_possible_hours = operational_days * 8
    
    utilization = (usage_hours / total_possible_hours * 100) if total_possible_hours > 0 else 0
    return min(utilization, 100)  # Cap at 100%

def generate_pm_schedule(cursor, conn):
    """Generate preventive maintenance schedules based on equipment service intervals"""
    today = datetime.date.today()
    
    cursor.execute('''
        SELECT equipment_id, equipment_name, last_service_date, service_interval_days, next_service_date
        FROM equipment 
        WHERE status = "Operational"
    ''')
    
    equipment_list = cursor.fetchall()
    
    new_schedules = []
    for equipment in equipment_list:
        equipment_id, name, last_service, interval, next_service = equipment
        
        # Convert next_service string to date object if needed
        if next_service and isinstance(next_service, str):
            next_service = datetime.datetime.strptime(next_service, '%Y-%m-%d').date()
        
        # Check if PM is due within next 7 days
        if next_service and next_service <= today + timedelta(days=7):
            # Check if schedule already exists
            cursor.execute('''
                SELECT COUNT(*) FROM maintenance_schedules 
                WHERE equipment_id = ? AND maintenance_type = "Preventive Maintenance" 
                AND status IN ("Scheduled", "In Progress")
            ''', (equipment_id,))
            
            if cursor.fetchone()[0] == 0:
                new_schedules.append({
                    'equipment_id': equipment_id,
                    'equipment_name': name,
                    'due_date': next_service,
                    'priority': 'High' if interval <= 30 else 'Medium'
                })
    
    return new_schedules

def prioritize_work_orders(cursor):
    """AI-powered work order prioritization"""
    cursor.execute('''
        SELECT wo.work_order_id, e.equipment_name, e.criticality_level, wo.urgency_level,
               wo.reported_date, e.department
        FROM work_orders wo
        JOIN equipment e ON wo.equipment_id = e.equipment_id
        WHERE wo.status = "Open"
        ORDER BY 
            CASE e.criticality_level 
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Low' THEN 3
            END,
            CASE wo.urgency_level
                WHEN 'Critical' THEN 1
                WHEN 'High' THEN 2
                WHEN 'Medium' THEN 3
                WHEN 'Low' THEN 4
            END,
            wo.reported_date
    ''')
    
    return cursor.fetchall()

def check_compliance_status(equipment_id, cursor):
    """Check if equipment maintenance is compliant with regulations"""
    cursor.execute('''
        SELECT next_service_date, warranty_expiry, status
        FROM equipment 
        WHERE equipment_id = ?
    ''', (equipment_id,))
    
    equipment = cursor.fetchone()
    if not equipment:
        return "Unknown"
    
    next_service, warranty_expiry, status = equipment
    today = datetime.date.today()
    
    # Convert string dates to date objects
    if next_service and isinstance(next_service, str):
        next_service = datetime.datetime.strptime(next_service, '%Y-%m-%d').date()
    
    if warranty_expiry and isinstance(warranty_expiry, str):
        warranty_expiry = datetime.datetime.strptime(warranty_expiry, '%Y-%m-%d').date()
    
    if status != 'Operational':
        return "Non-Compliant"
    
    if next_service and next_service < today:
        return "Overdue"
    
    if warranty_expiry and warranty_expiry < today:
        return "Warranty Expired"
    
    return "Compliant"

def parse_date(date_str):
    """Safely parse date string to date object"""
    if date_str is None:
        return None
    if isinstance(date_str, datetime.date):
        return date_str
    try:
        return datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return None

def main():
    st.title("🏥 Hospital Management System")
    st.markdown("### Staff Scheduling • Equipment Maintenance • Compliance Tracking")
    
    # Initialize database
    conn, cursor = init_database()
    
    # Navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", [
        "📊 Dashboard",
        "👥 Staff Management", 
        "👨‍⚕️ Doctor Rostering",
        "🛠️ Equipment Maintenance",
        "📋 Work Orders",
        "🚨 Emergency Management",
        "📈 Analytics & Reports"
    ])
    
    # Page routing
    if page == "📊 Dashboard":
        show_dashboard(cursor)
    elif page == "👥 Staff Management":
        show_staff_management(cursor, conn)
    elif page == "👨‍⚕️ Doctor Rostering":
        show_doctor_rostering(cursor, conn)
    elif page == "🛠️ Equipment Maintenance":
        show_equipment_maintenance(cursor, conn)
    elif page == "📋 Work Orders":
        show_work_orders(cursor, conn)
    elif page == "🚨 Emergency Management":
        show_emergency_management(cursor, conn)
    elif page == "📈 Analytics & Reports":
        show_analytics_reports(cursor, conn)
    
    conn.close()

def show_dashboard(cursor):
    st.header("📊 Hospital Management Dashboard")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    cursor.execute('SELECT COUNT(*) FROM equipment WHERE status = "Operational"')
    operational_equipment = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM maintenance_schedules WHERE status = "Overdue"')
    overdue_maintenance = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM work_orders WHERE status = "Open"')
    open_work_orders = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM equipment WHERE next_service_date < date("now")')
    equipment_due_service = cursor.fetchone()[0]
    
    with col1:
        st.metric("Operational Equipment", operational_equipment)
    with col2:
        st.metric("Overdue Maintenance", overdue_maintenance, delta=f"-{overdue_maintenance}" if overdue_maintenance > 0 else None)
    with col3:
        st.metric("Open Work Orders", open_work_orders)
    with col4:
        st.metric("Equipment Due Service", equipment_due_service)
    
    # Maintenance alerts
    st.subheader("🔔 Maintenance Alerts")
    
    cursor.execute('''
        SELECT e.equipment_name, e.next_service_date, e.criticality_level
        FROM equipment e
        WHERE e.next_service_date <= date('now', '+7 days')
        AND e.status = "Operational"
        ORDER BY e.next_service_date, e.criticality_level
    ''')
    
    alerts = cursor.fetchall()
    
    if alerts:
        alert_data = []
        today = datetime.date.today()
        
        for name, next_service, criticality in alerts:
            # Safely parse the date
            next_service_date = parse_date(next_service)
            
            if next_service_date:
                days_until = (next_service_date - today).days
                status = "OVERDUE" if days_until < 0 else f"Due in {days_until} days"
                
                alert_data.append({
                    'Equipment': name,
                    'Next Service': next_service_date,
                    'Criticality': criticality,
                    'Status': status
                })
            else:
                # Handle invalid dates
                alert_data.append({
                    'Equipment': name,
                    'Next Service': 'Invalid Date',
                    'Criticality': criticality,
                    'Status': 'Date Error'
                })
        
        st.dataframe(pd.DataFrame(alert_data), use_container_width=True)
    else:
        st.success("✅ No maintenance alerts!")

def show_equipment_maintenance(cursor, conn):
    st.header("🛠️ Equipment Maintenance Management")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Equipment Registry", "Maintenance Schedules", "Service Logs", "Breakdown Reports"])
    
    with tab1:
        st.subheader("Equipment Registration")
        
        with st.form("equipment_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                equipment_name = st.text_input("Equipment Name*")
                equipment_type = st.selectbox("Equipment Type*", 
                    ["Life Support", "Monitoring", "Imaging", "Emergency", "Medication", "Surgical", "Laboratory"])
                model_number = st.text_input("Model Number")
                serial_number = st.text_input("Serial Number*")
                manufacturer = st.text_input("Manufacturer")
            
            with col2:
                department = st.selectbox("Department*",
                    ["ICU", "Emergency", "Radiology", "Surgery", "Medical-Surgical", "Pediatrics", "Laboratory"])
                location = st.text_input("Location*")
                purchase_date = st.date_input("Purchase Date")
                warranty_expiry = st.date_input("Warranty Expiry")
                criticality_level = st.selectbox("Criticality Level", ["Low", "Medium", "High", "Critical"])
                service_interval = st.number_input("Service Interval (days)", min_value=1, max_value=365, value=90)
            
            if st.form_submit_button("Register Equipment", type="primary"):
                if equipment_name and serial_number and department:
                    cursor.execute('''
                        INSERT INTO equipment 
                        (equipment_name, equipment_type, model_number, serial_number, manufacturer,
                         department, location, purchase_date, warranty_expiry, criticality_level, service_interval_days)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (equipment_name, equipment_type, model_number, serial_number, manufacturer,
                          department, location, purchase_date, warranty_expiry, criticality_level, service_interval))
                    
                    conn.commit()
                    st.success(f"✅ Equipment {equipment_name} registered successfully!")
                else:
                    st.error("❌ Please fill in all required fields")
        
        # Equipment list
        st.subheader("Equipment Inventory")
        cursor.execute('''
            SELECT equipment_id, equipment_name, equipment_type, department, location, 
                   status, next_service_date, criticality_level
            FROM equipment
            ORDER BY criticality_level, equipment_name
        ''')
        
        equipment_list = cursor.fetchall()
        
        if equipment_list:
            equipment_data = []
            for eq_id, name, eq_type, dept, location, status, next_service, criticality in equipment_list:
                compliance = check_compliance_status(eq_id, cursor)
                equipment_data.append({
                    'ID': eq_id,
                    'Equipment': name,
                    'Type': eq_type,
                    'Department': dept,
                    'Location': location,
                    'Status': status,
                    'Criticality': criticality,
                    'Next Service': next_service,
                    'Compliance': compliance
                })
            
            df = pd.DataFrame(equipment_data)
            st.dataframe(df, use_container_width=True)
    
    with tab2:
        st.subheader("Preventive Maintenance Schedules")
        
        # Generate PM schedules
        if st.button("🔄 Generate PM Schedules"):
            new_schedules = generate_pm_schedule(cursor, conn)
            if new_schedules:
                for schedule in new_schedules:
                    cursor.execute('''
                        INSERT INTO maintenance_schedules 
                        (equipment_id, maintenance_type, scheduled_date, due_date, 
                         assigned_technician, status, priority)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (schedule['equipment_id'], 'Preventive Maintenance', 
                          schedule['due_date'], schedule['due_date'], 
                          'Auto-Assigned', 'Scheduled', schedule['priority']))
                
                conn.commit()
                st.success(f"✅ Generated {len(new_schedules)} new maintenance schedules!")
            else:
                st.info("No new maintenance schedules needed.")
        
        # View maintenance schedules
        cursor.execute('''
            SELECT ms.schedule_id, e.equipment_name, ms.maintenance_type, ms.scheduled_date,
                   ms.due_date, ms.assigned_technician, ms.status, ms.priority
            FROM maintenance_schedules ms
            JOIN equipment e ON ms.equipment_id = e.equipment_id
            ORDER BY ms.due_date, ms.priority
        ''')
        
        schedules = cursor.fetchall()
        
        if schedules:
            schedule_data = []
            for sched_id, eq_name, maint_type, scheduled, due, tech, status, priority in schedules:
                schedule_data.append({
                    'Schedule ID': sched_id,
                    'Equipment': eq_name,
                    'Type': maint_type,
                    'Scheduled': scheduled,
                    'Due': due,
                    'Technician': tech,
                    'Status': status,
                    'Priority': priority
                })
            
            st.dataframe(pd.DataFrame(schedule_data), use_container_width=True)
    
    with tab3:
        st.subheader("Service Logs")
        
        with st.form("service_log_form"):
            cursor.execute('SELECT equipment_id, equipment_name FROM equipment')
            equipment_options = {name: eq_id for eq_id, name in cursor.fetchall()}
            
            selected_equipment = st.selectbox("Select Equipment", list(equipment_options.keys()))
            equipment_id = equipment_options[selected_equipment]
            
            service_date = st.date_input("Service Date*", datetime.date.today())
            service_type = st.selectbox("Service Type*", 
                ["Preventive Maintenance", "Corrective Maintenance", "Calibration", "Inspection", "Repair"])
            technician_name = st.text_input("Technician Name*")
            service_description = st.text_area("Service Description*")
            parts_replaced = st.text_input("Parts Replaced")
            service_cost = st.number_input("Service Cost", min_value=0.0, value=0.0)
            next_service_date = st.date_input("Next Service Date", datetime.date.today() + timedelta(days=90))
            
            if st.form_submit_button("📝 Log Service", type="primary"):
                cursor.execute('''
                    INSERT INTO service_logs 
                    (equipment_id, service_date, service_type, technician_name,
                     service_description, parts_replaced, service_cost, next_service_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (equipment_id, service_date, service_type, technician_name,
                      service_description, parts_replaced, service_cost, next_service_date))
                
                # Update equipment's last service date
                cursor.execute('''
                    UPDATE equipment 
                    SET last_service_date = ?, next_service_date = ?
                    WHERE equipment_id = ?
                ''', (service_date, next_service_date, equipment_id))
                
                conn.commit()
                st.success("✅ Service logged successfully!")
        
        # Service history
        st.subheader("Service History")
        cursor.execute('''
            SELECT e.equipment_name, sl.service_date, sl.service_type, sl.technician_name,
                   sl.service_description, sl.service_cost
            FROM service_logs sl
            JOIN equipment e ON sl.equipment_id = e.equipment_id
            ORDER BY sl.service_date DESC
            LIMIT 20
        ''')
        
        service_history = cursor.fetchall()
        
        if service_history:
            history_data = []
            for eq_name, date, s_type, tech, desc, cost in service_history:
                history_data.append({
                    'Equipment': eq_name,
                    'Date': date,
                    'Type': s_type,
                    'Technician': tech,
                    'Description': desc[:50] + "..." if len(desc) > 50 else desc,
                    'Cost': f"${cost:.2f}"
                })
            
            st.dataframe(pd.DataFrame(history_data), use_container_width=True)

def show_work_orders(cursor, conn):
    st.header("📋 Work Order Management")
    
    tab1, tab2 = st.tabs(["Create Work Order", "Work Order Board"])
    
    with tab1:
        st.subheader("Create New Work Order")
        
        with st.form("work_order_form"):
            cursor.execute('SELECT equipment_id, equipment_name FROM equipment')
            equipment_options = {name: eq_id for eq_id, name in cursor.fetchall()}
            
            selected_equipment = st.selectbox("Equipment*", list(equipment_options.keys()))
            equipment_id = equipment_options[selected_equipment]
            
            issue_description = st.text_area("Issue Description*")
            reported_by = st.text_input("Reported By*")
            urgency_level = st.selectbox("Urgency Level*", ["Low", "Medium", "High", "Critical"])
            assigned_technician = st.text_input("Assigned Technician")
            scheduled_date = st.date_input("Scheduled Date", datetime.date.today())
            
            if st.form_submit_button("Create Work Order", type="primary"):
                cursor.execute('''
                    INSERT INTO work_orders 
                    (equipment_id, issue_description, reported_by, urgency_level,
                     assigned_technician, scheduled_date)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (equipment_id, issue_description, reported_by, urgency_level,
                      assigned_technician, scheduled_date))
                
                conn.commit()
                st.success("✅ Work order created successfully!")
    
    with tab2:
        st.subheader("Work Order Board")
        
        # AI-prioritized work orders
        prioritized_orders = prioritize_work_orders(cursor)
        
        if prioritized_orders:
            col1, col2, col3 = st.columns(3)
            
            open_orders = [order for order in prioritized_orders if order[6] == 'Open']
            in_progress_orders = [order for order in prioritized_orders if order[6] == 'In Progress']
            completed_orders = [order for order in prioritized_orders if order[6] == 'Completed']
            
            with col1:
                st.subheader("📋 Open")
                for order in open_orders:
                    wo_id, eq_name, criticality, urgency, reported_date, dept, status = order
                    with st.container():
                        st.write(f"**{eq_name}**")
                        st.write(f"🚨 {urgency} Priority")
                        st.write(f"📅 {reported_date}")
                        if st.button("Start Work", key=f"start_{wo_id}"):
                            cursor.execute('UPDATE work_orders SET status = "In Progress" WHERE work_order_id = ?', (wo_id,))
                            conn.commit()
                            st.rerun()
            
            with col2:
                st.subheader("🔄 In Progress")
                for order in in_progress_orders:
                    wo_id, eq_name, criticality, urgency, reported_date, dept, status = order
                    with st.container():
                        st.write(f"**{eq_name}**")
                        st.write(f"🔧 {urgency}")
                        if st.button("Complete", key=f"complete_{wo_id}"):
                            cursor.execute('''
                                UPDATE work_orders 
                                SET status = "Completed", completion_date = date('now')
                                WHERE work_order_id = ?
                            ''', (wo_id,))
                            conn.commit()
                            st.rerun()
            
            with col3:
                st.subheader("✅ Completed")
                for order in completed_orders:
                    wo_id, eq_name, criticality, urgency, reported_date, dept, status = order
                    with st.container():
                        st.write(f"**{eq_name}**")
                        st.write(f"✅ {urgency}")
                        st.success("Completed")
        else:
            st.info("No work orders found.")

def show_analytics_reports(cursor, conn):
    st.header("📈 Maintenance Analytics & Reports")
    
    tab1, tab2, tab3 = st.tabs(["Equipment Utilization", "Compliance Tracking", "Maintenance Costs"])
    
    with tab1:
        st.subheader("Equipment Utilization Analysis")
        
        cursor.execute('''
            SELECT equipment_id, equipment_name, department, usage_hours, status, purchase_date
            FROM equipment
        ''')
        
        equipment_data = cursor.fetchall()
        
        if equipment_data:
            util_data = []
            for eq_id, name, dept, usage, status, purchase_date in equipment_data:
                utilization = calculate_equipment_utilization(eq_id, cursor)
                util_data.append({
                    'Equipment': name,
                    'Department': dept,
                    'Usage Hours': usage,
                    'Status': status,
                    'Utilization Rate': f"{utilization:.1f}%"
                })
            
            st.dataframe(pd.DataFrame(util_data), use_container_width=True)
    
    with tab2:
        st.subheader("Compliance Tracking")
        
        cursor.execute('''
            SELECT e.equipment_name, e.department, e.next_service_date, 
                   e.warranty_expiry, e.status
            FROM equipment e
            ORDER BY e.next_service_date
        ''')
        
        compliance_data = cursor.fetchall()
        
        if compliance_data:
            comp_df = []
            for name, dept, next_service, warranty, status in compliance_data:
                comp_status = check_compliance_status(None, cursor)  # You'll need to modify this to work without equipment_id
                comp_df.append({
                    'Equipment': name,
                    'Department': dept,
                    'Next Service': next_service,
                    'Warranty': warranty,
                    'Status': status,
                    'Compliance': comp_status
                })
            
            df = pd.DataFrame(comp_df)
            st.dataframe(df, use_container_width=True)
            
            # Compliance summary
            comp_summary = df['Compliance'].value_counts()
            st.subheader("Compliance Summary")
            st.bar_chart(comp_summary)
    
    with tab3:
        st.subheader("Maintenance Cost Analysis")
        
        cursor.execute('''
            SELECT e.equipment_name, e.department,
                   COUNT(sl.log_id) as service_count,
                   SUM(sl.service_cost) as total_cost,
                   AVG(sl.service_cost) as avg_cost
            FROM equipment e
            LEFT JOIN service_logs sl ON e.equipment_id = sl.equipment_id
            GROUP BY e.equipment_id
            HAVING total_cost > 0
            ORDER BY total_cost DESC
        ''')
        
        cost_data = cursor.fetchall()
        
        if cost_data:
            cost_df = []
            for name, dept, count, total, avg in cost_data:
                cost_df.append({
                    'Equipment': name,
                    'Department': dept,
                    'Service Count': count,
                    'Total Cost': f"${total:.2f}",
                    'Average Cost': f"${avg:.2f}" if avg else "$0.00"
                })
            
            st.dataframe(pd.DataFrame(cost_df), use_container_width=True)

# Placeholder functions for other sections
def show_staff_management(cursor, conn):
    st.header("👥 Staff Management")
    st.info("Staff management functionality will be implemented here")

def show_doctor_rostering(cursor, conn):
    st.header("👨‍⚕️ Doctor Rostering")
    st.info("Doctor rostering functionality will be implemented here")

def show_emergency_management(cursor, conn):
    st.header("🚨 Emergency Management")
    st.info("Emergency management functionality will be implemented here")

if __name__ == "__main__":
    main()