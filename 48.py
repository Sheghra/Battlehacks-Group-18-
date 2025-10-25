import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import io
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Quality & Compliance Management Dashboard",
    page_icon="📊",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2e86ab;
        margin-top: 2rem;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .kpi-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .alert-card {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .compliance-high { background-color: #d4edda; color: #155724; }
    .compliance-medium { background-color: #fff3cd; color: #856404; }
    .compliance-low { background-color: #f8d7da; color: #721c24; }
    .incident-critical { background-color: #dc3545; color: white; }
    .incident-high { background-color: #fd7e14; color: white; }
    .incident-medium { background-color: #ffc107; color: black; }
    .incident-low { background-color: #28a745; color: white; }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">📊 Quality & Compliance Management Dashboard</div>', unsafe_allow_html=True)

# Sample data generation functions
def generate_quality_metrics():
    dates = pd.date_range(start='2024-01-01', end=datetime.now(), freq='D')
    return pd.DataFrame({
        'Date': dates,
        'Product_Quality_Score': np.random.uniform(85, 99, len(dates)),
        'Process_Efficiency': np.random.uniform(75, 95, len(dates)),
        'Customer_Satisfaction': np.random.uniform(80, 98, len(dates)),
        'Defect_Rate': np.random.uniform(0.5, 5, len(dates)),
        'OnTime_Delivery': np.random.uniform(88, 99, len(dates)),
        'Safety_Incidents': np.random.randint(0, 5, len(dates))
    })

def generate_incident_data():
    categories = ['Safety', 'Quality', 'Compliance', 'Process', 'Environmental']
    severities = ['Low', 'Medium', 'High', 'Critical']
    statuses = ['Open', 'In Progress', 'Resolved', 'Closed']
    
    incidents = []
    for i in range(50):
        incident_date = datetime.now() - timedelta(days=np.random.randint(1, 90))
        incidents.append({
            'Incident_ID': f'INC-{1000 + i}',
            'Date': incident_date,
            'Category': np.random.choice(categories),
            'Severity': np.random.choice(severities, p=[0.4, 0.3, 0.2, 0.1]),
            'Status': np.random.choice(statuses),
            'Department': f'Dept {np.random.choice(["A", "B", "C", "D"])}',
            'Description': f'Incident description {i+1}',
            'Resolution_Days': np.random.randint(1, 30)
        })
    return pd.DataFrame(incidents)

def generate_compliance_data():
    standards = ['ISO 9001', 'ISO 14001', 'OSHA', 'FDA', 'GDPR', 'HIPAA', 'SOC 2']
    return pd.DataFrame({
        'Standard': standards,
        'Compliance_Score': np.random.uniform(70, 98, len(standards)),
        'Last_Audit_Date': [datetime.now() - timedelta(days=np.random.randint(30, 365)) for _ in standards],
        'Next_Audit_Date': [datetime.now() + timedelta(days=np.random.randint(30, 180)) for _ in standards],
        'Status': np.random.choice(['Compliant', 'Partially Compliant', 'Non-Compliant'], len(standards)),
        'Open_Issues': np.random.randint(0, 10, len(standards))
    })

def calculate_kpis(quality_df, incidents_df, compliance_df):
    return {
        'Overall_Quality_Score': quality_df['Product_Quality_Score'].mean(),
        'Avg_Process_Efficiency': quality_df['Process_Efficiency'].mean(),
        'Customer_Satisfaction_Score': quality_df['Customer_Satisfaction'].mean(),
        'Total_Incidents': len(incidents_df),
        'Open_Incidents': len(incidents_df[incidents_df['Status'].isin(['Open', 'In Progress'])]),
        'Avg_Compliance_Score': compliance_df['Compliance_Score'].mean(),
        'Defect_Rate_Percentage': quality_df['Defect_Rate'].mean(),
        'OnTime_Delivery_Rate': quality_df['OnTime_Delivery'].mean()
    }

# Load sample data
quality_metrics = generate_quality_metrics()
incident_data = generate_incident_data()
compliance_data = generate_compliance_data()
kpis = calculate_kpis(quality_metrics, incident_data, compliance_data)

# Sidebar for navigation and filters
st.sidebar.title("🔧 Navigation & Filters")

section = st.sidebar.radio("Select Dashboard View:", [
    "📈 Overview Dashboard",
    "⚡ Quality Metrics", 
    "🚨 Incident Management",
    "✅ Compliance Tracking",
    "📋 Reports & Analytics",
    "⚙ Settings"
])

# Date filter
st.sidebar.markdown("---")
st.sidebar.subheader("Date Range Filter")
date_range = st.sidebar.date_input(
    "Select Date Range:",
    [datetime.now() - timedelta(days=30), datetime.now()]
)

# Department filter
departments = ['All'] + list(incident_data['Department'].unique())
selected_dept = st.sidebar.selectbox("Filter by Department:", departments)

# Apply filters
if selected_dept != 'All':
    incident_data = incident_data[incident_data['Department'] == selected_dept]

if len(date_range) == 2:
    start_date, end_date = date_range
    quality_metrics = quality_metrics[
        (quality_metrics['Date'] >= pd.to_datetime(start_date)) & 
        (quality_metrics['Date'] <= pd.to_datetime(end_date))
    ]
    incident_data = incident_data[
        (incident_data['Date'] >= pd.to_datetime(start_date)) & 
        (incident_data['Date'] <= pd.to_datetime(end_date))
    ]

# Main application logic
if section == "📈 Overview Dashboard":
    st.markdown('<div class="section-header">📊 Quality & Compliance Overview</div>', unsafe_allow_html=True)
    
    # KPI Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>Overall Quality Score</h3>
            <h2>{kpis["Overall_Quality_Score"]:.1f}%</h2>
            <p>±2.1% from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>Process Efficiency</h3>
            <h2>{kpis["Avg_Process_Efficiency"]:.1f}%</h2>
            <p>±1.5% from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>Compliance Score</h3>
            <h2>{kpis["Avg_Compliance_Score"]:.1f}%</h2>
            <p>±3.2% from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>Open Incidents</h3>
            <h2>{kpis["Open_Incidents"]}</h2>
            <p>Total: {kpis["Total_Incidents"]} incidents</p>
        </div>
        ''', unsafe_allow_html=True)
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Quality Trends Over Time")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=quality_metrics['Date'], y=quality_metrics['Product_Quality_Score'], 
                               name='Product Quality', line=dict(color='#1f77b4')))
        fig.add_trace(go.Scatter(x=quality_metrics['Date'], y=quality_metrics['Process_Efficiency'], 
                               name='Process Efficiency', line=dict(color='#ff7f0e')))
        fig.add_trace(go.Scatter(x=quality_metrics['Date'], y=quality_metrics['Customer_Satisfaction'], 
                               name='Customer Satisfaction', line=dict(color='#2ca02c')))
        fig.update_layout(height=400, showlegend=True)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Incident Distribution by Severity")
        severity_counts = incident_data['Severity'].value_counts()
        fig = px.pie(values=severity_counts.values, names=severity_counts.index,
                    color=severity_counts.index,
                    color_discrete_map={'Critical':'#dc3545', 'High':'#fd7e14', 
                                      'Medium':'#ffc107', 'Low':'#28a745'})
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Alerts and Notifications
    st.subheader("🔔 Recent Alerts & Notifications")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Compliance alerts
        upcoming_audits = compliance_data[compliance_data['Next_Audit_Date'] <= datetime.now() + timedelta(days=30)]
        if not upcoming_audits.empty:
            for _, audit in upcoming_audits.iterrows():
                days_until = (audit['Next_Audit_Date'] - datetime.now()).days
                st.warning(f"{audit['Standard']}** audit in {days_until} days")
    
    with col2:
        # Quality alerts
        low_quality = quality_metrics[quality_metrics['Product_Quality_Score'] < 90]
        if len(low_quality) > 0:
            st.error(f"*Quality Alert*: {len(low_quality)} days below target threshold")
    
    with col3:
        # Incident alerts
        critical_incidents = incident_data[incident_data['Severity'] == 'Critical']
        if not critical_incidents.empty:
            st.error(f"*Critical Incidents*: {len(critical_incidents)} require immediate attention")

elif section == "⚡ Quality Metrics":
    st.markdown('<div class="section-header">📈 Quality Metrics Analysis</div>', unsafe_allow_html=True)
    
    # Quality metrics visualization
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Defect Rate Trend")
        fig = px.line(quality_metrics, x='Date', y='Defect_Rate', 
                     title='Defect Rate Over Time')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("On-Time Delivery Performance")
        fig = px.line(quality_metrics, x='Date', y='OnTime_Delivery', 
                     title='On-Time Delivery Rate')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Detailed metrics table
    st.subheader("Detailed Quality Metrics")
    st.dataframe(quality_metrics.tail(10), use_container_width=True)
    
    # Quality metrics summary
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_defect_rate = quality_metrics['Defect_Rate'].mean()
        st.metric("Average Defect Rate", f"{avg_defect_rate:.2f}%", 
                 delta=f"{-0.5:.2f}%" if avg_defect_rate < 2.5 else f"{+0.3:.2f}%")
    
    with col2:
        avg_ontime = quality_metrics['OnTime_Delivery'].mean()
        st.metric("Average On-Time Delivery", f"{avg_ontime:.1f}%", 
                 delta=f"{+1.2:.1f}%" if avg_ontime > 95 else f"{-0.8:.1f}%")
    
    with col3:
        safety_incidents = quality_metrics['Safety_Incidents'].sum()
        st.metric("Total Safety Incidents", f"{safety_incidents}", 
                 delta=f"{-2}" if safety_incidents < 50 else f"{+5}")

elif section == "🚨 Incident Management":
    st.markdown('<div class="section-header">🚨 Incident Management & Tracking</div>', unsafe_allow_html=True)
    
    # Incident statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_incidents = len(incident_data)
        st.metric("Total Incidents", total_incidents)
    
    with col2:
        open_incidents = len(incident_data[incident_data['Status'].isin(['Open', 'In Progress'])])
        st.metric("Open Incidents", open_incidents)
    
    with col3:
        critical_incidents = len(incident_data[incident_data['Severity'] == 'Critical'])
        st.metric("Critical Incidents", critical_incidents)
    
    with col4:
        avg_resolution_time = incident_data['Resolution_Days'].mean()
        st.metric("Avg Resolution Days", f"{avg_resolution_time:.1f}")
    
    # Incident visualization
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Incidents by Category")
        category_counts = incident_data['Category'].value_counts()
        fig = px.bar(x=category_counts.index, y=category_counts.values,
                    labels={'x': 'Category', 'y': 'Count'})
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Incidents by Status")
        status_counts = incident_data['Status'].value_counts()
        fig = px.pie(values=status_counts.values, names=status_counts.index)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Incident report form
    st.subheader("📝 Report New Incident")
    with st.form("incident_report"):
        col1, col2 = st.columns(2)
        
        with col1:
            incident_date = st.date_input("Incident Date")
            category = st.selectbox("Category", ['Safety', 'Quality', 'Compliance', 'Process', 'Environmental'])
            severity = st.selectbox("Severity", ['Low', 'Medium', 'High', 'Critical'])
        
        with col2:
            department = st.selectbox("Department", ['Dept A', 'Dept B', 'Dept C', 'Dept D'])
            description = st.text_area("Incident Description")
        
        if st.form_submit_button("Submit Incident Report"):
            st.success("Incident reported successfully!")
    
    # Incident data table
    st.subheader("Incident Log")
    st.dataframe(incident_data, use_container_width=True)

elif section == "✅ Compliance Tracking":
    st.markdown('<div class="section-header">✅ Compliance Status Tracking</div>', unsafe_allow_html=True)
    
    # Compliance overview
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Compliance Scores by Standard")
        fig = px.bar(compliance_data, x='Standard', y='Compliance_Score',
                    color='Compliance_Score',
                    color_continuous_scale='RdYlGn')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Compliance Status Distribution")
        status_counts = compliance_data['Status'].value_counts()
        fig = px.pie(values=status_counts.values, names=status_counts.index)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Compliance details
    st.subheader("Compliance Standards Details")
    
    for _, standard in compliance_data.iterrows():
        col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
        
        with col1:
            st.write(f"{standard['Standard']}")
        
        with col2:
            score = standard['Compliance_Score']
            if score >= 90:
                st.markdown(f'<div class="compliance-high">Compliant: {score:.1f}%</div>', unsafe_allow_html=True)
            elif score >= 75:
                st.markdown(f'<div class="compliance-medium">Partial: {score:.1f}%</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="compliance-low">Non-Compliant: {score:.1f}%</div>', unsafe_allow_html=True)
        
        with col3:
            days_until_audit = (standard['Next_Audit_Date'] - datetime.now()).days
            st.write(f"Next Audit: {days_until_audit}d")
        
        with col4:
            st.write(f"Issues: {standard['Open_Issues']}")
        
        st.progress(score/100)
        st.divider()

elif section == "📋 Reports & Analytics":
    st.markdown('<div class="section-header">📋 Reports & Analytics Center</div>', unsafe_allow_html=True)
    
    # Report generation
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Custom Reports")
        report_type = st.selectbox("Select Report Type", [
            "Quality Performance Report",
            "Incident Analysis Report",
            "Compliance Status Report",
            "Executive Summary",
            "Regulatory Submission Package"
        ])
        
        frequency = st.selectbox("Report Frequency", [
            "Daily", "Weekly", "Monthly", "Quarterly", "Annual"
        ])
        
        include_charts = st.checkbox("Include Charts and Visualizations", value=True)
        include_details = st.checkbox("Include Detailed Data", value=True)
        
        if st.button("Generate Report"):
            with st.spinner("Generating report..."):
                # Simulate report generation
                import time
                time.sleep(2)
                
                st.success("Report generated successfully!")
                
                # Display sample report
                st.subheader(f"Sample {report_type}")
                
                # Sample report content
                report_data = pd.DataFrame({
                    'Metric': ['Overall Quality Score', 'Process Efficiency', 
                              'Customer Satisfaction', 'Defect Rate', 'Compliance Score'],
                    'Current': [kpis['Overall_Quality_Score'], kpis['Avg_Process_Efficiency'],
                               kpis['Customer_Satisfaction_Score'], kpis['Defect_Rate_Percentage'],
                               kpis['Avg_Compliance_Score']],
                    'Target': [95, 90, 92, 2.0, 95],
                    'Variance': [kpis['Overall_Quality_Score']-95, kpis['Avg_Process_Efficiency']-90,
                                kpis['Customer_Satisfaction_Score']-92, kpis['Defect_Rate_Percentage']-2.0,
                                kpis['Avg_Compliance_Score']-95]
                })
                
                st.dataframe(report_data, use_container_width=True)
                
                # Download functionality
                csv = report_data.to_csv(index=False)
                st.download_button(
                    label="Download Report as CSV",
                    data=csv,
                    file_name=f"{report_type.replace(' ', '')}{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
    
    with col2:
        st.subheader("Audit Trail")
        st.info("Recent system activities and changes")
        
        # Sample audit trail
        audit_entries = [
            {"timestamp": datetime.now() - timedelta(hours=1), "user": "admin", "action": "Updated compliance data", "details": "ISO 9001 score updated"},
            {"timestamp": datetime.now() - timedelta(hours=3), "user": "quality_manager", "action": "Resolved incident", "details": "INC-1045 marked as resolved"},
            {"timestamp": datetime.now() - timedelta(days=1), "user": "system", "action": "Generated monthly report", "details": "Quality Performance Report"},
            {"timestamp": datetime.now() - timedelta(days=2), "user": "compliance_officer", "action": "Added new standard", "details": "Added GDPR compliance tracking"}
        ]
        
        for entry in audit_entries:
            with st.expander(f"{entry['timestamp'].strftime('%Y-%m-%d %H:%M')} - {entry['action']}"):
                st.write(f"*User:* {entry['user']}")
                st.write(f"*Details:* {entry['details']}")

elif section == "⚙ Settings":
    st.markdown('<div class="section-header">⚙ System Settings & Configuration</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Quality Thresholds")
        quality_threshold = st.slider("Quality Score Threshold (%)", 80, 95, 90)
        defect_threshold = st.slider("Defect Rate Threshold (%)", 1.0, 5.0, 2.5)
        compliance_threshold = st.slider("Compliance Threshold (%)", 80, 95, 90)
        
        if st.button("Save Thresholds"):
            st.success("Quality thresholds updated successfully!")
    
    with col2:
        st.subheader("Alert Settings")
        email_alerts = st.checkbox("Enable Email Alerts", value=True)
        critical_alert = st.checkbox("Immediate Alerts for Critical Incidents", value=True)
        daily_summary = st.checkbox("Daily Summary Report", value=True)
        
        alert_emails = st.text_input("Alert Email Recipients", "quality-team@company.com")
        
        if st.button("Update Alert Settings"):
            st.success("Alert settings updated successfully!")

# Footer
st.markdown("---")
st.markdown("*Quality & Compliance Management Dashboard* | Real-time KPI tracking, incident management, and compliance monitoring")