import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="MEDIHUB - Mortuary Record Management System",
    page_icon="⚰",
    layout="wide"
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
        background: linear-gradient(135deg, #2c3e50, #34495e);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #7f8c8d;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.6rem;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
        font-weight: bold;
        border-bottom: 2px solid #95a5a6;
        padding-bottom: 0.5rem;
    }
    .kpi-card {
        background: linear-gradient(135deg, #636e72 0%, #2d3436 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1.2rem;
        border-radius: 10px;
        border-left: 5px solid #95a5a6;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .status-stored { background-color: #d4edda; color: #155724; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-released { background-color: #cce7ff; color: #004085; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-pending { background-color: #fff3cd; color: #856404; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-transit { background-color: #ffeaa7; color: #856404; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .storage-occupied { background-color: #e74c3c; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .storage-available { background-color: #27ae60; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .case-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #95a5a6;
    }
    .alert-urgent { background-color: #e74c3c; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
    .alert-warning { background-color: #f39c12; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">⚰ MEDIHUB</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Mortuary Record Management System</div>', unsafe_allow_html=True)

# Sample data generation functions
def generate_cases_data():
    causes = ['Natural Causes', 'Accident', 'Illness', 'Unknown', 'Cardiac Arrest', 'Respiratory Failure']
    storage_types = ['Refrigerated', 'Freezer', 'Temporary', 'Long-term']
    statuses = ['Stored', 'Released', 'Pending Release', 'In Transit']
    
    cases = []
    for i in range(50):
        admission_date = datetime.now() - timedelta(days=np.random.randint(1, 30))
        release_date = admission_date + timedelta(days=np.random.randint(1, 14)) if np.random.random() > 0.7 else None
        cases.append({
            'Case_ID': f'CASE-{1000 + i}',
            'Deceased_Name': f'Deceased {i}',
            'Age': np.random.randint(1, 95),
            'Gender': np.random.choice(['Male', 'Female']),
            'Date_of_Death': admission_date - timedelta(days=np.random.randint(0, 3)),
            'Date_of_Admission': admission_date,
            'Date_of_Release': release_date,
            'Cause_of_Death': np.random.choice(causes),
            'Storage_Type': np.random.choice(storage_types),
            'Storage_Unit': f'Unit-{np.random.randint(1, 20)}',
            'Storage_Slot': f'Slot-{np.random.randint(1, 50)}',
            'Status': np.random.choice(statuses, p=[0.5, 0.2, 0.2, 0.1]),
            'Next_of_Kin': f'Relative {i}',
            'Contact_Number': f'555-{np.random.randint(1000, 9999)}',
            'Authorized_By': np.random.choice(['Dr. Smith', 'Dr. Johnson', 'Dr. Brown']),
            'Release_Authorized_By': np.random.choice(['Dr. Wilson', 'Dr. Davis', '']) if release_date else ''
        })
    return pd.DataFrame(cases)

def generate_storage_data():
    units = [f'Unit-{i}' for i in range(1, 21)]
    storage_data = []
    for unit in units:
        capacity = np.random.randint(20, 50)
        occupied = np.random.randint(5, capacity-5)
        storage_data.append({
            'Storage_Unit': unit,
            'Storage_Type': np.random.choice(['Refrigerated', 'Freezer', 'Temporary']),
            'Capacity': capacity,
            'Occupied': occupied,
            'Available': capacity - occupied,
            'Utilization_Rate': (occupied / capacity) * 100,
            'Temperature': np.random.uniform(-20, 4),
            'Last_Maintenance': datetime.now() - timedelta(days=np.random.randint(1, 90))
        })
    return pd.DataFrame(storage_data)

def generate_chain_of_custody():
    actions = ['Admission', 'Storage Assignment', 'Inspection', 'Release Preparation', 'Release', 'Transfer']
    cases_df = generate_cases_data()
    custody_logs = []
    for _, case in cases_df.iterrows():
        log_count = np.random.randint(2, 6)
        for i in range(log_count):
            action_date = case['Date_of_Admission'] + timedelta(hours=np.random.randint(1, 24*log_count))
            custody_logs.append({
                'Case_ID': case['Case_ID'],
                'Action': np.random.choice(actions),
                'Action_Date': action_date,
                'Performed_By': np.random.choice(['Staff A', 'Staff B', 'Staff C', 'Dr. Smith']),
                'Location': np.random.choice(['Main Storage', 'Processing Room', 'Release Area']),
                'Notes': f'{np.random.choice(["Routine", "Scheduled", "Emergency"])} action performed'
            })
    return pd.DataFrame(custody_logs)

# Load sample data
cases_data = generate_cases_data()
storage_data = generate_storage_data()
custody_data = generate_chain_of_custody()

# Calculate KPIs
def calculate_mortuary_kpis():
    total_cases = len(cases_data)
    stored_cases = len(cases_data[cases_data['Status'] == 'Stored'])
    released_cases = len(cases_data[cases_data['Status'] == 'Released'])
    pending_release = len(cases_data[cases_data['Status'] == 'Pending Release'])
    
    total_capacity = storage_data['Capacity'].sum()
    total_occupied = storage_data['Occupied'].sum()
    utilization_rate = (total_occupied / total_capacity) * 100
    
    # Calculate average storage duration
    released_cases_with_dates = cases_data[cases_data['Date_of_Release'].notna()]
    if not released_cases_with_dates.empty:
        avg_storage_days = (released_cases_with_dates['Date_of_Release'] - released_cases_with_dates['Date_of_Admission']).dt.days.mean()
    else:
        avg_storage_days = 0
    
    return {
        'Total_Cases': total_cases,
        'Currently_Stored': stored_cases,
        'Released_Cases': released_cases,
        'Pending_Release': pending_release,
        'Storage_Utilization': utilization_rate,
        'Total_Capacity': total_capacity,
        'Total_Occupied': total_occupied,
        'Avg_Storage_Days': avg_storage_days
    }

mortuary_kpis = calculate_mortuary_kpis()

# Sidebar for navigation
st.sidebar.title("🔧 Navigation")
section = st.sidebar.radio("Select Section:", [
    "📊 Dashboard Overview",
    "📝 Case Registration", 
    "🗄 Storage Management",
    "📋 Chain of Custody",
    "📄 Document Generation",
    "📈 Reports & Analytics",
    "⚙ System Configuration"
])

# Filters
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Filters")

date_range = st.sidebar.date_input(
    "Date Range:",
    [datetime.now() - timedelta(days=30), datetime.now()]
)

status_filter = st.sidebar.multiselect(
    "Case Status:",
    cases_data['Status'].unique(),
    default=cases_data['Status'].unique()
)

storage_type_filter = st.sidebar.multiselect(
    "Storage Type:",
    storage_data['Storage_Type'].unique(),
    default=storage_data['Storage_Type'].unique()
)

# Apply filters
if status_filter:
    cases_data = cases_data[cases_data['Status'].isin(status_filter)]

if storage_type_filter:
    storage_data = storage_data[storage_data['Storage_Type'].isin(storage_type_filter)]

if len(date_range) == 2:
    start_date, end_date = date_range
    cases_data = cases_data[
        (cases_data['Date_of_Admission'] >= pd.to_datetime(start_date)) & 
        (cases_data['Date_of_Admission'] <= pd.to_datetime(end_date))
    ]

# Main application logic
if section == "📊 Dashboard Overview":
    st.markdown('<div class="section-header">📊 Mortuary Management Dashboard</div>', unsafe_allow_html=True)
    
    # Top Level KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>📋 Total Cases</h3>
            <h2>{mortuary_kpis["Total_Cases"]}</h2>
            <p>±5 from last week</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>⚰ Currently Stored</h3>
            <h2>{mortuary_kpis["Currently_Stored"]}</h2>
            <p>±3 from last week</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>📤 Released Cases</h3>
            <h2>{mortuary_kpis["Released_Cases"]}</h2>
            <p>±2 from last week</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>🗄 Storage Utilization</h3>
            <h2>{mortuary_kpis["Storage_Utilization"]:.1f}%</h2>
            <p>±4.2% from last week</p>
        </div>
        ''', unsafe_allow_html=True)
    
    # Second Row Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Pending Release", mortuary_kpis['Pending_Release'], "+1")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Capacity", mortuary_kpis['Total_Capacity'])
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Occupied Slots", mortuary_kpis['Total_Occupied'])
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Avg Storage Days", f"{mortuary_kpis['Avg_Storage_Days']:.1f}", "-0.5")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Case Status Distribution")
        status_counts = cases_data['Status'].value_counts()
        fig = px.pie(values=status_counts.values, names=status_counts.index,
                    title='Case Status Distribution')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🌡 Storage Utilization by Unit")
        fig = px.bar(storage_data, x='Storage_Unit', y='Utilization_Rate',
                    color='Storage_Type',
                    title='Storage Unit Utilization Rates')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Alerts and Notifications
    st.subheader("🚨 Alerts & Notifications")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # High utilization alerts
        high_utilization = storage_data[storage_data['Utilization_Rate'] > 85]
        if not high_utilization.empty:
            for _, unit in high_utilization.iterrows():
                st.markdown(f'<div class="alert-urgent">High utilization: {unit["Storage_Unit"]} - {unit["Utilization_Rate"]:.1f}%</div>', unsafe_allow_html=True)
        
        # Maintenance alerts
        due_maintenance = storage_data[storage_data['Last_Maintenance'] < datetime.now() - timedelta(days=60)]
        if not due_maintenance.empty:
            for _, unit in due_maintenance.iterrows():
                st.markdown(f'<div class="alert-warning">Maintenance due: {unit["Storage_Unit"]}</div>', unsafe_allow_html=True)
    
    with col2:
        # Long-storage alerts
        long_storage_cases = cases_data[
            (cases_data['Status'] == 'Stored') & 
            ((datetime.now() - cases_data['Date_of_Admission']).dt.days > 14)
        ]
        if not long_storage_cases.empty:
            for _, case in long_storage_cases.head(3).iterrows():
                days_stored = (datetime.now() - case['Date_of_Admission']).days
                st.markdown(f'<div class="alert-warning">Long storage: {case["Case_ID"]} - {days_stored} days</div>', unsafe_allow_html=True)
    
    with col3:
        # Pending release alerts
        pending_releases = cases_data[cases_data['Status'] == 'Pending Release']
        if not pending_releases.empty:
            for _, case in pending_releases.head(3).iterrows():
                st.markdown(f'<div class="alert-warning">Pending release: {case["Case_ID"]}</div>', unsafe_allow_html=True)

elif section == "📝 Case Registration":
    st.markdown('<div class="section-header">📝 Case Registration & Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Case Database")
        
        # Display cases with status badges
        for _, case in cases_data.head(10).iterrows():
            with st.container():
                col1, col2, col3 = st.columns([1, 2, 1])
                with col1:
                    st.write(f"{case['Case_ID']}")
                    st.write(case['Deceased_Name'])
                with col2:
                    st.write(f"Age: {case['Age']} | Gender: {case['Gender']}")
                    st.write(f"Admission: {case['Date_of_Admission'].strftime('%Y-%m-%d')}")
                    st.write(f"Cause: {case['Cause_of_Death']}")
                with col3:
                    status_class = case['Status'].lower().replace(' ', '-')
                    st.markdown(f'<div class="status-{status_class}">{case["Status"]}</div>', unsafe_allow_html=True)
                    st.write(f"Storage: {case['Storage_Unit']}")
                st.divider()
    
    with col2:
        st.subheader("Register New Case")
        with st.form("case_registration"):
            deceased_name = st.text_input("Deceased Name")
            age = st.number_input("Age", min_value=0, max_value=120)
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            date_of_death = st.date_input("Date of Death")
            cause_of_death = st.selectbox("Cause of Death", 
                                        ["Natural Causes", "Accident", "Illness", "Unknown", "Cardiac Arrest", "Respiratory Failure"])
            next_of_kin = st.text_input("Next of Kin")
            contact_number = st.text_input("Contact Number")
            authorized_by = st.selectbox("Authorized By", ["Dr. Smith", "Dr. Johnson", "Dr. Brown", "Dr. Wilson"])
            
            if st.form_submit_button("Register Case"):
                # Auto-assign storage
                available_storage = storage_data[storage_data['Available'] > 0].iloc[0]
                st.success(f"Case registered successfully! Assigned to {available_storage['Storage_Unit']}")

elif section == "🗄 Storage Management":
    st.markdown('<div class="section-header">🗄 Storage Allocation & Optimization</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Storage Unit Status")
        
        for _, unit in storage_data.iterrows():
            with st.container():
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.write(f"{unit['Storage_Unit']}")
                    st.write(f"Type: {unit['Storage_Type']}")
                    st.write(f"Temperature: {unit['Temperature']:.1f}°C")
                with col2:
                    st.write(f"Capacity: {unit['Capacity']}")
                    st.write(f"Occupied: {unit['Occupied']}")
                    st.write(f"Available: {unit['Available']}")
                with col3:
                    utilization_class = "storage-occupied" if unit['Utilization_Rate'] > 80 else "storage-available"
                    st.markdown(f'<div class="{utilization_class}">{unit["Utilization_Rate"]:.1f}%</div>', unsafe_allow_html=True)
                st.progress(unit['Utilization_Rate'] / 100)
                st.divider()
    
    with col2:
        st.subheader("Storage Optimization")
        
        # Storage allocation suggestions
        st.info("💡 Storage Optimization Suggestions:")
        
        # Find underutilized units
        underutilized = storage_data[storage_data['Utilization_Rate'] < 50]
        if not underutilized.empty:
            st.write("*Underutilized Units:*")
            for _, unit in underutilized.iterrows():
                st.write(f"- {unit['Storage_Unit']}: {unit['Utilization_Rate']:.1f}% utilization")
        
        # Find overutilized units
        overutilized = storage_data[storage_data['Utilization_Rate'] > 85]
        if not overutilized.empty:
            st.write("*High Utilization Units:*")
            for _, unit in overutilized.iterrows():
                st.write(f"- {unit['Storage_Unit']}: {unit['Utilization_Rate']:.1f}% utilization")
        
        # Manual storage assignment
        st.subheader("Manual Storage Assignment")
        available_cases = cases_data[cases_data['Status'] == 'Pending Release']
        selected_case = st.selectbox("Select Case", available_cases['Case_ID'].head(5))
        available_units = storage_data[storage_data['Available'] > 0]['Storage_Unit'].tolist()
        selected_unit = st.selectbox("Assign to Unit", available_units)
        
        if st.button("Assign Storage"):
            st.success(f"Case {selected_case} assigned to {selected_unit}")

elif section == "📋 Chain of Custody":
    st.markdown('<div class="section-header">📋 Chain of Custody Tracking</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Custody Log")
        st.dataframe(custody_data.sort_values('Action_Date', ascending=False), use_container_width=True)
    
    with col2:
        st.subheader("Add Custody Entry")
        with st.form("custody_entry"):
            case_id = st.selectbox("Case ID", cases_data['Case_ID'].head(10))
            action = st.selectbox("Action", 
                                ['Admission', 'Storage Assignment', 'Inspection', 'Release Preparation', 'Release', 'Transfer'])
            performed_by = st.selectbox("Performed By", 
                                      ['Staff A', 'Staff B', 'Staff C', 'Dr. Smith', 'Dr. Johnson'])
            location = st.selectbox("Location", 
                                  ['Main Storage', 'Processing Room', 'Release Area', 'Transfer Vehicle'])
            notes = st.text_area("Notes")
            
            if st.form_submit_button("Log Action"):
                st.success("Custody action logged successfully!")
    
    # Custody visualization
    st.subheader("Case Timeline")
    selected_case_timeline = st.selectbox("Select Case for Timeline", cases_data['Case_ID'].head(5))
    if selected_case_timeline:
        case_timeline = custody_data[custody_data['Case_ID'] == selected_case_timeline].sort_values('Action_Date')
        
        if not case_timeline.empty:
            fig = px.timeline(case_timeline, x_start="Action_Date", x_end="Action_Date", y="Action",
                             color="Action", title=f"Timeline for {selected_case_timeline}")
            fig.update_yaxes(autorange="reversed")
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)

elif section == "📄 Document Generation":
    st.markdown('<div class="section-header">📄 Document Generation</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Documents")
        document_type = st.selectbox("Document Type", [
            "Death Certificate",
            "Release Authorization",
            "Storage Receipt",
            "Chain of Custody Report",
            "Compliance Report"
        ])
        
        selected_case_doc = st.selectbox("Select Case", cases_data['Case_ID'].head(10))
        
        if selected_case_doc:
            case_details = cases_data[cases_data['Case_ID'] == selected_case_doc].iloc[0]
            
            if st.button("Generate Document"):
                st.success(f"{document_type} generated for {selected_case_doc}")
                
                # Display sample document
                st.subheader(f"Sample {document_type}")
                st.write(f"*Case ID:* {case_details['Case_ID']}")
                st.write(f"*Deceased Name:* {case_details['Deceased_Name']}")
                st.write(f"*Date of Death:* {case_details['Date_of_Death'].strftime('%Y-%m-%d')}")
                st.write(f"*Cause of Death:* {case_details['Cause_of_Death']}")
                st.write(f"*Authorized By:* {case_details['Authorized_By']}")
                st.write(f"*Generated Date:* {datetime.now().strftime('%Y-%m-%d %H:%M')}")
                
                # Download button
                doc_content = f"""
                {document_type}
                Case ID: {case_details['Case_ID']}
                Deceased Name: {case_details['Deceased_Name']}
                Date of Death: {case_details['Date_of_Death'].strftime('%Y-%m-%d')}
                Cause of Death: {case_details['Cause_of_Death']}
                Authorized By: {case_details['Authorized_By']}
                Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
                """
                
                st.download_button(
                    label="Download Document",
                    data=doc_content,
                    file_name=f"{document_type.replace(' ', '')}{selected_case_doc}.txt",
                    mime="text/plain"
                )
    
    with col2:
        st.subheader("Bulk Document Generation")
        st.info("Generate documents for multiple cases")
        
        selected_cases = st.multiselect("Select Cases", cases_data['Case_ID'].head(15))
        bulk_doc_type = st.selectbox("Document Type for Bulk", [
            "Death Certificate",
            "Release Authorization",
            "Storage Receipt"
        ])
        
        if st.button("Generate Bulk Documents") and selected_cases:
            st.success(f"Generated {bulk_doc_type} for {len(selected_cases)} cases")
            
            # Create bulk download
            bulk_content = f"Bulk {bulk_doc_type} Generation\n"
            bulk_content += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
            bulk_content += "="*50 + "\n"
            
            for case_id in selected_cases:
                case_details = cases_data[cases_data['Case_ID'] == case_id].iloc[0]
                bulk_content += f"\nCase: {case_id} | Name: {case_details['Deceased_Name']}\n"
            
            st.download_button(
                label="Download Bulk Documents Summary",
                data=bulk_content,
                file_name=f"Bulk_{bulk_doc_type.replace(' ', '')}{datetime.now().strftime('%Y%m%d')}.txt",
                mime="text/plain"
            )

elif section == "📈 Reports & Analytics":
    st.markdown('<div class="section-header">📈 Reports & Analytics</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Compliance Reports")
        report_type = st.selectbox("Report Type", [
            "Monthly Activity Report",
            "Storage Utilization Report",
            "Chain of Custody Audit",
            "Release Authorization Report",
            "Compliance Summary Report"
        ])
        
        report_period = st.selectbox("Report Period", [
            "Last 7 Days", "Last 30 Days", "Last Quarter", "Last Year", "Custom Range"
        ])
        
        if st.button("Generate Report"):
            with st.spinner("Generating report..."):
                import time
                time.sleep(2)
                st.success("Report generated successfully!")
                
                # Sample report data
                report_data = pd.DataFrame({
                    'Metric': ['Total Cases', 'Storage Utilization', 'Avg Processing Time', 
                              'Compliance Rate', 'Documentation Complete'],
                    'Value': [mortuary_kpis['Total_Cases'], f"{mortuary_kpis['Storage_Utilization']:.1f}%",
                             f"{mortuary_kpis['Avg_Storage_Days']:.1f} days", "98.2%", "95.7%"],
                    'Status': ['✅', '⚠', '✅', '✅', '✅']
                })
                
                st.dataframe(report_data, use_container_width=True)
    
    with col2:
        st.subheader("Analytics Dashboard")
        
        # Case trends
        daily_cases = cases_data.groupby(pd.Grouper(key='Date_of_Admission', freq='D')).size().reset_index(name='Count')
        fig = px.line(daily_cases, x='Date_of_Admission', y='Count',
                     title='Daily Case Admissions')
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
        
        # Cause of death analysis
        cause_counts = cases_data['Cause_of_Death'].value_counts()
        fig = px.bar(x=cause_counts.index, y=cause_counts.values,
                    title='Cases by Cause of Death')
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)

elif section == "⚙ System Configuration":
    st.markdown('<div class="section-header">⚙ System Configuration</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Storage Configuration")
        auto_assign_storage = st.checkbox("Enable Auto Storage Assignment", value=True)
        max_storage_days = st.number_input("Maximum Storage Days", value=30)
        temp_alert_threshold = st.number_input("Temperature Alert Threshold (°C)", value=5.0)
        
        if st.button("Save Storage Settings"):
            st.success("Storage settings updated successfully!")
    
    with col2:
        st.subheader("Document Settings")
        auto_generate_certificates = st.checkbox("Auto-generate Death Certificates", value=True)
        require_digital_signatures = st.checkbox("Require Digital Signatures", value=True)
        retention_period = st.number_input("Record Retention Period (Years)", value=7)
        
        if st.button("Save Document Settings"):
            st.success("Document settings updated successfully!")

# Footer
st.markdown("---")
st.markdown("*MEDIATION - Mortuary Record Management System* | Comprehensive case registration, storage optimization, and compliance reporting")

# Data export in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("📤 Data Export")
if st.sidebar.button("Export Current Data"):
    csv = cases_data.to_csv(index=False)
    st.sidebar.download_button(
        label="Download Cases Data",
        data=csv,
        file_name=f"mortuary_cases_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv"
    )