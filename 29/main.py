import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta

# --- Configuration ---
st.set_page_config(
    page_title="Intra-Hospital Patient Porter System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Data Setup (Using session_state for simple state management) ---
if 'requests' not in st.session_state:
    # Mock data for initial requests
    initial_requests = [
        {'id': 1001, 'patient_id': 'P7834', 'origin': 'ER', 'destination': 'Radiology', 'priority': 'STAT', 'status': 'Pending', 'assigned_porter': 'N/A', 'eta_min': np.nan, 'request_time': datetime.now() - timedelta(minutes=45)},
        {'id': 1002, 'patient_id': 'P6190', 'origin': 'Ward 5A', 'destination': 'Physical Therapy', 'priority': 'Routine', 'status': 'In Progress', 'assigned_porter': 'Alice J.', 'eta_min': 15, 'request_time': datetime.now() - timedelta(minutes=30)},
        {'id': 1003, 'patient_id': 'P8921', 'origin': 'ICU', 'destination': 'OR Suite 3', 'priority': 'Urgent', 'status': 'Completed', 'assigned_porter': 'Bob K.', 'eta_min': 0, 'request_time': datetime.now() - timedelta(minutes=90)},
        {'id': 1004, 'patient_id': 'P0455', 'origin': 'Ward 2B', 'destination': 'Discharge', 'priority': 'Routine', 'status': 'Pending', 'assigned_porter': 'N/A', 'eta_min': np.nan, 'request_time': datetime.now() - timedelta(minutes=10)},
    ]
    st.session_state.requests = pd.DataFrame(initial_requests)

if 'next_id' not in st.session_state:
    st.session_state.next_id = 1005

# Mock Porter GPS/Status Data
porters_data = {
    'Porter ID': ['Alice J.', 'Bob K.', 'Charlie L.', 'Diana M.'],
    'Status': ['In-Transit', 'Available', 'On Break', 'Available'],
    'Last Location': ['Ward 5A', 'Lobby', 'Cafeteria', 'Radiology'],
    'GPS Coords': [(34.0, -118.2), (34.1, -118.1), (33.9, -118.3), (34.0, -118.15)]
}
porters_df = pd.DataFrame(porters_data)

# --- Helper Functions (Simulating Intelligent Allocation) ---

def intelligent_allocate_and_update(request_id):
    """Simulates finding the best available porter and updating ETA."""
    df = st.session_state.requests
    # 1. Find the request
    req_index = df[df['id'] == request_id].index[0]

    # 2. Find an available porter (in a real system, this uses distance/traffic)
    available_porters = porters_df[porters_df['Status'] == 'Available']['Porter ID'].tolist()

    if available_porters:
        porter_name = available_porters[0] # Just grab the first one
        
        # Simulate ETA calculation based on priority
        eta = 20 if df.loc[req_index, 'priority'] == 'Routine' else 5
        
        # Update the request
        df.loc[req_index, 'status'] = 'In Progress'
        df.loc[req_index, 'assigned_porter'] = porter_name
        df.loc[req_index, 'eta_min'] = eta
        
        # Mark the assigned porter as In-Transit
        porters_df.loc[porters_df['Porter ID'] == porter_name, 'Status'] = 'In-Transit'
        
        st.session_state.requests = df
        st.success(f"Request {request_id} intelligently allocated to **{porter_name}**. ETA: {eta} mins.")
    else:
        st.warning(f"No porters currently available to allocate Request {request_id}.")

def complete_request(request_id):
    """Simulates completing a request."""
    df = st.session_state.requests
    req_index = df[df['id'] == request_id].index[0]
    porter_name = df.loc[req_index, 'assigned_porter']
    
    df.loc[req_index, 'status'] = 'Completed'
    df.loc[req_index, 'eta_min'] = 0
    
    # Free up the porter
    porters_df.loc[porters_df['Porter ID'] == porter_name, 'Status'] = 'Available'
    
    st.session_state.requests = df
    st.success(f"Request {request_id} completed. **{porter_name}** is now available.")


# --- Main App Structure ---
st.title("🏥 Patient Porter Dispatch System")

tab_dashboard, tab_new_request, tab_monitoring, tab_reports = st.tabs([
    "Dashboard Overview",
    "New Transport Request",
    "Dispatch & Tracking",
    "SLA Reports"
])

# --- 1. Dashboard Overview Tab ---
with tab_dashboard:
    st.header("Real-Time System Metrics")
    
    pending_count = st.session_state.requests[st.session_state.requests['status'] == 'Pending'].shape[0]
    in_progress_count = st.session_state.requests[st.session_state.requests['status'] == 'In Progress'].shape[0]
    total_completed = st.session_state.requests[st.session_state.requests['status'] == 'Completed'].shape[0]
    
    col1, col2, col3, col4 = st.columns(4)
    
    col1.metric("Pending Requests", pending_count, delta=None, delta_color="inverse")
    col2.metric("In Progress", in_progress_count, delta=None)
    col3.metric("Total Completed Today", total_completed, delta=5, delta_color="normal")
    col4.metric("Available Porters", porters_df[porters_df['Status'] == 'Available'].shape[0], delta=None)
    
    st.markdown("---")
    
    st.subheader("Porter Availability & GPS")
    # Simulate GPS display (using a map with mock coordinates)
    st.dataframe(porters_df, use_container_width=True, hide_index=True)
    
    # Simple mock map display
    st.map(porters_df.rename(columns={'GPS Coords': 'lat_lon'}).explode('lat_lon').apply(lambda x: x['lat_lon'], axis=1).apply(lambda x: pd.Series(x, index=['lat', 'lon'])), zoom=12)


# --- 2. New Transport Request Tab ---
with tab_new_request:
    st.header("Log a New Patient Transport Call")
    
    with st.form("new_request_form"):
        st.subheader("Patient and Destination Details")
        
        col_p_id, col_priority = st.columns(2)
        patient_id = col_p_id.text_input("Patient ID (Verification Scan)", value="P" + str(np.random.randint(1000, 9999)))
        priority = col_priority.selectbox("Transport Priority", ['Routine', 'Urgent', 'STAT'])
        
        col_loc1, col_loc2 = st.columns(2)
        origin = col_loc1.selectbox("Origin Location", ['ER', 'Ward 5A', 'ICU', 'Ward 2B', 'Recovery'])
        destination = col_loc2.selectbox("Destination Location", ['Radiology', 'OR Suite 3', 'Discharge', 'Physical Therapy', 'Lab'])

        notes = st.text_area("Notes/Special Instructions", "Requires oxygen tank and continuous monitoring.")

        submitted = st.form_submit_button("Submit Transport Request")
        
        if submitted:
            new_record = {
                'id': st.session_state.next_id, 
                'patient_id': patient_id, 
                'origin': origin, 
                'destination': destination, 
                'priority': priority, 
                'status': 'Pending', 
                'assigned_porter': 'N/A', 
                'eta_min': np.nan,
                'request_time': datetime.now()
            }
            # Append new record to the DataFrame
            st.session_state.requests = pd.concat([st.session_state.requests, pd.DataFrame([new_record])], ignore_index=True)
            st.session_state.next_id += 1
            st.success(f"Request {new_record['id']} submitted successfully. Awaiting intelligent allocation.")
            # st.experimental_rerun() # Rerun to refresh dashboard metrics immediately

# --- 3. Dispatch & Tracking Tab ---
with tab_monitoring:
    st.header("Active Dispatch Assignments")
    
    pending_df = st.session_state.requests[st.session_state.requests['status'] == 'Pending'].sort_values(by='priority', ascending=False)
    active_df = st.session_state.requests[st.session_state.requests['status'] == 'In Progress'].sort_values(by='eta_min', ascending=True)

    # Display Pending Requests and Allocation Button
    st.subheader("Pending Requests (Awaiting Allocation)")
    if not pending_df.empty:
        pending_display = pending_df[['id', 'patient_id', 'origin', 'destination', 'priority', 'request_time']]
        st.dataframe(pending_display, use_container_width=True, hide_index=True)
        
        # Quick Allocation Tool
        st.markdown("---")
        st.subheader("Quick Allocation Tool")
        col_req, col_btn = st.columns([0.3, 0.7])
        
        req_to_allocate = col_req.selectbox("Select Request ID to Allocate:", pending_df['id'].tolist())
        
        if col_btn.button("Run Intelligent Allocation & Dispatch", type="primary"):
            intelligent_allocate_and_update(req_to_allocate)
    else:
        st.info("No pending requests! System is clear.")

    st.markdown("---")
    
    # Display Active/In Progress Requests and Completion Button
    st.subheader("In-Progress/Tracked Assignments")
    if not active_df.empty:
        active_display = active_df[['id', 'patient_id', 'origin', 'destination', 'assigned_porter', 'eta_min']]
        st.dataframe(active_display, use_container_width=True, hide_index=True)
        
        # Quick Completion Tool
        st.markdown("---")
        st.subheader("Assignment Completion")
        col_req_comp, col_btn_comp = st.columns([0.3, 0.7])
        
        req_to_complete = col_req_comp.selectbox("Select Request ID to Complete:", active_df['id'].tolist(), key='complete_select')
        
        if col_btn_comp.button("Mark as Completed", type="secondary"):
            complete_request(req_to_complete)
    else:
        st.info("No active assignments currently. All clear.")


# --- 4. SLA Reports Tab ---
with tab_reports:
    st.header("SLA and Performance Reports")
    
    completed_df = st.session_state.requests[st.session_state.requests['status'] == 'Completed']
    
    if not completed_df.empty:
        st.subheader("SLA Compliance Mockup")
        
        # Mock calculation: Assuming all completed requests were processed within 60 minutes
        # A real system would calculate duration and compare against priority-based targets (SLA)
        
        # Mock Data for SLA metrics
        sla_df = pd.DataFrame({
            'Priority': ['STAT', 'Urgent', 'Routine'],
            'Target Completion Time (Min)': [10, 30, 60],
            'Avg Actual Time (Min)': [8, 25, 55],
            'SLA Compliance %': [100, 95, 98]
        })
        
        st.dataframe(sla_df.set_index('Priority'), use_container_width=True)
        
        st.subheader("Transport Volume by Origin")
        origin_volume = completed_df['origin'].value_counts().sort_index()
        st.bar_chart(origin_volume)
        
    else:
        st.info("No completed requests for reporting yet.")
        
    st.caption(f"Report generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# --- Autorefresh (Optional but useful for a tracking app) ---
# Add a simple autorefresh for real-time feel (uncomment to enable)
# time.sleep(1) 
# st.experimental_rerun()
