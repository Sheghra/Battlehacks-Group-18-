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
    page_title="MEDIHUB - Hospital Operations Dashboard",
    page_icon="🏥",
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
    .alert-critical { background-color: #e74c3c; color: white; padding: 0.5rem; border-radius: 5px; }
    .alert-warning { background-color: #f39c12; color: white; padding: 0.5rem; border-radius: 5px; }
    .alert-info { background-color: #3498db; color: white; padding: 0.5rem; border-radius: 5px; }
    .department-card { background-color: #ecf0f1; padding: 1rem; border-radius: 10px; margin: 0.5rem 0; }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🏥 MEDIHUB</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Hospital Operations Management Dashboard</div>', unsafe_allow_html=True)

# Sample data generation functions
def generate_admissions_data():
    dates = pd.date_range(start='2024-01-01', end=datetime.now(), freq='D')
    departments = ['Emergency', 'Cardiology', 'Orthopedics', 'Pediatrics', 'ICU', 'Surgery']
    return pd.DataFrame({
        'Date': dates,
        'Department': np.random.choice(departments, len(dates)),
        'Admissions': np.random.randint(5, 50, len(dates)),
        'Discharges': np.random.randint(4, 45, len(dates)),
        'Current_Occupancy': np.random.randint(50, 200, len(dates)),
        'Avg_Length_of_Stay': np.random.uniform(2, 10, len(dates)),
        'Readmission_Rate': np.random.uniform(2, 8, len(dates))
    })

def generate_billing_data():
    months = pd.date_range(start='2023-01-01', end=datetime.now(), freq='M')
    return pd.DataFrame({
        'Month': months,
        'Total_Revenue': np.random.uniform(5000000, 8000000, len(months)),
        'Outstanding_Amount': np.random.uniform(500000, 1500000, len(months)),
        'Collections': np.random.uniform(4000000, 7000000, len(months)),
        'Denial_Rate': np.random.uniform(5, 15, len(months)),
        'Avg_Collection_Days': np.random.uniform(30, 60, len(months))
    })

def generate_hr_data():
    departments = ['Emergency', 'Cardiology', 'Orthopedics', 'Pediatrics', 'ICU', 'Surgery', 'Admin']
    return pd.DataFrame({
        'Department': departments,
        'Total_Staff': np.random.randint(50, 200, len(departments)),
        'Vacant_Positions': np.random.randint(2, 15, len(departments)),
        'Overtime_Hours': np.random.randint(100, 500, len(departments)),
        'Staff_Satisfaction': np.random.uniform(70, 95, len(departments)),
        'Turnover_Rate': np.random.uniform(5, 20, len(departments))
    })

def generate_quality_incidents():
    categories = ['Medication Error', 'Patient Fall', 'Infection Control', 'Documentation', 'Equipment Failure']
    severities = ['Low', 'Medium', 'High', 'Critical']
    dates = [datetime.now() - timedelta(days=x) for x in range(100)]
    return pd.DataFrame({
        'Date': np.random.choice(dates, 50),
        'Category': np.random.choice(categories, 50),
        'Severity': np.random.choice(severities, 50, p=[0.4, 0.3, 0.2, 0.1]),
        'Department': np.random.choice(['Emergency', 'Cardiology', 'Orthopedics', 'ICU'], 50),
        'Status': np.random.choice(['Open', 'In Progress', 'Resolved'], 50),
        'Resolution_Days': np.random.randint(1, 30, 50)
    })

def generate_compliance_metrics():
    standards = ['HIPAA', 'JCI', 'NABH', 'ISO 9001', 'Patient Safety', 'Infection Control']
    return pd.DataFrame({
        'Standard': standards,
        'Compliance_Score': np.random.uniform(75, 98, len(standards)),
        'Last_Audit_Date': [datetime.now() - timedelta(days=x*30) for x in range(len(standards))],
        'Next_Audit_Date': [datetime.now() + timedelta(days=x*60) for x in range(len(standards))],
        'Open_Issues': np.random.randint(0, 10, len(standards))
    })

# Load sample data
admissions_data = generate_admissions_data()
billing_data = generate_billing_data()
hr_data = generate_hr_data()
quality_incidents = generate_quality_incidents()
compliance_metrics = generate_compliance_metrics()

# Calculate KPIs
def calculate_operational_kpis():
    return {
        'Bed_Occupancy_Rate': admissions_data['Current_Occupancy'].mean() / 200 * 100,  # Assuming 200 bed capacity
        'Avg_Length_of_Stay': admissions_data['Avg_Length_of_Stay'].mean(),
        'Readmission_Rate': admissions_data['Readmission_Rate'].mean(),
        'Revenue_Per_Day': billing_data['Total_Revenue'].mean() / 30,
        'Collection_Rate': (billing_data['Collections'].mean() / billing_data['Total_Revenue'].mean()) * 100,
        'Staff_Vacancy_Rate': (hr_data['Vacant_Positions'].sum() / hr_data['Total_Staff'].sum()) * 100,
        'Critical_Incidents': len(quality_incidents[quality_incidents['Severity'] == 'Critical']),
        'Overall_Compliance': compliance_metrics['Compliance_Score'].mean()
    }

operational_kpis = calculate_operational_kpis()

# Sidebar for navigation and filters
st.sidebar.title("🔧 Navigation & Filters")

section = st.sidebar.radio("Select Dashboard View:", [
    "📊 Executive Overview",
    "🏥 Admissions & Bed Management", 
    "💰 Billing & Revenue Cycle",
    "👥 HR & Staff Management",
    "⭐ Quality & Compliance",
    "📈 Forecasting & Analytics",
    "⚙ System Settings"
])

# Date filter
st.sidebar.markdown("---")
st.sidebar.subheader("Date Range Filter")
date_range = st.sidebar.date_input(
    "Select Date Range:",
    [datetime.now() - timedelta(days=30), datetime.now()]
)

# Department filter
departments = ['All'] + list(admissions_data['Department'].unique())
selected_dept = st.sidebar.selectbox("Filter by Department:", departments)

# Apply filters
if selected_dept != 'All':
    admissions_data = admissions_data[admissions_data['Department'] == selected_dept]
    quality_incidents = quality_incidents[quality_incidents['Department'] == selected_dept]

if len(date_range) == 2:
    start_date, end_date = date_range
    admissions_data = admissions_data[
        (admissions_data['Date'] >= pd.to_datetime(start_date)) & 
        (admissions_data['Date'] <= pd.to_datetime(end_date))
    ]

# Main application logic
if section == "📊 Executive Overview":
    st.markdown('<div class="section-header">🏥 Executive Overview - Hospital Operations</div>', unsafe_allow_html=True)
    
    # Top Level KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>🏥 Bed Occupancy</h3>
            <h2>{operational_kpis["Bed_Occupancy_Rate"]:.1f}%</h2>
            <p>±2.1% from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>💰 Daily Revenue</h3>
            <h2>${operational_kpis["Revenue_Per_Day"]:,.0f}</h2>
            <p>±5.2% from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>👥 Staff Vacancy</h3>
            <h2>{operational_kpis["Staff_Vacancy_Rate"]:.1f}%</h2>
            <p>±1.5% from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>⭐ Compliance Score</h3>
            <h2>{operational_kpis["Overall_Compliance"]:.1f}%</h2>
            <p>±2.3% from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    # Second Row - Operational Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Average Length of Stay", f"{operational_kpis['Avg_Length_of_Stay']:.1f} days", "-0.3 days")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Readmission Rate", f"{operational_kpis['Readmission_Rate']:.1f}%", "-0.8%")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Collection Rate", f"{operational_kpis['Collection_Rate']:.1f}%", "+1.2%")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Critical Incidents", operational_kpis['Critical_Incidents'], "-2")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Department Performance")
        dept_performance = admissions_data.groupby('Department').agg({
            'Admissions': 'sum',
            'Avg_Length_of_Stay': 'mean',
            'Readmission_Rate': 'mean'
        }).reset_index()
        
        fig = px.bar(dept_performance, x='Department', y='Admissions',
                    color='Avg_Length_of_Stay',
                    title='Admissions by Department (Color: Avg Stay)')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Revenue Trend")
        fig = px.line(billing_data, x='Month', y='Total_Revenue',
                     title='Monthly Revenue Trend')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Alerts and Notifications
    st.subheader("🚨 Critical Alerts & Notifications")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Capacity alerts
        if operational_kpis['Bed_Occupancy_Rate'] > 85:
            st.markdown('<div class="alert-critical">High Bed Occupancy - Consider expanding capacity</div>', unsafe_allow_html=True)
        elif operational_kpis['Bed_Occupancy_Rate'] < 60:
            st.markdown('<div class="alert-warning">Low Bed Occupancy - Review resource allocation</div>', unsafe_allow_html=True)
        
        # Staffing alerts
        if operational_kpis['Staff_Vacancy_Rate'] > 10:
            st.markdown('<div class="alert-critical">High Staff Vacancy Rate - Recruitment needed</div>', unsafe_allow_html=True)
    
    with col2:
        # Quality alerts
        if operational_kpis['Critical_Incidents'] > 5:
            st.markdown('<div class="alert-critical">Multiple Critical Incidents - Immediate review required</div>', unsafe_allow_html=True)
        
        # Compliance alerts
        upcoming_audits = compliance_metrics[compliance_metrics['Next_Audit_Date'] <= datetime.now() + timedelta(days=30)]
        if not upcoming_audits.empty:
            for _, audit in upcoming_audits.iterrows():
                st.markdown(f'<div class="alert-warning">{audit["Standard"]} audit due soon</div>', unsafe_allow_html=True)
    
    with col3:
        # Financial alerts
        latest_denial_rate = billing_data['Denial_Rate'].iloc[-1]
        if latest_denial_rate > 10:
            st.markdown(f'<div class="alert-warning">High Denial Rate: {latest_denial_rate:.1f}%</div>', unsafe_allow_html=True)
        
        # Readmission alerts
        if operational_kpis['Readmission_Rate'] > 6:
            st.markdown('<div class="alert-warning">High Readmission Rate - Review care quality</div>', unsafe_allow_html=True)

elif section == "🏥 Admissions & Bed Management":
    st.markdown('<div class="section-header">🏥 Admissions & Bed Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Admissions Trend")
        daily_admissions = admissions_data.groupby('Date')['Admissions'].sum().reset_index()
        fig = px.line(daily_admissions, x='Date', y='Admissions', 
                     title='Daily Admissions Trend')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🛏 Bed Occupancy by Department")
        current_occupancy = admissions_data.groupby('Department')['Current_Occupancy'].mean().reset_index()
        fig = px.bar(current_occupancy, x='Department', y='Current_Occupancy',
                    title='Average Bed Occupancy by Department')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Detailed metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_stay = admissions_data['Avg_Length_of_Stay'].mean()
        st.metric("Average Length of Stay", f"{avg_stay:.1f} days")
    
    with col2:
        total_admissions = admissions_data['Admissions'].sum()
        st.metric("Total Admissions (Period)", f"{total_admissions:,}")
    
    with col3:
        readmission_rate = admissions_data['Readmission_Rate'].mean()
        st.metric("Readmission Rate", f"{readmission_rate:.1f}%")
    
    # Department-wise breakdown
    st.subheader("📋 Department-wise Performance")
    dept_summary = admissions_data.groupby('Department').agg({
        'Admissions': 'sum',
        'Discharges': 'sum',
        'Current_Occupancy': 'mean',
        'Avg_Length_of_Stay': 'mean',
        'Readmission_Rate': 'mean'
    }).round(2)
    st.dataframe(dept_summary, use_container_width=True)

elif section == "💰 Billing & Revenue Cycle":
    st.markdown('<div class="section-header">💰 Billing & Revenue Cycle Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💰 Revenue Trend")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=billing_data['Month'], y=billing_data['Total_Revenue'], 
                               name='Total Revenue', line=dict(color='#27ae60')))
        fig.add_trace(go.Scatter(x=billing_data['Month'], y=billing_data['Collections'], 
                               name='Collections', line=dict(color='#3498db')))
        fig.update_layout(title='Revenue vs Collections', height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Denial Rate Trend")
        fig = px.line(billing_data, x='Month', y='Denial_Rate',
                     title='Claim Denial Rate Trend')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Billing KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_revenue = billing_data['Total_Revenue'].mean()
        st.metric("Average Monthly Revenue", f"${avg_revenue:,.0f}")
    
    with col2:
        denial_rate = billing_data['Denial_Rate'].mean()
        st.metric("Average Denial Rate", f"{denial_rate:.1f}%")
    
    with col3:
        collection_days = billing_data['Avg_Collection_Days'].mean()
        st.metric("Avg Collection Days", f"{collection_days:.1f}")
    
    with col4:
        outstanding = billing_data['Outstanding_Amount'].mean()
        st.metric("Avg Outstanding", f"${outstanding:,.0f}")

elif section == "👥 HR & Staff Management":
    st.markdown('<div class="section-header">👥 HR & Staff Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👥 Staff Distribution")
        fig = px.pie(hr_data, values='Total_Staff', names='Department',
                    title='Staff Distribution by Department')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("😊 Staff Satisfaction")
        fig = px.bar(hr_data, x='Department', y='Staff_Satisfaction',
                    color='Staff_Satisfaction',
                    title='Staff Satisfaction by Department')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # HR Metrics
    st.subheader("📊 HR Metrics Overview")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_staff = hr_data['Total_Staff'].sum()
        st.metric("Total Staff", f"{total_staff:,}")
    
    with col2:
        vacancy_rate = (hr_data['Vacant_Positions'].sum() / hr_data['Total_Staff'].sum()) * 100
        st.metric("Overall Vacancy Rate", f"{vacancy_rate:.1f}%")
    
    with col3:
        avg_satisfaction = hr_data['Staff_Satisfaction'].mean()
        st.metric("Average Satisfaction", f"{avg_satisfaction:.1f}%")
    
    with col4:
        total_overtime = hr_data['Overtime_Hours'].sum()
        st.metric("Total Overtime Hours", f"{total_overtime:,}")
    
    # Department-wise HR details
    st.subheader("📋 Department-wise HR Metrics")
    st.dataframe(hr_data, use_container_width=True)

elif section == "⭐ Quality & Compliance":
    st.markdown('<div class="section-header">⭐ Quality & Compliance Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Incident Distribution")
        incident_counts = quality_incidents['Category'].value_counts()
        fig = px.bar(x=incident_counts.index, y=incident_counts.values,
                    title='Incidents by Category')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("✅ Compliance Scores")
        fig = px.bar(compliance_metrics, x='Standard', y='Compliance_Score',
                    color='Compliance_Score',
                    title='Compliance Scores by Standard')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Quality Metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_incidents = len(quality_incidents)
        st.metric("Total Incidents", total_incidents)
    
    with col2:
        critical_incidents = len(quality_incidents[quality_incidents['Severity'] == 'Critical'])
        st.metric("Critical Incidents", critical_incidents)
    
    with col3:
        avg_compliance = compliance_metrics['Compliance_Score'].mean()
        st.metric("Average Compliance", f"{avg_compliance:.1f}%")
    
    # Incident details
    st.subheader("📋 Incident Details")
    st.dataframe(quality_incidents, use_container_width=True)

elif section == "📈 Forecasting & Analytics":
    st.markdown('<div class="section-header">📈 Forecasting & Predictive Analytics</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Admissions Forecast")
        # Simple forecasting visualization
        future_dates = pd.date_range(start=datetime.now(), periods=30, freq='D')
        forecast_data = pd.DataFrame({
            'Date': future_dates,
            'Forecast_Admissions': np.random.randint(40, 60, 30),
            'Lower_Bound': np.random.randint(35, 50, 30),
            'Upper_Bound': np.random.randint(50, 70, 30)
        })
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=forecast_data['Date'], y=forecast_data['Forecast_Admissions'],
                               name='Forecast', line=dict(color='#e74c3c')))
        fig.add_trace(go.Scatter(x=forecast_data['Date'], y=forecast_data['Lower_Bound'],
                               name='Lower Bound', line=dict(dash='dash', color='grey')))
        fig.add_trace(go.Scatter(x=forecast_data['Date'], y=forecast_data['Upper_Bound'],
                               name='Upper Bound', line=dict(dash='dash', color='grey')))
        fig.update_layout(title='30-Day Admissions Forecast', height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("💰 Revenue Projection")
        # Revenue forecast
        future_months = pd.date_range(start=datetime.now(), periods=6, freq='M')
        revenue_forecast = pd.DataFrame({
            'Month': future_months,
            'Projected_Revenue': np.random.uniform(6000000, 9000000, 6)
        })
        
        fig = px.line(revenue_forecast, x='Month', y='Projected_Revenue',
                     title='6-Month Revenue Projection')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Analytics Insights
    st.subheader("🔍 Predictive Insights")
    
    insights = [
        "📈 Expected 8% increase in Emergency admissions next month",
        "💰 Revenue projected to grow by 12% in Q2",
        "🛏 Bed occupancy may reach 92% during peak season",
        "👥 Staff vacancy rate expected to decrease with new hiring",
        "⭐ Compliance scores projected to improve with new protocols"
    ]
    
    for insight in insights:
        st.info(insight)

elif section == "⚙ System Settings":
    st.markdown('<div class="section-header">⚙ System Configuration</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 KPI Thresholds")
        bed_occupancy_threshold = st.slider("Bed Occupancy Alert Threshold (%)", 70, 95, 85)
        readmission_threshold = st.slider("Readmission Rate Threshold (%)", 3, 10, 6)
        denial_threshold = st.slider("Denial Rate Threshold (%)", 5, 20, 10)
        
        if st.button("Save Thresholds"):
            st.success("Thresholds updated successfully!")
    
    with col2:
        st.subheader("🔔 Alert Settings")
        email_alerts = st.checkbox("Enable Email Alerts", value=True)
        sms_alerts = st.checkbox("Enable SMS Alerts", value=False)
        daily_digest = st.checkbox("Send Daily Digest", value=True)
        
        alert_recipients = st.text_input("Alert Recipients", "operations@medaution.com")
        
        if st.button("Update Alert Settings"):
            st.success("Alert settings updated successfully!")

# Footer
st.markdown("---")
st.markdown("*MEDAUTION - Hospital Operations Management Dashboard* | Unified view of admissions, billing, HR, and quality systems")

# Data export functionality
st.sidebar.markdown("---")
st.sidebar.subheader("📤 Data Export")
if st.sidebar.button("Export Current View"):
    # Create a sample export data
    export_data = pd.DataFrame({
        'Metric': ['Bed Occupancy Rate', 'Average Revenue', 'Staff Vacancy Rate', 'Compliance Score'],
        'Value': [operational_kpis['Bed_Occupancy_Rate'], operational_kpis['Revenue_Per_Day'],
                 operational_kpis['Staff_Vacancy_Rate'], operational_kpis['Overall_Compliance']],
        'Timestamp': [datetime.now()] * 4
    })
    
    csv = export_data.to_csv(index=False)
    st.sidebar.download_button(
        label="Download CSV Report",
        data=csv,
        file_name=f"medaution_report_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv"
    )