import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import io
import base64
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Insurance & Claims Management Portal",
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
    .status-pending { background-color: #fff3cd; color: #856404; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-approved { background-color: #d4edda; color: #155724; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-rejected { background-color: #f8d7da; color: #721c24; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-processing { background-color: #cce7ff; color: #004085; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .fraud-high { background-color: #dc3545; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .fraud-medium { background-color: #ffc107; color: black; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .fraud-low { background-color: #28a745; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .claim-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #3498db;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🏥 Insurance & Claims Management Portal</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">End-to-End Claim Processing & Policy Management</div>', unsafe_allow_html=True)

# Sample data generation functions
def generate_policy_data():
    policy_types = ['Health', 'Life', 'Auto', 'Home', 'Travel']
    statuses = ['Active', 'Expired', 'Pending', 'Suspended']
    return pd.DataFrame({
        'Policy_ID': [f'POL{1000 + i}' for i in range(50)],
        'Customer_Name': [f'Customer {i}' for i in range(50)],
        'Policy_Type': np.random.choice(policy_types, 50),
        'Premium_Amount': np.random.uniform(500, 5000, 50),
        'Coverage_Amount': np.random.uniform(10000, 500000, 50),
        'Start_Date': [datetime.now() - timedelta(days=np.random.randint(1, 1000)) for _ in range(50)],
        'End_Date': [datetime.now() + timedelta(days=np.random.randint(30, 365)) for _ in range(50)],
        'Status': np.random.choice(statuses, 50, p=[0.7, 0.1, 0.15, 0.05])
    })

def generate_claims_data():
    claim_types = ['Hospitalization', 'Medication', 'Surgery', 'Diagnostic', 'Emergency', 'Dental']
    statuses = ['Submitted', 'Under Review', 'Approved', 'Rejected', 'Payment Processing', 'Completed']
    fraud_risk = ['Low', 'Medium', 'High']
    
    claims = []
    for i in range(100):
        claim_date = datetime.now() - timedelta(days=np.random.randint(1, 180))
        claims.append({
            'Claim_ID': f'CLM{5000 + i}',
            'Policy_ID': f'POL{1000 + np.random.randint(0, 50)}',
            'Customer_Name': f'Customer {np.random.randint(0, 50)}',
            'Claim_Type': np.random.choice(claim_types),
            'Claim_Amount': np.random.uniform(1000, 50000),
            'Submitted_Date': claim_date,
            'Status': np.random.choice(statuses, p=[0.2, 0.3, 0.2, 0.1, 0.1, 0.1]),
            'Approved_Amount': np.random.uniform(500, 45000),
            'Processing_Days': np.random.randint(1, 45),
            'Fraud_Risk_Score': np.random.choice(fraud_risk, p=[0.7, 0.2, 0.1]),
            'Provider_Name': f'Hospital {np.random.randint(1, 10)}'
        })
    return pd.DataFrame(claims)

def generate_payment_data():
    payment_methods = ['Bank Transfer', 'Check', 'Online Payment', 'Direct Deposit']
    return pd.DataFrame({
        'Payment_ID': [f'PAY{8000 + i}' for i in range(30)],
        'Claim_ID': [f'CLM{5000 + np.random.randint(0, 50)}' for _ in range(30)],
        'Payment_Amount': np.random.uniform(500, 40000, 30),
        'Payment_Date': [datetime.now() - timedelta(days=np.random.randint(1, 60)) for _ in range(30)],
        'Payment_Method': np.random.choice(payment_methods, 30),
        'Status': np.random.choice(['Completed', 'Pending', 'Failed'], 30, p=[0.8, 0.15, 0.05])
    })

def generate_analytics_data():
    months = pd.date_range(start='2023-01-01', end=datetime.now(), freq='M')
    return pd.DataFrame({
        'Month': months,
        'Total_Claims': np.random.randint(200, 500, len(months)),
        'Approved_Claims': np.random.randint(150, 400, len(months)),
        'Total_Payout': np.random.uniform(500000, 2000000, len(months)),
        'Avg_Processing_Time': np.random.uniform(10, 30, len(months)),
        'Fraud_Detection_Rate': np.random.uniform(85, 98, len(months)),
        'Customer_Satisfaction': np.random.uniform(80, 95, len(months))
    })

# Load sample data
policy_data = generate_policy_data()
claims_data = generate_claims_data()
payment_data = generate_payment_data()
analytics_data = generate_analytics_data()

# Calculate KPIs
def calculate_claims_kpis():
    total_claims = len(claims_data)
    approved_claims = len(claims_data[claims_data['Status'] == 'Approved'])
    pending_claims = len(claims_data[claims_data['Status'].isin(['Submitted', 'Under Review', 'Payment Processing'])])
    high_fraud_claims = len(claims_data[claims_data['Fraud_Risk_Score'] == 'High'])
    
    return {
        'Total_Claims': total_claims,
        'Approval_Rate': (approved_claims / total_claims) * 100,
        'Pending_Claims': pending_claims,
        'Avg_Processing_Days': claims_data['Processing_Days'].mean(),
        'Total_Payout': claims_data['Approved_Amount'].sum(),
        'High_Fraud_Risk': high_fraud_claims,
        'Avg_Claim_Amount': claims_data['Claim_Amount'].mean()
    }

claims_kpis = calculate_claims_kpis()

# Sidebar for navigation
st.sidebar.title("🔧 Navigation")
section = st.sidebar.radio("Select Section:", [
    "📊 Dashboard Overview",
    "📋 Policy Management", 
    "📄 Claims Processing",
    "💰 Payments & Settlements",
    "🕵 Fraud Analysis",
    "📈 Analytics & Reports",
    "⚙ System Configuration"
])

# Filters
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Filters")

date_range = st.sidebar.date_input(
    "Date Range:",
    [datetime.now() - timedelta(days=90), datetime.now()]
)

policy_type_filter = st.sidebar.multiselect(
    "Policy Type:",
    policy_data['Policy_Type'].unique(),
    default=policy_data['Policy_Type'].unique()
)

claim_status_filter = st.sidebar.multiselect(
    "Claim Status:",
    claims_data['Status'].unique(),
    default=claims_data['Status'].unique()
)

# Apply filters
if policy_type_filter:
    policy_data = policy_data[policy_data['Policy_Type'].isin(policy_type_filter)]

if claim_status_filter:
    claims_data = claims_data[claims_data['Status'].isin(claim_status_filter)]

if len(date_range) == 2:
    start_date, end_date = date_range
    claims_data = claims_data[
        (claims_data['Submitted_Date'] >= pd.to_datetime(start_date)) & 
        (claims_data['Submitted_Date'] <= pd.to_datetime(end_date))
    ]

# Main application logic
if section == "📊 Dashboard Overview":
    st.markdown('<div class="section-header">📊 Claims Management Dashboard</div>', unsafe_allow_html=True)
    
    # Top Level KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>📋 Total Claims</h3>
            <h2>{claims_kpis["Total_Claims"]:,}</h2>
            <p>±12 from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>✅ Approval Rate</h3>
            <h2>{claims_kpis["Approval_Rate"]:.1f}%</h2>
            <p>±2.3% from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>⏳ Pending Claims</h3>
            <h2>{claims_kpis["Pending_Claims"]}</h2>
            <p>±8 from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>💰 Total Payout</h3>
            <h2>${claims_kpis["Total_Payout"]:,.0f}</h2>
            <p>±5.2% from last month</p>
        </div>
        ''', unsafe_allow_html=True)
    
    # Second Row Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Avg Processing Time", f"{claims_kpis['Avg_Processing_Days']:.1f} days", "-1.2 days")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("High Fraud Risk", claims_kpis['High_Fraud_Risk'], "+2")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Avg Claim Amount", f"${claims_kpis['Avg_Claim_Amount']:,.0f}", "+$150")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        active_policies = len(policy_data[policy_data['Status'] == 'Active'])
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Active Policies", active_policies, "+15")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Claims Trend")
        monthly_claims = claims_data.groupby(pd.Grouper(key='Submitted_Date', freq='M')).size().reset_index(name='Count')
        fig = px.line(monthly_claims, x='Submitted_Date', y='Count', 
                     title='Monthly Claims Submission Trend')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Claims by Type")
        claim_type_counts = claims_data['Claim_Type'].value_counts()
        fig = px.pie(values=claim_type_counts.values, names=claim_type_counts.index,
                    title='Claims Distribution by Type')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Recent Activity & Alerts
    st.subheader("🚨 Recent Activity & Alerts")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # High fraud alerts
        high_fraud = claims_data[claims_data['Fraud_Risk_Score'] == 'High']
        if not high_fraud.empty:
            for _, claim in high_fraud.head(3).iterrows():
                st.error(f"🔴 High fraud risk: {claim['Claim_ID']} - ${claim['Claim_Amount']:,.0f}")
    
    with col2:
        # Long pending claims
        long_pending = claims_data[
            (claims_data['Status'].isin(['Submitted', 'Under Review'])) & 
            (claims_data['Processing_Days'] > 30)
        ]
        if not long_pending.empty:
            for _, claim in long_pending.head(3).iterrows():
                st.warning(f"🟡 Delayed processing: {claim['Claim_ID']} - {claim['Processing_Days']} days")
    
    with col3:
        # Policy expiration alerts
        expiring_policies = policy_data[
            (policy_data['End_Date'] <= datetime.now() + timedelta(days=30)) & 
            (policy_data['Status'] == 'Active')
        ]
        if not expiring_policies.empty:
            for _, policy in expiring_policies.head(3).iterrows():
                st.info(f"🔵 Policy expiring: {policy['Policy_ID']} - {policy['Customer_Name']}")

elif section == "📋 Policy Management":
    st.markdown('<div class="section-header">📋 Policy Management & Verification</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Policy Database")
        st.dataframe(policy_data, use_container_width=True)
    
    with col2:
        st.subheader("Policy Verification")
        with st.form("policy_verification"):
            policy_id = st.text_input("Policy ID")
            customer_name = st.text_input("Customer Name")
            verification_date = st.date_input("Verification Date")
            
            if st.form_submit_button("Verify Policy"):
                # Simulate policy verification
                st.success("Policy verified successfully!")
                st.write("*Verification Results:*")
                st.write("- Policy Status: Active")
                st.write("- Coverage Amount: $100,000")
                st.write("- Premium Paid: Up to date")
    
    # Policy analytics
    st.subheader("Policy Analytics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        policy_type_dist = policy_data['Policy_Type'].value_counts()
        fig = px.pie(values=policy_type_dist.values, names=policy_type_dist.index,
                    title='Policy Type Distribution')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        policy_status_dist = policy_data['Status'].value_counts()
        fig = px.bar(x=policy_status_dist.index, y=policy_status_dist.values,
                    title='Policy Status Distribution')
        st.plotly_chart(fig, use_container_width=True)
    
    with col3:
        avg_premium_by_type = policy_data.groupby('Policy_Type')['Premium_Amount'].mean().reset_index()
        fig = px.bar(avg_premium_by_type, x='Policy_Type', y='Premium_Amount',
                    title='Average Premium by Policy Type')
        st.plotly_chart(fig, use_container_width=True)

elif section == "📄 Claims Processing":
    st.markdown('<div class="section-header">📄 Claims Adjudication & Processing</div>', unsafe_allow_html=True)
    
    # Claims processing interface
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Claims Queue")
        
        # Display claims with status badges
        for _, claim in claims_data.head(10).iterrows():
            with st.container():
                col1, col2, col3 = st.columns([1, 2, 1])
                with col1:
                    st.write(f"{claim['Claim_ID']}")
                    st.write(claim['Customer_Name'])
                with col2:
                    st.write(f"{claim['Claim_Type']} - ${claim['Claim_Amount']:,.0f}")
                    st.write(f"Submitted: {claim['Submitted_Date'].strftime('%Y-%m-%d')}")
                with col3:
                    status_class = claim['Status'].lower().replace(' ', '-')
                    fraud_class = claim['Fraud_Risk_Score'].lower()
                    st.markdown(f'<div class="status-{status_class}">{claim["Status"]}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="fraud-{fraud_class}">Fraud: {claim["Fraud_Risk_Score"]}</div>', unsafe_allow_html=True)
                st.divider()
    
    with col2:
        st.subheader("Claim Adjudication")
        selected_claim = st.selectbox("Select Claim", claims_data['Claim_ID'].head(10))
        
        if selected_claim:
            claim_details = claims_data[claims_data['Claim_ID'] == selected_claim].iloc[0]
            
            st.write(f"*Claim Details:*")
            st.write(f"Amount: ${claim_details['Claim_Amount']:,.0f}")
            st.write(f"Type: {claim_details['Claim_Type']}")
            st.write(f"Provider: {claim_details['Provider_Name']}")
            
            # Adjudication actions
            adjudication_status = st.selectbox("Adjudication Status", 
                                             ['Approve', 'Reject', 'Request More Info'])
            approved_amount = st.number_input("Approved Amount", 
                                           value=float(claim_details['Claim_Amount']),
                                           min_value=0.0)
            notes = st.text_area("Adjudication Notes")
            
            if st.button("Submit Adjudication"):
                st.success("Claim adjudication submitted successfully!")
    
    # Bulk claims processing
    st.subheader("Bulk Claims Processing")
    uploaded_file = st.file_uploader("Upload Claims Batch", type=['csv', 'xlsx'])
    if uploaded_file:
        st.success(f"File {uploaded_file.name} uploaded successfully!")
        if st.button("Process Batch Claims"):
            with st.spinner("Processing batch claims..."):
                # Simulate batch processing
                import time
                time.sleep(3)
                st.success("Batch processing completed! 45 claims processed.")

elif section == "💰 Payments & Settlements":
    st.markdown('<div class="section-header">💰 Payment Processing & Settlements</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Payment Queue")
        approved_claims = claims_data[claims_data['Status'] == 'Approved']
        st.dataframe(approved_claims[['Claim_ID', 'Customer_Name', 'Approved_Amount', 'Submitted_Date']], 
                    use_container_width=True)
    
    with col2:
        st.subheader("Process Payment")
        with st.form("payment_processing"):
            claim_id = st.selectbox("Select Claim for Payment", approved_claims['Claim_ID'].head(10))
            payment_amount = st.number_input("Payment Amount", min_value=0.0)
            payment_method = st.selectbox("Payment Method", 
                                        ['Bank Transfer', 'Check', 'Online Payment', 'Direct Deposit'])
            payment_date = st.date_input("Payment Date")
            
            if st.form_submit_button("Process Payment"):
                st.success("Payment processed successfully!")
    
    # Payment analytics
    st.subheader("Payment Analytics")
    col1, col2 = st.columns(2)
    
    with col1:
        payment_status_dist = payment_data['Status'].value_counts()
        fig = px.pie(values=payment_status_dist.values, names=payment_status_dist.index,
                    title='Payment Status Distribution')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        monthly_payments = payment_data.groupby(pd.Grouper(key='Payment_Date', freq='M'))['Payment_Amount'].sum().reset_index()
        fig = px.line(monthly_payments, x='Payment_Date', y='Payment_Amount',
                     title='Monthly Payout Trend')
        st.plotly_chart(fig, use_container_width=True)

elif section == "🕵 Fraud Analysis":
    st.markdown('<div class="section-header">🕵 Fraud Detection & Analysis</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("High-Risk Claims")
        high_risk_claims = claims_data[claims_data['Fraud_Risk_Score'] == 'High']
        st.dataframe(high_risk_claims, use_container_width=True)
    
    with col2:
        st.subheader("Fraud Detection Metrics")
        
        fraud_metrics = {
            'Total Claims Analyzed': len(claims_data),
            'High Fraud Risk': len(high_risk_claims),
            'Medium Fraud Risk': len(claims_data[claims_data['Fraud_Risk_Score'] == 'Medium']),
            'Fraud Detection Rate': '94.5%',
            'Avg Fraud Score': '12.3%',
            'Money Saved': '$2.1M'
        }
        
        for metric, value in fraud_metrics.items():
            st.metric(metric, value)
    
    # Fraud patterns
    st.subheader("Fraud Pattern Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        fraud_by_type = claims_data.groupby('Claim_Type')['Fraud_Risk_Score'].apply(
            lambda x: (x == 'High').sum()).reset_index()
        fig = px.bar(fraud_by_type, x='Claim_Type', y='Fraud_Risk_Score',
                    title='High Fraud Risk by Claim Type')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Fraud trend
        fraud_trend = claims_data.groupby(pd.Grouper(key='Submitted_Date', freq='M')).apply(
            lambda x: (x['Fraud_Risk_Score'] == 'High').sum()).reset_index(name='High_Fraud_Count')
        fig = px.line(fraud_trend, x='Submitted_Date', y='High_Fraud_Count',
                     title='Monthly High Fraud Claims Trend')
        st.plotly_chart(fig, use_container_width=True)

elif section == "📈 Analytics & Reports":
    st.markdown('<div class="section-header">📈 Analytics & Compliance Reporting</div>', unsafe_allow_html=True)
    
    # Report generation
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Reports")
        report_type = st.selectbox("Report Type", [
            "Claims Summary Report",
            "Payment Analysis Report",
            "Fraud Detection Report",
            "Compliance Audit Report",
            "Customer Satisfaction Report",
            "Operational Efficiency Report"
        ])
        
        report_period = st.selectbox("Report Period", [
            "Last 30 Days", "Last Quarter", "Last 6 Months", "Last Year", "Custom Range"
        ])
        
        if st.button("Generate Report"):
            with st.spinner("Generating report..."):
                import time
                time.sleep(2)
                st.success("Report generated successfully!")
                
                # Sample report data
                report_data = pd.DataFrame({
                    'Metric': ['Total Claims', 'Approval Rate', 'Avg Processing Time', 
                              'Total Payout', 'Fraud Detection Rate'],
                    'Value': [claims_kpis['Total_Claims'], f"{claims_kpis['Approval_Rate']:.1f}%",
                             f"{claims_kpis['Avg_Processing_Days']:.1f} days", 
                             f"${claims_kpis['Total_Payout']:,.0f}", "94.5%"],
                    'Trend': ['↑', '↑', '↓', '↑', '→']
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
        st.subheader("Key Performance Indicators")
        
        # KPI trends
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=analytics_data['Month'], y=analytics_data['Total_Claims'], 
                               name='Total Claims', line=dict(color='#3498db')))
        fig.add_trace(go.Scatter(x=analytics_data['Month'], y=analytics_data['Approved_Claims'], 
                               name='Approved Claims', line=dict(color='#27ae60')))
        fig.update_layout(title='Claims Volume Trend', height=300)
        st.plotly_chart(fig, use_container_width=True)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=analytics_data['Month'], y=analytics_data['Avg_Processing_Time'], 
                               name='Avg Processing Time', line=dict(color='#e74c3c')))
        fig.update_layout(title='Average Processing Time Trend', height=300)
        st.plotly_chart(fig, use_container_width=True)

elif section == "⚙ System Configuration":
    st.markdown('<div class="section-header">⚙ System Configuration</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Claim Processing Rules")
        auto_approval_limit = st.number_input("Auto-Approval Limit ($)", value=5000.0)
        max_processing_days = st.number_input("Max Processing Days", value=30)
        fraud_threshold = st.slider("Fraud Risk Threshold", 0, 100, 75)
        
        if st.button("Save Processing Rules"):
            st.success("Processing rules updated successfully!")
    
    with col2:
        st.subheader("Notification Settings")
        email_notifications = st.checkbox("Enable Email Notifications", value=True)
        sms_alerts = st.checkbox("Enable SMS Alerts", value=False)
        daily_digest = st.checkbox("Send Daily Digest", value=True)
        
        notification_recipients = st.text_input("Notification Recipients", "claims-team@insurance.com")
        
        if st.button("Update Notification Settings"):
            st.success("Notification settings updated successfully!")

# Footer
st.markdown("---")
st.markdown("*Insurance & Claims Management Portal* | End-to-end claim processing with automated policy verification and fraud analysis")

# Data export in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("📤 Data Export")
if st.sidebar.button("Export Current Data"):
    csv = claims_data.to_csv(index=False)
    st.sidebar.download_button(
        label="Download Claims Data",
        data=csv,
        file_name=f"claims_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv"
    )