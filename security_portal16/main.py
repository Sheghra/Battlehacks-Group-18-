import streamlit as st
import sqlite3
import datetime
import os
from PIL import Image

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Connect to database with absolute path
db_path = os.path.join('data', 'security.db')
conn = sqlite3.connect(db_path, check_same_thread=False)
cursor = conn.cursor()

# Create tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS visitors (
    visitor_id TEXT PRIMARY KEY,
    name TEXT,
    purpose TEXT,
    patient_id TEXT,
    face1_path TEXT,
    face2_path TEXT,
    approved_by TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS incidents (
    incident_id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT,
    reported_by TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')
conn.commit()

# Initialize session state for demo data
if 'demo_data_added' not in st.session_state:
    # Add some demo data
    demo_visitors = [
        ('VIS001', 'John Smith', 'Family Visit', 'PAT123', 'demo1.jpg', 'demo2.jpg', 'Dr. Sharma', '2024-01-15 10:30:00'),
        ('VIS002', 'Maria Garcia', 'Delivery', 'PAT456', 'demo1.jpg', 'demo2.jpg', 'Nurse Patel', '2024-01-15 14:20:00')
    ]
    
    demo_incidents = [
        ('Unauthorized access attempt at Main Gate', 'Security Guard Raj', '2024-01-15 09:15:00'),
        ('Lost and found - Mobile phone', 'Receptionist Priya', '2024-01-15 11:45:00')
    ]
    
    for visitor in demo_visitors:
        try:
            cursor.execute('INSERT OR IGNORE INTO visitors VALUES (?, ?, ?, ?, ?, ?, ?, ?)', visitor)
        except:
            pass
    
    for incident in demo_incidents:
        try:
            cursor.execute('INSERT OR IGNORE INTO incidents (description, reported_by, timestamp) VALUES (?, ?, ?)', 
                          (incident[0], incident[1], incident[2]))
        except:
            pass
    
    conn.commit()
    st.session_state.demo_data_added = True

# Register visitor
def register_visitor(visitor_id, name, purpose, patient_id, approved_by):
    try:
        face1_path = f"data/face1_{visitor_id}.png" if visitor_id else "demo1.jpg"
        face2_path = f"data/face2_{visitor_id}.png" if visitor_id else "demo2.jpg"
        
        cursor.execute('''
            INSERT OR REPLACE INTO visitors (visitor_id, name, purpose, patient_id, face1_path, face2_path, approved_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (visitor_id, name, purpose, patient_id, face1_path, face2_path, approved_by))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Error registering visitor: {e}")
        return False

# Log incident
def log_incident(desc, reporter):
    try:
        cursor.execute('INSERT INTO incidents (description, reported_by) VALUES (?, ?)', (desc, reporter))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Error logging incident: {e}")
        return False

# Streamlit UI
st.set_page_config(page_title="Security Management", layout="wide")
st.title("🛡️ Security & Visitor Management System")

st.sidebar.title("Navigation")
menu = st.sidebar.radio("Choose Action", ["Register Visitor", "Log Incident", "View Logs", "System Info"])

if menu == "Register Visitor":
    st.subheader("👤 Visitor Entry Registration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        visitor_id = st.text_input("Visitor ID *", placeholder="e.g., VIS001")
        name = st.text_input("Visitor Name *", placeholder="e.g., John Smith")
        purpose = st.selectbox("Purpose of Visit *", 
                              ["Family Visit", "Delivery", "Meeting", "Maintenance", "Other"])
    
    with col2:
        patient_id = st.text_input("Patient ID", placeholder="e.g., PAT123")
        approved_by = st.text_input("Approved by *", placeholder="e.g., Dr. Sharma")
    
    st.markdown("### 📷 Face Data (Optional for Demo)")
    st.info("In a real system, this would capture face images from cameras")
    
    # Simulate face capture
    use_demo_faces = st.checkbox("Use demo face data for testing", value=True)
    
    if st.button("✅ Register Visitor", type="primary"):
        if visitor_id and name and purpose and approved_by:
            if register_visitor(visitor_id, name, purpose, patient_id, approved_by):
                st.success(f"✅ Visitor {name} registered successfully!")
                st.balloons()
                
                # Show registration details
                st.subheader("Registration Details")
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"**Visitor ID:** {visitor_id}")
                    st.info(f"**Name:** {name}")
                    st.info(f"**Purpose:** {purpose}")
                with col2:
                    st.info(f"**Patient ID:** {patient_id if patient_id else 'N/A'}")
                    st.info(f"**Approved by:** {approved_by}")
                    st.info(f"**Time:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            st.error("❌ Please fill in all required fields (*)")

elif menu == "Log Incident":
    st.subheader("🚨 Security Incident Report")
    
    incident_type = st.selectbox("Incident Type", 
                                ["Unauthorized Access", "Theft", "Dispute", "Medical Emergency", 
                                 "Equipment Failure", "Lost & Found", "Other"])
    
    description = st.text_area("Incident Description *", 
                              placeholder="Provide detailed description of the incident...",
                              height=100)
    
    reporter = st.text_input("Reported By *", placeholder="Your name and designation")
    
    severity = st.select_slider("Severity Level", 
                               ["Low", "Medium", "High", "Critical"])
    
    if st.button("📝 Submit Incident Report", type="primary"):
        if description and reporter:
            full_description = f"[{severity}] {incident_type}: {description}"
            if log_incident(full_description, reporter):
                st.success("✅ Incident reported successfully!")
                st.error(f"🚨 {severity} severity incident logged!")
        else:
            st.error("❌ Please fill in description and reporter name")

elif menu == "View Logs":
    st.subheader("📋 Security Logs & Reports")
    
    tab1, tab2 = st.tabs(["Visitor Logs", "Incident Reports"])
    
    with tab1:
        st.subheader("👥 Visitor Registration Logs")
        
        try:
            cursor.execute('SELECT * FROM visitors ORDER BY timestamp DESC')
            logs = cursor.fetchall()
            
            if logs:
                st.info(f"Total visitor registrations: {len(logs)}")
                
                for log in logs:
                    visitor_id, name, purpose, patient_id, face1_path, face2_path, approved_by, timestamp = log
                    
                    with st.expander(f"🆔 {visitor_id} - {name} - {timestamp}"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Visitor ID:** {visitor_id}")
                            st.write(f"**Name:** {name}")
                            st.write(f"**Purpose:** {purpose}")
                            st.write(f"**Patient ID:** {patient_id if patient_id else 'N/A'}")
                        with col2:
                            st.write(f"**Approved by:** {approved_by}")
                            st.write(f"**Registration Time:** {timestamp}")
                            st.write(f"**Face Data:** {'✅ Captured' if 'demo' not in face1_path else '🔄 Demo Data'}")
            else:
                st.info("No visitor registrations found.")
                
        except Exception as e:
            st.error(f"Error loading visitor logs: {e}")
    
    with tab2:
        st.subheader("🚨 Incident Reports")
        
        try:
            cursor.execute('SELECT * FROM incidents ORDER BY timestamp DESC')
            incidents = cursor.fetchall()
            
            if incidents:
                # Count by severity
                critical_count = sum(1 for inc in incidents if "Critical" in inc[1])
                high_count = sum(1 for inc in incidents if "High" in inc[1])
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Total Incidents", len(incidents))
                with col2:
                    st.metric("Critical/High", f"{critical_count + high_count}")
                
                for inc in incidents:
                    incident_id, description, reported_by, timestamp = inc
                    
                    # Color code based on severity
                    if "Critical" in description:
                        border_color = "red"
                    elif "High" in description:
                        border_color = "orange"
                    elif "Medium" in description:
                        border_color = "yellow"
                    else:
                        border_color = "green"
                    
                    st.markdown(f"""
                    <div style="border-left: 5px solid {border_color}; padding: 10px; margin: 10px 0; background: #f9f9f9;">
                        <strong>{description}</strong><br>
                        <small>Reported by: {reported_by} | Time: {timestamp}</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No incident reports found.")
                
        except Exception as e:
            st.error(f"Error loading incident reports: {e}")

elif menu == "System Info":
    st.subheader("ℹ️ System Information")
    
    st.info("""
    **Security & Visitor Management System v1.0**
    
    This system provides:
    - 👤 Visitor registration and tracking
    - 🚨 Security incident reporting
    - 📊 Real-time monitoring and logs
    - 🔒 Access control management
    
    **Features:**
    - Digital visitor registration
    - Face data capture (simulated in demo)
    - Incident severity classification
    - Comprehensive audit trails
    - Real-time reporting
    """)
    
    # System statistics
    try:
        cursor.execute('SELECT COUNT(*) FROM visitors')
        visitor_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM incidents')
        incident_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM visitors WHERE date(timestamp) = date("now")')
        today_visitors = cursor.fetchone()[0]
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Visitors", visitor_count)
        with col2:
            st.metric("Total Incidents", incident_count)
        with col3:
            st.metric("Visitors Today", today_visitors)
            
    except Exception as e:
        st.error(f"Error loading statistics: {e}")

# Add refresh button and footer
st.sidebar.markdown("---")
if st.sidebar.button("🔄 Refresh Data"):
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.info("🛡️ Security Management System v1.0")

# Close connection (in production, use proper connection management)
# conn.close()