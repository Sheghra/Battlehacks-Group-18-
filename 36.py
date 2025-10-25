import streamlit as st
import pandas as pd
import numpy as np
import datetime
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

# Page configuration
st.set_page_config(
    page_title="MEDAVISION - Housekeeping & Waste Management",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #1f77b4;
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 0.5rem;
        margin-top: 1.5rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .status-completed {
        color: green;
        font-weight: bold;
    }
    .status-pending {
        color: orange;
        font-weight: bold;
    }
    .status-overdue {
        color: red;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# App header
st.markdown('<h1 class="main-header">🏥 MEDAVISION</h1>', unsafe_allow_html=True)
st.markdown("### Housekeeping Deployment & Bio-Medical Waste Management System")

# Initialize session state for data persistence
if 'tasks' not in st.session_state:
    # Sample data initialization
    st.session_state.tasks = pd.DataFrame({
        'Task ID': ['T001', 'T002', 'T003', 'T004', 'T005'],
        'Task Type': ['Cleaning', 'Waste Collection', 'Sanitization', 'Waste Collection', 'Cleaning'],
        'Location': ['Ward A', 'ICU', 'Operation Theater', 'Laboratory', 'Ward B'],
        'Assigned Staff': ['John Doe', 'Jane Smith', 'Mike Johnson', 'Sarah Wilson', 'Robert Brown'],
        'Priority': ['High', 'Medium', 'High', 'Medium', 'Low'],
        'Status': ['Completed', 'In Progress', 'Pending', 'Completed', 'Pending'],
        'Scheduled Time': [datetime.now() - timedelta(hours=2), 
                          datetime.now() - timedelta(hours=1), 
                          datetime.now() + timedelta(hours=1),
                          datetime.now() - timedelta(hours=3),
                          datetime.now() + timedelta(hours=2)],
        'Completion Time': [datetime.now() - timedelta(hours=1), 
                           None, 
                           None,
                           datetime.now() - timedelta(hours=2),
                           None]
    })

if 'waste_data' not in st.session_state:
    st.session_state.waste_data = pd.DataFrame({
        'Waste ID': ['W001', 'W002', 'W003', 'W004'],
        'Waste Type': ['Infectious', 'Sharps', 'Pharmaceutical', 'Chemical'],
        'Location': ['Ward A', 'ICU', 'Pharmacy', 'Laboratory'],
        'Quantity (kg)': [5.2, 2.1, 1.5, 3.8],
        'Collection Time': [datetime.now() - timedelta(hours=4),
                           datetime.now() - timedelta(hours=2),
                           datetime.now() - timedelta(hours=1),
                           datetime.now() - timedelta(minutes=30)],
        'Disposal Status': ['Collected', 'Collected', 'In Transit', 'Pending'],
        'Compliance Check': ['Pass', 'Pass', 'Pending', 'Pending']
    })

if 'staff' not in st.session_state:
    st.session_state.staff = pd.DataFrame({
        'Staff ID': ['S001', 'S002', 'S003', 'S004', 'S005'],
        'Name': ['John Doe', 'Jane Smith', 'Mike Johnson', 'Sarah Wilson', 'Robert Brown'],
        'Role': ['Housekeeper', 'Waste Handler', 'Sanitization Expert', 'Waste Handler', 'Housekeeper'],
        'Status': ['Available', 'Busy', 'Available', 'Busy', 'Available'],
        'Current Location': ['Ward A', 'ICU', 'Staff Room', 'Laboratory', 'Ward B']
    })

# Sidebar
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2771/2771119.png", width=100)
st.sidebar.title("Navigation")
menu = st.sidebar.radio("Go to", 
                       ["Dashboard", "Task Management", "Waste Management", "Staff Management", "Reports & Analytics"])

# Dashboard
if menu == "Dashboard":
    st.markdown('<div class="section-header">System Overview</div>', unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        completed_tasks = len(st.session_state.tasks[st.session_state.tasks['Status'] == 'Completed'])
        total_tasks = len(st.session_state.tasks)
        st.metric("Task Completion Rate", f"{completed_tasks}/{total_tasks}", 
                 f"{round(completed_tasks/total_tasks*100)}%")
    
    with col2:
        waste_collected = len(st.session_state.waste_data[st.session_state.waste_data['Disposal Status'] == 'Collected'])
        total_waste = len(st.session_state.waste_data)
        st.metric("Waste Collection Rate", f"{waste_collected}/{total_waste}", 
                 f"{round(waste_collected/total_waste*100)}%")
    
    with col3:
        available_staff = len(st.session_state.staff[st.session_state.staff['Status'] == 'Available'])
        total_staff = len(st.session_state.staff)
        st.metric("Staff Availability", f"{available_staff}/{total_staff}", 
                 f"{round(available_staff/total_staff*100)}%")
    
    with col4:
        compliance_rate = len(st.session_state.waste_data[st.session_state.waste_data['Compliance Check'] == 'Pass'])
        st.metric("Compliance Rate", f"{compliance_rate}/{total_waste}", 
                 f"{round(compliance_rate/total_waste*100)}%")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Task Status Distribution")
        task_status_counts = st.session_state.tasks['Status'].value_counts()
        fig1 = px.pie(values=task_status_counts.values, names=task_status_counts.index,
                     color=task_status_counts.index,
                     color_discrete_map={'Completed':'green', 'In Progress':'orange', 'Pending':'red'})
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        st.markdown("#### Waste Type Distribution")
        waste_type_counts = st.session_state.waste_data['Waste Type'].value_counts()
        fig2 = px.bar(x=waste_type_counts.index, y=waste_type_counts.values,
                     labels={'x': 'Waste Type', 'y': 'Count'})
        st.plotly_chart(fig2, use_container_width=True)
    
    # Recent activities
    st.markdown("#### Recent Activities")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### Recent Tasks")
        recent_tasks = st.session_state.tasks.sort_values('Scheduled Time', ascending=False).head(5)
        for _, task in recent_tasks.iterrows():
            status_class = f"status-{task['Status'].lower().replace(' ', '')}"
            st.markdown(f"- **{task['Task Type']}** at {task['Location']} - <span class='{status_class}'>{task['Status']}</span>", 
                       unsafe_allow_html=True)
    
    with col2:
        st.markdown("##### Waste Collection Updates")
        recent_waste = st.session_state.waste_data.sort_values('Collection Time', ascending=False).head(5)
        for _, waste in recent_waste.iterrows():
            status_class = f"status-{waste['Disposal Status'].lower().replace(' ', '')}"
            st.markdown(f"- **{waste['Waste Type']}** waste from {waste['Location']} - <span class='{status_class}'>{waste['Disposal Status']}</span>", 
                       unsafe_allow_html=True)

# Task Management
elif menu == "Task Management":
    st.markdown('<div class="section-header">Task Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### Current Tasks")
        st.dataframe(st.session_state.tasks, use_container_width=True)
    
    with col2:
        st.markdown("#### Create New Task")
        
        with st.form("new_task_form"):
            task_type = st.selectbox("Task Type", ["Cleaning", "Waste Collection", "Sanitization", "Inspection"])
            location = st.selectbox("Location", ["Ward A", "Ward B", "ICU", "Operation Theater", "Laboratory", "Pharmacy"])
            priority = st.selectbox("Priority", ["Low", "Medium", "High"])
            assigned_staff = st.selectbox("Assign Staff", st.session_state.staff['Name'].tolist())
            scheduled_time = st.datetime_input("Scheduled Time", datetime.now())
            
            submitted = st.form_submit_button("Create Task")
            if submitted:
                new_task_id = f"T{len(st.session_state.tasks)+1:03d}"
                new_task = pd.DataFrame({
                    'Task ID': [new_task_id],
                    'Task Type': [task_type],
                    'Location': [location],
                    'Assigned Staff': [assigned_staff],
                    'Priority': [priority],
                    'Status': ['Pending'],
                    'Scheduled Time': [scheduled_time],
                    'Completion Time': [None]
                })
                st.session_state.tasks = pd.concat([st.session_state.tasks, new_task], ignore_index=True)
                st.success(f"Task {new_task_id} created successfully!")
                st.rerun()
    
    # Task actions
    st.markdown("#### Task Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        task_id = st.selectbox("Select Task", st.session_state.tasks['Task ID'].tolist())
    
    with col2:
        new_status = st.selectbox("Update Status", ["Pending", "In Progress", "Completed"])
    
    with col3:
        if st.button("Update Task Status"):
            idx = st.session_state.tasks[st.session_state.tasks['Task ID'] == task_id].index
            st.session_state.tasks.loc[idx, 'Status'] = new_status
            if new_status == 'Completed':
                st.session_state.tasks.loc[idx, 'Completion Time'] = datetime.now()
            st.success(f"Task {task_id} status updated to {new_status}")
            st.rerun()

# Waste Management
elif menu == "Waste Management":
    st.markdown('<div class="section-header">Bio-Medical Waste Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### Waste Collection Records")
        st.dataframe(st.session_state.waste_data, use_container_width=True)
    
    with col2:
        st.markdown("#### New Waste Entry")
        
        with st.form("new_waste_form"):
            waste_type = st.selectbox("Waste Type", ["Infectious", "Sharps", "Pharmaceutical", "Chemical", "General"])
            location = st.selectbox("Location", ["Ward A", "Ward B", "ICU", "Operation Theater", "Laboratory", "Pharmacy"])
            quantity = st.number_input("Quantity (kg)", min_value=0.1, step=0.1)
            
            submitted = st.form_submit_button("Record Waste")
            if submitted:
                new_waste_id = f"W{len(st.session_state.waste_data)+1:03d}"
                new_waste = pd.DataFrame({
                    'Waste ID': [new_waste_id],
                    'Waste Type': [waste_type],
                    'Location': [location],
                    'Quantity (kg)': [quantity],
                    'Collection Time': [datetime.now()],
                    'Disposal Status': ['Pending'],
                    'Compliance Check': ['Pending']
                })
                st.session_state.waste_data = pd.concat([st.session_state.waste_data, new_waste], ignore_index=True)
                st.success(f"Waste entry {new_waste_id} recorded successfully!")
                st.rerun()
    
    # Waste tracking
    st.markdown("#### Waste Tracking & Compliance")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        waste_id = st.selectbox("Select Waste Entry", st.session_state.waste_data['Waste ID'].tolist())
    
    with col2:
        disposal_status = st.selectbox("Update Disposal Status", 
                                      ["Pending", "In Transit", "Collected", "Disposed"])
    
    with col3:
        compliance_status = st.selectbox("Compliance Check", ["Pending", "Pass", "Fail"])
    
    if st.button("Update Waste Record"):
        idx = st.session_state.waste_data[st.session_state.waste_data['Waste ID'] == waste_id].index
        st.session_state.waste_data.loc[idx, 'Disposal Status'] = disposal_status
        st.session_state.waste_data.loc[idx, 'Compliance Check'] = compliance_status
        st.success(f"Waste record {waste_id} updated successfully!")
        st.rerun()

# Staff Management
elif menu == "Staff Management":
    st.markdown('<div class="section-header">Staff Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### Staff Directory")
        st.dataframe(st.session_state.staff, use_container_width=True)
    
    with col2:
        st.markdown("#### Add New Staff")
        
        with st.form("new_staff_form"):
            name = st.text_input("Full Name")
            role = st.selectbox("Role", ["Housekeeper", "Waste Handler", "Sanitization Expert", "Supervisor"])
            location = st.selectbox("Current Location", 
                                  ["Ward A", "Ward B", "ICU", "Operation Theater", "Laboratory", "Pharmacy", "Staff Room"])
            
            submitted = st.form_submit_button("Add Staff")
            if submitted:
                new_staff_id = f"S{len(st.session_state.staff)+1:03d}"
                new_staff = pd.DataFrame({
                    'Staff ID': [new_staff_id],
                    'Name': [name],
                    'Role': [role],
                    'Status': ['Available'],
                    'Current Location': [location]
                })
                st.session_state.staff = pd.concat([st.session_state.staff, new_staff], ignore_index=True)
                st.success(f"Staff {name} added successfully with ID {new_staff_id}!")
                st.rerun()
    
    # Staff status update
    st.markdown("#### Update Staff Status")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        staff_id = st.selectbox("Select Staff", st.session_state.staff['Staff ID'].tolist())
    
    with col2:
        staff_status = st.selectbox("Update Status", ["Available", "Busy", "On Break", "Off Duty"])
    
    with col3:
        staff_location = st.selectbox("Update Location", 
                                    ["Ward A", "Ward B", "ICU", "Operation Theater", "Laboratory", "Pharmacy", "Staff Room"])
    
    if st.button("Update Staff Record"):
        idx = st.session_state.staff[st.session_state.staff['Staff ID'] == staff_id].index
        st.session_state.staff.loc[idx, 'Status'] = staff_status
        st.session_state.staff.loc[idx, 'Current Location'] = staff_location
        st.success(f"Staff record updated successfully!")
        st.rerun()

# Reports & Analytics
elif menu == "Reports & Analytics":
    st.markdown('<div class="section-header">Reports & Analytics</div>', unsafe_allow_html=True)
    
    # Report filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        report_type = st.selectbox("Report Type", 
                                 ["Task Performance", "Waste Management", "Staff Productivity", "Compliance"])
    
    with col2:
        date_range = st.selectbox("Date Range", 
                                ["Last 7 Days", "Last 30 Days", "Last 90 Days", "Custom"])
    
    with col3:
        if date_range == "Custom":
            start_date = st.date_input("Start Date")
            end_date = st.date_input("End Date")
    
    # Generate report
    if st.button("Generate Report"):
        st.markdown("#### Report Results")
        
        if report_type == "Task Performance":
            col1, col2 = st.columns(2)
            
            with col1:
                # Task completion by type
                task_completion = st.session_state.tasks.groupby('Task Type')['Status'].apply(
                    lambda x: (x == 'Completed').sum() / len(x) * 100
                ).reset_index()
                task_completion.columns = ['Task Type', 'Completion Rate (%)']
                
                fig = px.bar(task_completion, x='Task Type', y='Completion Rate (%)',
                           title="Task Completion Rate by Type")
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Tasks by priority
                priority_counts = st.session_state.tasks['Priority'].value_counts()
                fig = px.pie(values=priority_counts.values, names=priority_counts.index,
                           title="Tasks by Priority Level")
                st.plotly_chart(fig, use_container_width=True)
        
        elif report_type == "Waste Management":
            col1, col2 = st.columns(2)
            
            with col1:
                # Waste by type
                waste_by_type = st.session_state.waste_data.groupby('Waste Type')['Quantity (kg)'].sum().reset_index()
                fig = px.pie(waste_by_type, values='Quantity (kg)', names='Waste Type',
                           title="Waste Distribution by Type")
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Compliance status
                compliance_status = st.session_state.waste_data['Compliance Check'].value_counts()
                fig = px.bar(x=compliance_status.index, y=compliance_status.values,
                           labels={'x': 'Compliance Status', 'y': 'Count'},
                           title="Compliance Status Overview")
                st.plotly_chart(fig, use_container_width=True)
        
        elif report_type == "Staff Productivity":
            # Staff task assignments
            staff_tasks = st.session_state.tasks['Assigned Staff'].value_counts().reset_index()
            staff_tasks.columns = ['Staff', 'Task Count']
            
            fig = px.bar(staff_tasks, x='Staff', y='Task Count',
                       title="Task Assignments by Staff")
            st.plotly_chart(fig, use_container_width=True)
        
        elif report_type == "Compliance":
            st.info("Compliance report showing adherence to hygiene and waste management regulations.")
            
            # Mock compliance data
            compliance_areas = ['Waste Segregation', 'Personal Protective Equipment', 
                              'Disposal Procedures', 'Documentation', 'Training Records']
            compliance_scores = [92, 88, 85, 90, 95]
            
            fig = px.bar(x=compliance_areas, y=compliance_scores,
                       labels={'x': 'Compliance Area', 'y': 'Score (%)'},
                       title="Compliance Scores by Area")
            st.plotly_chart(fig, use_container_width=True)
    
    # Export options
    st.markdown("#### Export Data")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Export Task Data"):
            # In a real application, this would generate a downloadable file
            st.success("Task data exported successfully!")
    
    with col2:
        if st.button("Export Waste Data"):
            st.success("Waste data exported successfully!")
    
    with col3:
        if st.button("Export Compliance Report"):
            st.success("Compliance report exported successfully!")

# Footer
st.markdown("---")
st.markdown("MEDAVISION - Housekeeping Deployment & Bio-Medical Waste Management System | © 2023")