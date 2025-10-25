import streamlit as st
import pandas as pd
import datetime
import sqlite3
import os

# Set page config
st.set_page_config(page_title="OT Management System", layout="wide")

# Create data directory
os.makedirs('data', exist_ok=True)

# Initialize database with error handling
def init_database():
    try:
        conn = sqlite3.connect('22/data/ot_system.db', check_same_thread=False)
        cursor = conn.cursor()
        
        # Operation Theatres table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS operation_theatres (
            theatre_id INTEGER PRIMARY KEY AUTOINCREMENT,
            theatre_name TEXT NOT NULL,
            theatre_type TEXT NOT NULL,
            status TEXT DEFAULT 'Available'
        )
        ''')
        
        # Surgery Bookings table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS surgery_bookings (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            surgery_type TEXT NOT NULL,
            surgeon_name TEXT NOT NULL,
            theatre_id INTEGER,
            booking_type TEXT,
            scheduled_date DATE,
            scheduled_time TEXT,
            estimated_duration INTEGER,
            status TEXT DEFAULT 'Scheduled',
            created_date DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Add default operation theatres if empty
        cursor.execute('SELECT COUNT(*) FROM operation_theatres')
        if cursor.fetchone()[0] == 0:
            theatres = [
                ('OT-01 - Pre-Booking', 'Pre-Booking', 'Available'),
                ('OT-02 - Emergency', 'Emergency', 'Available'),
                ('OT-03 - Backup', 'Backup', 'Available')
            ]
            for theatre in theatres:
                cursor.execute('INSERT INTO operation_theatres (theatre_name, theatre_type, status) VALUES (?, ?, ?)', theatre)
            
            conn.commit()
        
        return conn, cursor
        
    except Exception as e:
        st.error(f"Database error: {e}")
        return None, None

def main():
    st.title("🏥 Operation Theatre Management System")
    st.markdown("### Three-Theatre System: Pre-Booking • Emergency • Backup")
    
    # Initialize database
    conn, cursor = init_database()
    
    if conn is None:
        st.error("Failed to initialize database. Please check the error above.")
        return
    
    # Simple navigation
    menu = st.sidebar.selectbox("Navigation", [
        "🏥 OT Dashboard",
        "📅 Book Surgery", 
        "📊 View Bookings",
        "📋 Reports"
    ])
    
    if menu == "🏥 OT Dashboard":
        show_dashboard(cursor)
    elif menu == "📅 Book Surgery":
        book_surgery(cursor, conn)
    elif menu == "📊 View Bookings":
        view_bookings(cursor, conn)
    elif menu == "📋 Reports":
        show_reports(cursor)

def show_dashboard(cursor):
    st.header("🏥 Operation Theatre Status")
    
    # Get theatre status
    cursor.execute('SELECT theatre_name, theatre_type, status FROM operation_theatres')
    theatres = cursor.fetchall()
    
    # Display in columns
    cols = st.columns(3)
    for idx, (name, t_type, status) in enumerate(theatres):
        with cols[idx]:
            if t_type == 'Pre-Booking':
                emoji = '🟢'
            elif t_type == 'Emergency':
                emoji = '🔴'
            else:
                emoji = '🟡'
                
            st.subheader(f"{emoji} {name}")
            st.write(f"**Type:** {t_type}")
            st.write(f"**Status:** {status}")
            
            # Show today's surgeries for this theatre
            cursor.execute('''
                SELECT patient_name, surgery_type, scheduled_time 
                FROM surgery_bookings 
                WHERE theatre_id = ? AND scheduled_date = date('now')
                ORDER BY scheduled_time
            ''', (idx + 1,))
            surgeries = cursor.fetchall()
            
            if surgeries:
                st.write("**Today's Surgeries:**")
                for patient, surgery, time in surgeries:
                    st.write(f"• {patient} - {surgery} ({time})")
            else:
                st.info("No surgeries today")

def book_surgery(cursor, conn):
    st.header("📅 Book New Surgery")
    
    with st.form("surgery_booking_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            patient_name = st.text_input("Patient Name*")
            surgery_type = st.text_input("Surgery Type*")
            surgeon_name = st.text_input("Surgeon Name*")
            
        with col2:
            booking_type = st.selectbox("Booking Type*", ["Pre-Booked", "Emergency"])
            scheduled_date = st.date_input("Scheduled Date*")
            scheduled_time = st.time_input("Scheduled Time*")
            estimated_duration = st.number_input("Estimated Duration (minutes)*", min_value=30, value=120)
        
        # Get available theatres based on booking type
        if booking_type == "Pre-Booked":
            cursor.execute('SELECT theatre_id, theatre_name FROM operation_theatres WHERE theatre_type = "Pre-Booking" AND status = "Available"')
        elif booking_type == "Emergency":
            cursor.execute('SELECT theatre_id, theatre_name FROM operation_theatres WHERE theatre_type = "Emergency" AND status = "Available"')
        
        available_theatres = cursor.fetchall()
        
        if available_theatres:
            theatre_options = [f"{name} (ID: {tid})" for tid, name in available_theatres]
            selected_theatre = st.selectbox("Select Theatre", theatre_options)
            theatre_id = int(selected_theatre.split("ID: ")[1].split(")")[0])
        else:
            st.warning("No available theatres for selected type. Using backup theatre.")
            cursor.execute('SELECT theatre_id, theatre_name FROM operation_theatres WHERE theatre_type = "Backup" AND status = "Available"')
            backup_theatres = cursor.fetchall()
            if backup_theatres:
                theatre_options = [f"{name} (ID: {tid})" for tid, name in backup_theatres]
                selected_theatre = st.selectbox("Select Backup Theatre", theatre_options)
                theatre_id = int(selected_theatre.split("ID: ")[1].split(")")[0])
            else:
                st.error("No theatres available! All theatres are occupied.")
                theatre_id = None
        
        if st.form_submit_button("Book Surgery", type="primary"):
            if patient_name and surgery_type and surgeon_name and theatre_id:
                try:
                    cursor.execute('''
                        INSERT INTO surgery_bookings 
                        (patient_name, surgery_type, surgeon_name, theatre_id, booking_type, 
                         scheduled_date, scheduled_time, estimated_duration)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        patient_name, surgery_type, surgeon_name, theatre_id, booking_type,
                        scheduled_date, str(scheduled_time), estimated_duration
                    ))
                    
                    # Update theatre status
                    cursor.execute('UPDATE operation_theatres SET status = "Occupied" WHERE theatre_id = ?', (theatre_id,))
                    
                    conn.commit()
                    st.success("✅ Surgery booked successfully!")
                    st.balloons()
                    
                except Exception as e:
                    st.error(f"Error booking surgery: {e}")
            else:
                st.error("❌ Please fill in all required fields")

def view_bookings(cursor, conn):
    st.header("📊 Current Bookings")
    
    # Show today's bookings
    cursor.execute('''
        SELECT sb.booking_id, sb.patient_name, sb.surgery_type, sb.surgeon_name, 
               ot.theatre_name, sb.scheduled_time, sb.status
        FROM surgery_bookings sb
        JOIN operation_theatres ot ON sb.theatre_id = ot.theatre_id
        WHERE sb.scheduled_date >= date('now')
        ORDER BY sb.scheduled_date, sb.scheduled_time
    ''')
    bookings = cursor.fetchall()
    
    if bookings:
        st.subheader("Upcoming Surgeries")
        
        for booking_id, patient, surgery, surgeon, theatre, time, status in bookings:
            col1, col2, col3, col4 = st.columns([3, 2, 2, 2])
            
            with col1:
                st.write(f"**{patient}**")
                st.write(f"{surgery} with {surgeon}")
            
            with col2:
                st.write(f"**Theatre:** {theatre}")
                st.write(f"**Time:** {time}")
            
            with col3:
                st.write(f"**Status:** {status}")
            
            with col4:
                new_status = st.selectbox(
                    "Update Status",
                    ["Scheduled", "In Progress", "Completed", "Cancelled"],
                    index=["Scheduled", "In Progress", "Completed", "Cancelled"].index(status) if status in ["Scheduled", "In Progress", "Completed", "Cancelled"] else 0,
                    key=f"status_{booking_id}"
                )
                
                if st.button("Update", key=f"update_{booking_id}"):
                    cursor.execute('UPDATE surgery_bookings SET status = ? WHERE booking_id = ?', (new_status, booking_id))
                    
                    # If completed, free up the theatre
                    if new_status == "Completed":
                        cursor.execute('UPDATE operation_theatres SET status = "Available" WHERE theatre_id = (SELECT theatre_id FROM surgery_bookings WHERE booking_id = ?)', (booking_id,))
                    
                    conn.commit()
                    st.success("Status updated!")
                    st.rerun()
            
            st.markdown("---")
    
    else:
        st.info("No upcoming surgeries found.")

def show_reports(cursor):
    st.header("📋 Reports & Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Theatre Utilization")
        
        cursor.execute('''
            SELECT ot.theatre_name, 
                   COUNT(sb.booking_id) as surgery_count,
                   AVG(sb.estimated_duration) as avg_duration
            FROM operation_theatres ot
            LEFT JOIN surgery_bookings sb ON ot.theatre_id = sb.theatre_id
            WHERE sb.scheduled_date >= date('now', '-7 days')
            GROUP BY ot.theatre_name
        ''')
        utilization = cursor.fetchall()
        
        if utilization:
            util_data = []
            for theatre, count, avg_dur in utilization:
                util_data.append({
                    'Theatre': theatre,
                    'Surgeries (7 days)': count,
                    'Avg Duration (min)': f"{avg_dur:.0f}" if avg_dur else "0"
                })
            
            st.dataframe(pd.DataFrame(util_data))
    
    with col2:
        st.subheader("Today's Summary")
        
        cursor.execute('SELECT COUNT(*) FROM surgery_bookings WHERE scheduled_date = date("now")')
        today_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM surgery_bookings WHERE scheduled_date = date("now") AND status = "Completed"')
        completed_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM surgery_bookings WHERE booking_type = "Emergency" AND scheduled_date = date("now")')
        emergency_count = cursor.fetchone()[0]
        
        st.metric("Total Surgeries Today", today_count)
        st.metric("Completed Surgeries", completed_count)
        st.metric("Emergency Surgeries", emergency_count)

if __name__ == "__main__":
    main()