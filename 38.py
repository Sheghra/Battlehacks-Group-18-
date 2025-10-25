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
    page_title="IT Management Module - ITSM",
    page_icon="🖥",
    layout="wide"
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        color: #1a5276;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
        background: linear-gradient(135deg, #1a5276, #3498db);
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
        border-bottom: 2px solid #3498db;
        padding-bottom: 0.5rem;
    }
    .kpi-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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
        border-left: 5px solid #3498db;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .priority-critical { background-color: #e74c3c; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .priority-high { background-color: #e67e22; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .priority-medium { background-color: #f39c12; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .priority-low { background-color: #27ae60; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-open { background-color: #e74c3c; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-in-progress { background-color: #3498db; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-resolved { background-color: #27ae60; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-closed { background-color: #95a5a6; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .sla-breached { background-color: #e74c3c; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .sla-warning { background-color: #f39c12; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .sla-ok { background-color: #27ae60; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .ticket-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #3498db;
    }
    .alert-critical { background-color: #e74c3c; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
    .alert-warning { background-color: #f39c12; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
    .alert-info { background-color: #3498db; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🖥 IT Management Module</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">IT Service Management with Auto-Prioritization & Resolution Tracking</div>', unsafe_allow_html=True)

# Sample data generation functions
def generate_tickets_data():
    categories = ['Hardware', 'Software', 'Network', 'Security', 'Email', 'Access', 'Server', 'Database']
    priorities = ['Low', 'Medium', 'High', 'Critical']
    statuses = ['Open', 'In Progress', 'Resolved', 'Closed']
    channels = ['Email', 'Portal', 'Phone', 'Chat', 'Auto-Detected']
    assignees = ['IT Support A', 'IT Support B', 'Network Team', 'Security Team', 'SysAdmin', 'Unassigned']
    
    tickets = []
    for i in range(100):
        created_date = datetime.now() - timedelta(days=np.random.randint(1, 60))
        resolved_date = created_date + timedelta(hours=np.random.randint(1, 72)) if np.random.random() > 0.3 else None
        sla_breached = np.random.random() > 0.7
        
        tickets.append({
            'Ticket_ID': f'TKT-{5000 + i}',
            'Title': f'Issue with {np.random.choice(["Computer", "Network", "Software", "Access", "Server"])}',
            'Category': np.random.choice(categories),
            'Priority': np.random.choice(priorities, p=[0.3, 0.4, 0.2, 0.1]),
            'Status': np.random.choice(statuses, p=[0.2, 0.3, 0.3, 0.2]),
            'Channel': np.random.choice(channels, p=[0.25, 0.2, 0.2, 0.15, 0.2]),
            'Requester': f'User {np.random.randint(1, 50)}',
            'Assignee': np.random.choice(assignees),
            'Created_Date': created_date,
            'Resolved_Date': resolved_date,
            'SLA_Status': 'Breached' if sla_breached else 'Within SLA',
            'Resolution_Time_Minutes': np.random.randint(30, 480),
            'Description': f'Detailed description of issue {5000 + i}',
            'Department': np.random.choice(['Sales', 'Marketing', 'HR', 'Finance', 'IT', 'Operations'])
        })
    return pd.DataFrame(tickets)

def generate_assets_data():
    asset_types = ['Laptop', 'Desktop', 'Server', 'Network Switch', 'Router', 'Printer', 'Mobile Device']
    statuses = ['Operational', 'Under Maintenance', 'Retired', 'Faulty']
    
    assets = []
    for i in range(50):
        assets.append({
            'Asset_ID': f'AST-{1000 + i}',
            'Asset_Name': f'{np.random.choice(asset_types)} {i}',
            'Asset_Type': np.random.choice(asset_types),
            'Status': np.random.choice(statuses, p=[0.7, 0.1, 0.1, 0.1]),
            'Owner': f'User {np.random.randint(1, 30)}',
            'Department': np.random.choice(['Sales', 'Marketing', 'HR', 'Finance', 'IT']),
            'Last_Maintenance': datetime.now() - timedelta(days=np.random.randint(1, 365)),
            'Next_Maintenance': datetime.now() + timedelta(days=np.random.randint(30, 180)),
            'Warranty_Expiry': datetime.now() + timedelta(days=np.random.randint(100, 1000))
        })
    return pd.DataFrame(assets)

def generate_sla_data():
    months = pd.date_range(start='2023-01-01', end=datetime.now(), freq='M')
    return pd.DataFrame({
        'Month': months,
        'Total_Tickets': np.random.randint(150, 300, len(months)),
        'Resolved_Within_SLA': np.random.randint(120, 280, len(months)),
        'SLA_Compliance_Rate': np.random.uniform(85, 98, len(months)),
        'Avg_Resolution_Time_Minutes': np.random.uniform(120, 360, len(months)),
        'First_Contact_Resolution_Rate': np.random.uniform(70, 90, len(months))
    })

def generate_incident_data():
    incident_types = ['Network Outage', 'Server Down', 'Security Breach', 'Application Crash', 'Database Issue']
    severities = ['Low', 'Medium', 'High', 'Critical']
    
    incidents = []
    for i in range(20):
        detected_date = datetime.now() - timedelta(hours=np.random.randint(1, 72))
        incidents.append({
            'Incident_ID': f'INC-{2000 + i}',
            'Type': np.random.choice(incident_types),
            'Severity': np.random.choice(severities, p=[0.3, 0.4, 0.2, 0.1]),
            'Detected_Date': detected_date,
            'Auto_Detected': np.random.choice([True, False], p=[0.6, 0.4]),
            'Status': np.random.choice(['Detected', 'Investigating', 'Resolved']),
            'Affected_Users': np.random.randint(5, 100),
            'Resolution_Time_Minutes': np.random.randint(60, 480)
        })
    return pd.DataFrame(incidents)

# Load sample data
tickets_data = generate_tickets_data()
assets_data = generate_assets_data()
sla_data = generate_sla_data()
incident_data = generate_incident_data()

# Calculate KPIs
def calculate_itsm_kpis():
    total_tickets = len(tickets_data)
    open_tickets = len(tickets_data[tickets_data['Status'].isin(['Open', 'In Progress'])])
    resolved_tickets = len(tickets_data[tickets_data['Status'].isin(['Resolved', 'Closed'])])
    sla_breached = len(tickets_data[tickets_data['SLA_Status'] == 'Breached'])
    avg_resolution_time = tickets_data['Resolution_Time_Minutes'].mean()
    
    # Auto-detection rate
    auto_detected = len(incident_data[incident_data['Auto_Detected'] == True])
    total_incidents = len(incident_data)
    auto_detection_rate = (auto_detected / total_incidents) * 100 if total_incidents > 0 else 0
    
    return {
        'Total_Tickets': total_tickets,
        'Open_Tickets': open_tickets,
        'Resolved_Tickets': resolved_tickets,
        'SLA_Breached': sla_breached,
        'SLA_Compliance_Rate': ((total_tickets - sla_breached) / total_tickets) * 100,
        'Avg_Resolution_Time_Minutes': avg_resolution_time,
        'Auto_Detection_Rate': auto_detection_rate,
        'Critical_Tickets': len(tickets_data[tickets_data['Priority'] == 'Critical'])
    }

itsm_kpis = calculate_itsm_kpis()

# Sidebar for navigation
st.sidebar.title("🔧 Navigation")
section = st.sidebar.radio("Select Section:", [
    "📊 Dashboard Overview",
    "🎫 Ticket Management", 
    "🖥 Asset Management",
    "🚨 Incident Management",
    "⏱ SLA Monitoring",
    "📈 Analytics & Reports",
    "⚙ System Configuration"
])

# Filters
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Filters")

date_range = st.sidebar.date_input(
    "Date Range:",
    [datetime.now() - timedelta(days=30), datetime.now()]
)

priority_filter = st.sidebar.multiselect(
    "Priority:",
    tickets_data['Priority'].unique(),
    default=tickets_data['Priority'].unique()
)

status_filter = st.sidebar.multiselect(
    "Status:",
    tickets_data['Status'].unique(),
    default=tickets_data['Status'].unique()
)

# Apply filters
if priority_filter:
    tickets_data = tickets_data[tickets_data['Priority'].isin(priority_filter)]

if status_filter:
    tickets_data = tickets_data[tickets_data['Status'].isin(status_filter)]

if len(date_range) == 2:
    start_date, end_date = date_range
    tickets_data = tickets_data[
        (tickets_data['Created_Date'] >= pd.to_datetime(start_date)) & 
        (tickets_data['Created_Date'] <= pd.to_datetime(end_date))
    ]

# Main application logic
if section == "📊 Dashboard Overview":
    st.markdown('<div class="section-header">📊 IT Service Management Dashboard</div>', unsafe_allow_html=True)
    
    # Top Level KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>🎫 Total Tickets</h3>
            <h2>{itsm_kpis["Total_Tickets"]}</h2>
            <p>±8 from last week</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>⏳ Open Tickets</h3>
            <h2>{itsm_kpis["Open_Tickets"]}</h2>
            <p>±3 from last week</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>✅ SLA Compliance</h3>
            <h2>{itsm_kpis["SLA_Compliance_Rate"]:.1f}%</h2>
            <p>±2.1% from last week</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>🤖 Auto Detection</h3>
            <h2>{itsm_kpis["Auto_Detection_Rate"]:.1f}%</h2>
            <p>±5.2% from last week</p>
        </div>
        ''', unsafe_allow_html=True)
    
    # Second Row Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Avg Resolution Time", f"{itsm_kpis['Avg_Resolution_Time_Minutes']:.0f} min", "-15 min")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Critical Tickets", itsm_kpis['Critical_Tickets'], "+2")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("SLA Breaches", itsm_kpis['SLA_Breached'], "-3")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Resolved Tickets", itsm_kpis['Resolved_Tickets'], "+12")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Tickets by Priority")
        priority_counts = tickets_data['Priority'].value_counts()
        fig = px.pie(values=priority_counts.values, names=priority_counts.index,
                    title='Ticket Distribution by Priority')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📈 Ticket Trends")
        daily_tickets = tickets_data.groupby(pd.Grouper(key='Created_Date', freq='D')).size().reset_index(name='Count')
        fig = px.line(daily_tickets, x='Created_Date', y='Count', 
                     title='Daily Ticket Volume')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Alerts and Notifications
    st.subheader("🚨 Critical Alerts & Notifications")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # SLA breach alerts
        sla_breaches = tickets_data[tickets_data['SLA_Status'] == 'Breached']
        if not sla_breaches.empty:
            for _, ticket in sla_breaches.head(3).iterrows():
                st.markdown(f'<div class="alert-critical">SLA Breach: {ticket["Ticket_ID"]} - {ticket["Priority"]}</div>', unsafe_allow_html=True)
        
        # Critical tickets
        critical_tickets = tickets_data[tickets_data['Priority'] == 'Critical']
        if not critical_tickets.empty:
            for _, ticket in critical_tickets.head(2).iterrows():
                st.markdown(f'<div class="alert-critical">Critical: {ticket["Ticket_ID"]} - {ticket["Category"]}</div>', unsafe_allow_html=True)
    
    with col2:
        # Asset maintenance alerts
        due_maintenance = assets_data[assets_data['Next_Maintenance'] <= datetime.now() + timedelta(days=7)]
        if not due_maintenance.empty:
            for _, asset in due_maintenance.head(3).iterrows():
                days_until = (asset['Next_Maintenance'] - datetime.now()).days
                st.markdown(f'<div class="alert-warning">Maintenance: {asset["Asset_Name"]} in {days_until} days</div>', unsafe_allow_html=True)
    
    with col3:
        # Incident alerts
        active_incidents = incident_data[incident_data['Status'] != 'Resolved']
        if not active_incidents.empty:
            for _, incident in active_incidents.head(3).iterrows():
                st.markdown(f'<div class="alert-warning">Incident: {incident["Incident_ID"]} - {incident["Type"]}</div>', unsafe_allow_html=True)

elif section == "🎫 Ticket Management":
    st.markdown('<div class="section-header">🎫 Ticket Management & Auto-Assignment</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Ticket Queue")
        
        # Display tickets with priority badges
        for _, ticket in tickets_data.head(10).iterrows():
            with st.container():
                col1, col2, col3 = st.columns([1, 2, 1])
                with col1:
                    st.write(f"{ticket['Ticket_ID']}")
                    st.write(f"Via: {ticket['Channel']}")
                with col2:
                    st.write(f"{ticket['Title']}")
                    st.write(f"Category: {ticket['Category']} | Requester: {ticket['Requester']}")
                    st.write(f"Created: {ticket['Created_Date'].strftime('%Y-%m-%d %H:%M')}")
                with col3:
                    priority_class = f"priority-{ticket['Priority'].lower()}"
                    status_class = f"status-{ticket['Status'].lower().replace(' ', '-')}"
                    st.markdown(f'<div class="{priority_class}">{ticket["Priority"]}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="{status_class}">{ticket["Status"]}</div>', unsafe_allow_html=True)
                    st.write(f"Assignee: {ticket['Assignee']}")
                st.divider()
    
    with col2:
        st.subheader("Create New Ticket")
        with st.form("ticket_creation"):
            title = st.text_input("Ticket Title")
            category = st.selectbox("Category", 
                                  ['Hardware', 'Software', 'Network', 'Security', 'Email', 'Access', 'Server', 'Database'])
            priority = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
            description = st.text_area("Description")
            requester = st.text_input("Requester")
            channel = st.selectbox("Channel", ["Email", "Portal", "Phone", "Chat"])
            
            if st.form_submit_button("Create Ticket"):
                # Auto-assignment logic
                if category in ['Network', 'Server']:
                    auto_assignee = 'Network Team'
                elif category == 'Security':
                    auto_assignee = 'Security Team'
                elif category in ['Hardware', 'Software']:
                    auto_assignee = 'IT Support A'
                else:
                    auto_assignee = 'IT Support B'
                
                st.success(f"Ticket created successfully! Auto-assigned to: {auto_assignee}")
        
        # Quick actions
        st.subheader("Quick Actions")
        if st.button("🔄 Run Auto-Assignment"):
            st.info("Auto-assignment completed: 5 tickets reassigned based on workload")
        
        if st.button("📊 Update Priorities"):
            st.info("Ticket priorities updated based on AI classification")

elif section == "🖥 Asset Management":
    st.markdown('<div class="section-header">🖥 IT Asset Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Asset Inventory")
        
        for _, asset in assets_data.head(10).iterrows():
            with st.container():
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.write(f"{asset['Asset_Name']}")
                    st.write(f"ID: {asset['Asset_ID']} | Type: {asset['Asset_Type']}")
                    st.write(f"Owner: {asset['Owner']} | Dept: {asset['Department']}")
                with col2:
                    status_color = "status-resolved" if asset['Status'] == 'Operational' else "status-in-progress"
                    st.markdown(f'<div class="{status_color}">{asset["Status"]}</div>', unsafe_allow_html=True)
                with col3:
                    next_maintenance = (asset['Next_Maintenance'] - datetime.now()).days
                    if next_maintenance <= 30:
                        st.markdown(f'<div class="alert-warning">{next_maintenance}d</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="sla-ok">{next_maintenance}d</div>', unsafe_allow_html=True)
                st.divider()
    
    with col2:
        st.subheader("Asset Status Overview")
        
        # Asset status distribution
        status_counts = assets_data['Status'].value_counts()
        fig = px.pie(values=status_counts.values, names=status_counts.index,
                    title='Asset Status Distribution')
        st.plotly_chart(fig, use_container_width=True)
        
        # Asset type distribution
        type_counts = assets_data['Asset_Type'].value_counts()
        fig = px.bar(x=type_counts.index, y=type_counts.values,
                    title='Assets by Type')
        st.plotly_chart(fig, use_container_width=True)

elif section == "🚨 Incident Management":
    st.markdown('<div class="section-header">🚨 Incident Management & Auto-Detection</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Active Incidents")
        st.dataframe(incident_data, use_container_width=True)
    
    with col2:
        st.subheader("Incident Statistics")
        
        incident_stats = {
            'Total Incidents': len(incident_data),
            'Auto-Detected': len(incident_data[incident_data['Auto_Detected'] == True]),
            'Critical Severity': len(incident_data[incident_data['Severity'] == 'Critical']),
            'Active Incidents': len(incident_data[incident_data['Status'] != 'Resolved']),
            'Avg Resolution Time': f"{incident_data['Resolution_Time_Minutes'].mean():.0f} min"
        }
        
        for stat, value in incident_stats.items():
            st.metric(stat, value)
        
        # Manual incident creation
        st.subheader("Report Incident")
        with st.form("incident_report"):
            incident_type = st.selectbox("Incident Type", 
                                       ['Network Outage', 'Server Down', 'Security Breach', 'Application Crash', 'Database Issue'])
            severity = st.selectbox("Severity", ["Low", "Medium", "High", "Critical"])
            description = st.text_area("Incident Description")
            
            if st.form_submit_button("Create Incident"):
                st.success("Incident reported and auto-assigned to appropriate team!")

elif section == "⏱ SLA Monitoring":
    st.markdown('<div class="section-header">⏱ SLA Monitoring & Compliance</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("SLA Performance")
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=sla_data['Month'], y=sla_data['SLA_Compliance_Rate'], 
                               name='SLA Compliance Rate', line=dict(color='#27ae60')))
        fig.add_trace(go.Scatter(x=sla_data['Month'], y=sla_data['First_Contact_Resolution_Rate'], 
                               name='First Contact Resolution', line=dict(color='#3498db')))
        fig.update_layout(title='SLA Performance Trends', height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Current SLA Status")
        
        # SLA metrics
        current_sla = sla_data.iloc[-1]
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("SLA Compliance", f"{current_sla['SLA_Compliance_Rate']:.1f}%")
            st.metric("Avg Resolution Time", f"{current_sla['Avg_Resolution_Time_Minutes']:.0f} min")
        
        with col2:
            st.metric("First Contact Resolution", f"{current_sla['First_Contact_Resolution_Rate']:.1f}%")
            st.metric("Total Tickets", current_sla['Total_Tickets'])
    
    # SLA breach analysis
    st.subheader("SLA Breach Analysis")
    breach_analysis = tickets_data.groupby('Category').agg({
        'Ticket_ID': 'count',
        'SLA_Status': lambda x: (x == 'Breached').sum()
    }).reset_index()
    breach_analysis['Breach_Rate'] = (breach_analysis['SLA_Status'] / breach_analysis['Ticket_ID']) * 100
    
    fig = px.bar(breach_analysis, x='Category', y='Breach_Rate',
                title='SLA Breach Rate by Category')
    st.plotly_chart(fig, use_container_width=True)

elif section == "📈 Analytics & Reports":
    st.markdown('<div class="section-header">📈 Analytics & Prevention Insights</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Reports")
        report_type = st.selectbox("Report Type", [
            "Weekly Performance Report",
            "SLA Compliance Report",
            "Incident Analysis Report",
            "Asset Management Report",
            "Prevention Insights Report",
            "Team Performance Report"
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
                    'Metric': ['SLA Compliance Rate', 'First Contact Resolution', 'Avg Resolution Time', 
                              'Auto-Detection Rate', 'User Satisfaction'],
                    'Value': [f"{itsm_kpis['SLA_Compliance_Rate']:.1f}%", "78.5%", 
                             f"{itsm_kpis['Avg_Resolution_Time_Minutes']:.0f} min",
                             f"{itsm_kpis['Auto_Detection_Rate']:.1f}%", "4.2/5.0"],
                    'Trend': ['↑', '→', '↓', '↑', '→']
                })
                
                st.dataframe(report_data, use_container_width=True)
    
    with col2:
        st.subheader("Prevention Insights")
        
        # Common issue patterns
        st.info("🔍 *Common Issue Patterns Detected:*")
        insights = [
            "📊 35% of network issues occur during peak hours (2-4 PM)",
            "🖥 Laptop model XYZ has 40% higher failure rate",
            "🔒 Security incidents increased by 25% after software update",
            "📧 Email issues correlate with new employee onboarding",
            "⚡ Server performance degrades during backup windows"
        ]
        
        for insight in insights:
            st.write(insight)
        
        # Predictive maintenance
        st.info("🔮 *Predictive Maintenance Alerts:*")
        maintenance_alerts = [
            "Server ABC likely to require maintenance in 15 days",
            "Network switch in Building B showing early warning signs",
            "Backup system storage at 85% capacity"
        ]
        
        for alert in maintenance_alerts:
            st.write(f"• {alert}")

elif section == "⚙ System Configuration":
    st.markdown('<div class="section-header">⚙ System Configuration</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("SLA Settings")
        critical_sla = st.number_input("Critical SLA (minutes)", value=60)
        high_sla = st.number_input("High SLA (hours)", value=4)
        medium_sla = st.number_input("Medium SLA (hours)", value=8)
        low_sla = st.number_input("Low SLA (days)", value=2)
        
        auto_escalation = st.checkbox("Enable Auto-Escalation", value=True)
        escalation_time = st.number_input("Escalation Time (hours)", value=4)
        
        if st.button("Save SLA Settings"):
            st.success("SLA settings updated successfully!")
    
    with col2:
        st.subheader("Auto-Assignment Rules")
        ai_classification = st.checkbox("Enable AI Classification", value=True)
        workload_balancing = st.checkbox("Enable Workload Balancing", value=True)
        skill_based_routing = st.checkbox("Enable Skill-Based Routing", value=True)
        
        notification_settings = st.multiselect(
            "Notification Channels",
            ["Email", "SMS", "Mobile App", "Dashboard"],
            default=["Email", "Dashboard"]
        )
        
        if st.button("Save Assignment Rules"):
            st.success("Assignment rules updated successfully!")

# Footer
st.markdown("---")
st.markdown("*IT Management Module* | Centralized ticketing system with auto-prioritization and resolution tracking")

# Data export in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("📤 Data Export")
if st.sidebar.button("Export Current Data"):
    csv = tickets_data.to_csv(index=False)
    st.sidebar.download_button(
        label="Download Tickets Data",
        data=csv,
        file_name=f"it_tickets_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv"
    )