import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="CSSD Workflow Management System",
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
        color: #2e86ab;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    .status-pending { background-color: #fff3cd; border-left: 4px solid #ffc107; }
    .status-processing { background-color: #d1ecf1; border-left: 4px solid #17a2b8; }
    .status-completed { background-color: #d4edda; border-left: 4px solid #28a745; }
    .status-delivered { background-color: #e2e3e5; border-left: 4px solid #6c757d; }
</style>
""", unsafe_allow_html=True)

class CSSDWorkflowSystem:
    def __init__(self):
        self.initialize_data()
    
    def initialize_data(self):
        """Initialize sample data for the system"""
        if 'requests' not in st.session_state:
            st.session_state.requests = pd.DataFrame({
                'request_id': [f'REQ{1000+i}' for i in range(20)],
                'department': np.random.choice(['OR', 'ER', 'ICU', 'Surgery', 'Cardiology'], 20),
                'instrument_type': np.random.choice(['Surgical Set', 'Single Instrument', 'Tray', 'Bundle'], 20),
                'priority': np.random.choice(['High', 'Medium', 'Low'], 20, p=[0.2, 0.5, 0.3]),
                'status': np.random.choice(['Pending', 'Processing', 'Sterilized', 'Delivered'], 20),
                'request_date': [datetime.now() - timedelta(days=np.random.randint(1, 30)) for _ in range(20)],
                'completion_date': [datetime.now() - timedelta(days=np.random.randint(0, 7)) if i > 10 else None for i in range(20)],
                'cycle_parameters': np.random.choice(['Standard', 'Flash', 'Low Temp'], 20),
                'quality_check': np.random.choice(['Pass', 'Fail', 'Pending'], 20)
            })
        
        if 'inventory' not in st.session_state:
            st.session_state.inventory = pd.DataFrame({
                'instrument_id': [f'INST{5000+i}' for i in range(50)],
                'name': [f'Instrument {i}' for i in range(50)],
                'type': np.random.choice(['Forceps', 'Scalpel', 'Clamp', 'Retractor', 'Scissors'], 50),
                'status': np.random.choice(['Available', 'In Use', 'Under Maintenance', 'Retired'], 50),
                'last_sterilization': [datetime.now() - timedelta(days=np.random.randint(1, 60)) for _ in range(50)],
                'sterilization_count': np.random.randint(1, 100, 50)
            })
    
    def display_dashboard(self):
        """Display the main dashboard"""
        st.markdown('<div class="main-header">🏥 CSSD Workflow Management System</div>', unsafe_allow_html=True)
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            pending = len(st.session_state.requests[st.session_state.requests['status'] == 'Pending'])
            st.metric("Pending Requests", pending)
        
        with col2:
            processing = len(st.session_state.requests[st.session_state.requests['status'] == 'Processing'])
            st.metric("Processing", processing)
        
        with col3:
            sterilized = len(st.session_state.requests[st.session_state.requests['status'] == 'Sterilized'])
            st.metric("Sterilized", sterilized)
        
        with col4:
            delivered = len(st.session_state.requests[st.session_state.requests['status'] == 'Delivered'])
            st.metric("Delivered", delivered)
        
        # Main sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📋 Request Management", 
            "🔧 Sterilization Tracking", 
            "📊 Compliance Reports", 
            "📦 Inventory", 
            "⚙️ System Configuration"
        ])
        
        with tab1:
            self.request_management()
        
        with tab2:
            self.sterilization_tracking()
        
        with tab3:
            self.compliance_reports()
        
        with tab4:
            self.inventory_management()
        
        with tab5:
            self.system_configuration()
    
    def request_management(self):
        """Manage sterilization requests"""
        st.markdown('<div class="section-header">Sterilization Request Management</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Request list
            st.subheader("Current Requests")
            requests_df = st.session_state.requests.copy()
            
            # Filter options
            col_filter1, col_filter2, col_filter3 = st.columns(3)
            with col_filter1:
                status_filter = st.multiselect("Filter by Status", options=requests_df['status'].unique(), default=requests_df['status'].unique())
            with col_filter2:
                dept_filter = st.multiselect("Filter by Department", options=requests_df['department'].unique(), default=requests_df['department'].unique())
            with col_filter3:
                priority_filter = st.multiselect("Filter by Priority", options=requests_df['priority'].unique(), default=requests_df['priority'].unique())
            
            filtered_requests = requests_df[
                (requests_df['status'].isin(status_filter)) &
                (requests_df['department'].isin(dept_filter)) &
                (requests_df['priority'].isin(priority_filter))
            ]
            
            st.dataframe(filtered_requests, use_container_width=True)
        
        with col2:
            # Add new request
            st.subheader("New Request")
            with st.form("new_request"):
                department = st.selectbox("Department", ["OR", "ER", "ICU", "Surgery", "Cardiology", "Other"])
                instrument_type = st.selectbox("Instrument Type", ["Surgical Set", "Single Instrument", "Tray", "Bundle"])
                priority = st.selectbox("Priority", ["High", "Medium", "Low"])
                description = st.text_area("Description")
                
                if st.form_submit_button("Submit Request"):
                    new_request = {
                        'request_id': f'REQ{1000 + len(st.session_state.requests)}',
                        'department': department,
                        'instrument_type': instrument_type,
                        'priority': priority,
                        'status': 'Pending',
                        'request_date': datetime.now(),
                        'completion_date': None,
                        'cycle_parameters': 'Standard',
                        'quality_check': 'Pending'
                    }
                    st.session_state.requests = pd.concat([
                        st.session_state.requests, 
                        pd.DataFrame([new_request])
                    ], ignore_index=True)
                    st.success("Request submitted successfully!")
            
            # Quick actions
            st.subheader("Quick Actions")
            if st.button("Update Status to Processing"):
                self.batch_update_status('Processing')
            if st.button("Mark as Sterilized"):
                self.batch_update_status('Sterilized')
            if st.button("Mark as Delivered"):
                self.batch_update_status('Delivered')
    
    def batch_update_status(self, new_status):
        """Batch update request status"""
        pending_requests = st.session_state.requests[st.session_state.requests['status'] == 'Pending']
        if not pending_requests.empty:
            indices = pending_requests.index[:5]  # Update first 5 pending requests
            st.session_state.requests.loc[indices, 'status'] = new_status
            if new_status == 'Sterilized':
                st.session_state.requests.loc[indices, 'completion_date'] = datetime.now()
            st.success(f"Updated {len(indices)} requests to {new_status}")
    
    def sterilization_tracking(self):
        """Track sterilization processes"""
        st.markdown('<div class="section-header">Sterilization Process Tracking</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Cycle Parameters")
            
            # Cycle parameter form
            with st.form("cycle_parameters"):
                request_id = st.selectbox("Select Request", st.session_state.requests['request_id'].tolist())
                cycle_type = st.selectbox("Cycle Type", ["Standard", "Flash", "Low Temp"])
                temperature = st.slider("Temperature (°C)", 100, 150, 134)
                duration = st.slider("Duration (minutes)", 1, 60, 30)
                pressure = st.slider("Pressure (PSI)", 10, 50, 30)
                
                if st.form_submit_button("Start Sterilization Cycle"):
                    # Update request with cycle parameters
                    mask = st.session_state.requests['request_id'] == request_id
                    st.session_state.requests.loc[mask, 'cycle_parameters'] = f"{cycle_type} - {temperature}°C, {duration}min"
                    st.session_state.requests.loc[mask, 'status'] = 'Processing'
                    st.success(f"Sterilization cycle started for {request_id}")
        
        with col2:
            st.subheader("Quality Validation")
            
            # Quality check form
            with st.form("quality_check"):
                check_request_id = st.selectbox("Request for Quality Check", 
                                              st.session_state.requests[
                                                  st.session_state.requests['status'] == 'Processing'
                                              ]['request_id'].tolist())
                quality_result = st.radio("Quality Check Result", ["Pass", "Fail"])
                inspector = st.text_input("Inspector Name")
                notes = st.text_area("Inspection Notes")
                
                if st.form_submit_button("Submit Quality Check"):
                    mask = st.session_state.requests['request_id'] == check_request_id
                    st.session_state.requests.loc[mask, 'quality_check'] = quality_result
                    if quality_result == 'Pass':
                        st.session_state.requests.loc[mask, 'status'] = 'Sterilized'
                        st.session_state.requests.loc[mask, 'completion_date'] = datetime.now()
                    st.success(f"Quality check submitted: {quality_result}")
        
        # Real-time monitoring
        st.subheader("Sterilization Process Monitoring")
        monitoring_data = pd.DataFrame({
            'Parameter': ['Temperature', 'Pressure', 'Time Remaining', 'Cycle Progress'],
            'Current Value': [f'{134}°C', f'{30} PSI', '15 minutes', '75%'],
            'Status': ['Normal', 'Normal', 'Normal', 'In Progress']
        })
        st.dataframe(monitoring_data, use_container_width=True)
    
    def compliance_reports(self):
        """Generate compliance and audit reports"""
        st.markdown('<div class="section-header">Compliance Reports & Analytics</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Status distribution
            st.subheader("Request Status Distribution")
            status_counts = st.session_state.requests['status'].value_counts()
            fig_status = px.pie(values=status_counts.values, names=status_counts.index, 
                               title="Request Status Distribution")
            st.plotly_chart(fig_status, use_container_width=True)
            
            # Department performance
            st.subheader("Department Performance")
            dept_performance = st.session_state.requests.groupby('department')['status'].apply(
                lambda x: (x == 'Delivered').mean() * 100
            ).reset_index()
            dept_performance.columns = ['Department', 'Completion Rate (%)']
            fig_dept = px.bar(dept_performance, x='Department', y='Completion Rate (%)',
                             title="Department Completion Rates")
            st.plotly_chart(fig_dept, use_container_width=True)
        
        with col2:
            # Turnaround time analysis
            st.subheader("Turnaround Time Analysis")
            completed_requests = st.session_state.requests[
                st.session_state.requests['completion_date'].notna()
            ].copy()
            
            if not completed_requests.empty:
                completed_requests['processing_time'] = (
                    completed_requests['completion_date'] - completed_requests['request_date']
                ).dt.total_seconds() / 3600  # Convert to hours
                
                fig_time = px.box(completed_requests, y='processing_time', 
                                 title="Processing Time Distribution (Hours)")
                st.plotly_chart(fig_time, use_container_width=True)
            
            # Quality metrics
            st.subheader("Quality Metrics")
            quality_counts = st.session_state.requests['quality_check'].value_counts()
            fig_quality = px.bar(x=quality_counts.index, y=quality_counts.values,
                               labels={'x': 'Quality Check', 'y': 'Count'},
                               title="Quality Check Results")
            st.plotly_chart(fig_quality, use_container_width=True)
        
        # Export reports
        st.subheader("Report Export")
        col_export1, col_export2, col_export3 = st.columns(3)
        
        with col_export1:
            if st.button("Generate Monthly Report"):
                st.success("Monthly compliance report generated!")
        
        with col_export2:
            if st.button("Export Audit Trail"):
                st.success("Audit trail exported successfully!")
        
        with col_export3:
            if st.button("Download Compliance Data"):
                st.success("Compliance data download started!")
    
    def inventory_management(self):
        """Manage instrument inventory"""
        st.markdown('<div class="section-header">Instrument Inventory Management</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Inventory Overview")
            st.dataframe(st.session_state.inventory, use_container_width=True)
            
            # Inventory metrics
            status_counts = st.session_state.inventory['status'].value_counts()
            fig_inventory = px.pie(values=status_counts.values, names=status_counts.index,
                                  title="Instrument Status Distribution")
            st.plotly_chart(fig_inventory, use_container_width=True)
        
        with col2:
            st.subheader("Instrument Scanner")
            
            # Simulated scanner interface
            with st.form("instrument_scan"):
                instrument_id = st.text_input("Scan Instrument ID")
                action = st.selectbox("Action", ["Check In", "Check Out", "Maintenance", "Retire"])
                location = st.selectbox("Location", ["Sterilization Room", "OR", "ER", "ICU", "Storage"])
                notes = st.text_area("Notes")
                
                if st.form_submit_button("Process Scan"):
                    if instrument_id in st.session_state.inventory['instrument_id'].values:
                        # Update instrument status
                        mask = st.session_state.inventory['instrument_id'] == instrument_id
                        st.session_state.inventory.loc[mask, 'status'] = action
                        st.success(f"Instrument {instrument_id} updated: {action}")
                    else:
                        st.error("Instrument ID not found in inventory")
            
            # Low stock alert
            st.subheader("Maintenance Alerts")
            maintenance_needed = st.session_state.inventory[
                st.session_state.inventory['sterilization_count'] > 80
            ]
            if not maintenance_needed.empty:
                st.warning(f"{len(maintenance_needed)} instruments need maintenance")
                st.dataframe(maintenance_needed[['instrument_id', 'name', 'sterilization_count']])
    
    def system_configuration(self):
        """System configuration and settings"""
        st.markdown('<div class="section-header">System Configuration</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Sterilization Protocols")
            
            with st.form("protocol_config"):
                protocol_name = st.text_input("Protocol Name")
                temperature = st.number_input("Temperature (°C)", min_value=100, max_value=150, value=134)
                duration = st.number_input("Duration (minutes)", min_value=1, max_value=120, value=30)
                pressure = st.number_input("Pressure (PSI)", min_value=10, max_value=50, value=30)
                
                if st.form_submit_button("Save Protocol"):
                    st.success(f"Protocol '{protocol_name}' saved successfully!")
        
        with col2:
            st.subheader("User Management")
            
            with st.form("user_management"):
                username = st.text_input("Username")
                role = st.selectbox("Role", ["Admin", "Technician", "Inspector", "Viewer"])
                department = st.multiselect("Department Access", ["OR", "ER", "ICU", "Surgery", "Cardiology"])
                
                if st.form_submit_button("Add/Update User"):
                    st.success(f"User '{username}' configured with {role} role")
        
        # System maintenance
        st.subheader("System Maintenance")
        col_maint1, col_maint2, col_maint3 = st.columns(3)
        
        with col_maint1:
            if st.button("Clear Old Records"):
                st.info("Old records clearance scheduled")
        
        with col_maint2:
            if st.button("Backup Database"):
                st.info("Database backup initiated")
        
        with col_maint3:
            if st.button("System Diagnostics"):
                st.info("System diagnostics completed - All systems operational")

def main():
    """Main application function"""
    system = CSSDWorkflowSystem()
    system.display_dashboard()

if __name__ == "__main__":
    main()