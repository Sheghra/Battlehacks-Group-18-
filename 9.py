import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

# Page configuration
st.set_page_config(
    page_title="DTIS - Diagnostics & Therapeutic Information System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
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
    .highlight-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Title and header
st.markdown('<h1 class="main-header">🏥 Diagnostics & Therapeutic Information System (DTIS)</h1>', unsafe_allow_html=True)

# Sidebar for navigation
st.sidebar.title("DTIS Navigation")
page = st.sidebar.radio("Go to", ["Overview", "Data Management", "AI Analysis", "Reports & Analytics"])

# Overview Page
if page == "Overview":
    st.markdown('<h2 class="section-header">System Overview</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<div class="highlight-box">', unsafe_allow_html=True)
        st.subheader("Description")
        st.write("Diagnostic imaging and therapeutic procedures are managed through disparate systems with manual workflows.")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="highlight-box">', unsafe_allow_html=True)
        st.subheader("Expected Outcome")
        st.write("Integrated PACS/RIS platform with AI-assisted imaging analysis, automated reporting, and treatment planning for radiology, interventional procedures, and radiation therapy.")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="highlight-box">', unsafe_allow_html=True)
        st.subheader("Domain")
        st.write("Healthcare Informatics / Medical Imaging")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="highlight-box">', unsafe_allow_html=True)
        st.subheader("Key Features")
        st.write("• AI-assisted imaging analysis")
        st.write("• Automated reporting")
        st.write("• Treatment planning")
        st.write("• Workflow orchestration")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Data Flow Diagram
    st.markdown('<h2 class="section-header">Data Flow</h2>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div style="background-color: #e6f3ff; padding: 1rem; border-radius: 0.5rem; text-align: center;">', unsafe_allow_html=True)
        st.subheader("Input")
        st.write("• Diagnostic orders")
        st.write("• Procedure results")
        st.write("• Therapy plans")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div style="background-color: #fff2e6; padding: 1rem; border-radius: 0.5rem; text-align: center;">', unsafe_allow_html=True)
        st.subheader("Processing")
        st.write("• AI analysis")
        st.write("• Workflow orchestration")
        st.write("• Structured reporting")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div style="background-color: #e6ffe6; padding: 1rem; border-radius: 0.5rem; text-align: center;">', unsafe_allow_html=True)
        st.subheader("Output")
        st.write("• Final reports")
        st.write("• Treatment plans")
        st.write("• Critical alerts")
        st.write("• Billing codes")
        st.markdown('</div>', unsafe_allow_html=True)

# Data Management Page
elif page == "Data Management":
    st.markdown('<h2 class="section-header">Data Management</h2>', unsafe_allow_html=True)
    
    # Sample data for demonstration
    procedures = ["CT Scan", "MRI", "X-Ray", "Ultrasound", "PET Scan", "Radiation Therapy"]
    departments = ["Radiology", "Cardiology", "Neurology", "Oncology", "Orthopedics"]
    
    # Create sample data
    data = []
    for i in range(50):
        data.append({
            "Patient ID": f"P{1000 + i}",
            "Procedure": random.choice(procedures),
            "Department": random.choice(departments),
            "Order Date": datetime.now() - timedelta(days=random.randint(1, 30)),
            "Status": random.choice(["Scheduled", "In Progress", "Completed", "Cancelled"]),
            "Priority": random.choice(["High", "Medium", "Low"])
        })
    
    df = pd.DataFrame(data)
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        selected_department = st.selectbox("Select Department", ["All"] + departments)
    
    with col2:
        selected_procedure = st.selectbox("Select Procedure", ["All"] + procedures)
    
    with col3:
        selected_status = st.selectbox("Select Status", ["All"] + ["Scheduled", "In Progress", "Completed", "Cancelled"])
    
    with col4:
        selected_priority = st.selectbox("Select Priority", ["All"] + ["High", "Medium", "Low"])
    
    # Apply filters
    filtered_df = df.copy()
    if selected_department != "All":
        filtered_df = filtered_df[filtered_df["Department"] == selected_department]
    if selected_procedure != "All":
        filtered_df = filtered_df[filtered_df["Procedure"] == selected_procedure]
    if selected_status != "All":
        filtered_df = filtered_df[filtered_df["Status"] == selected_status]
    if selected_priority != "All":
        filtered_df = filtered_df[filtered_df["Priority"] == selected_priority]
    
    # Display data
    st.dataframe(filtered_df, use_container_width=True)
    
    # Statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Procedures", len(filtered_df))
    
    with col2:
        st.metric("Completed", len(filtered_df[filtered_df["Status"] == "Completed"]))
    
    with col3:
        st.metric("In Progress", len(filtered_df[filtered_df["Status"] == "In Progress"]))
    
    with col4:
        st.metric("Scheduled", len(filtered_df[filtered_df["Status"] == "Scheduled"]))

# AI Analysis Page
elif page == "AI Analysis":
    st.markdown('<h2 class="section-header">AI-Assisted Imaging Analysis</h2>', unsafe_allow_html=True)
    
    # Upload section
    st.subheader("Upload Medical Images")
    uploaded_file = st.file_uploader("Choose an image file", type=["png", "jpg", "jpeg", "dcm"])
    
    if uploaded_file is not None:
        # Display uploaded image
        st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
        
        # AI Analysis Options
        st.subheader("AI Analysis Options")
        analysis_type = st.selectbox("Select Analysis Type", 
                                    ["Tumor Detection", "Fracture Detection", "Organ Segmentation", "Pathology Classification"])
        
        # Run Analysis button
        if st.button("Run AI Analysis"):
            st.success("AI Analysis Completed!")
            
            # Display results (simulated)
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Analysis Results")
                st.write(f"**Analysis Type:** {analysis_type}")
                st.write("**Findings:** No significant abnormalities detected.")
                st.write("**Confidence Score:** 94.5%")
                st.write("**Recommendations:** Routine follow-up in 6 months.")
            
            with col2:
                # Create a sample visualization
                fig = go.Figure()
                categories = ['Tumor', 'Fracture', 'Inflammation', 'Normal']
                values = [5, 15, 25, 55]  # Simulated percentages
                
                fig.add_trace(go.Bar(
                    x=categories,
                    y=values,
                    marker_color=['red', 'orange', 'yellow', 'green']
                ))
                
                fig.update_layout(
                    title="AI Analysis Confidence Scores",
                    xaxis_title="Findings",
                    yaxis_title="Confidence (%)",
                    height=300
                )
                
                st.plotly_chart(fig, use_container_width=True)
    
    # Sample AI Models
    st.markdown('<h2 class="section-header">Available AI Models</h2>', unsafe_allow_html=True)
    
    models = [
        {"Name": "DeepLesion", "Description": "Detection of lesions in CT scans", "Accuracy": "92%"},
        {"Name": "CheXNet", "Description": "Detection of pneumonia from chest X-rays", "Accuracy": "88%"},
        {"Name": "BrainSeg", "Description": "Brain tumor segmentation in MRI", "Accuracy": "95%"},
        {"Name": "FractureDetect", "Description": "Fracture detection in X-rays", "Accuracy": "89%"}
    ]
    
    for model in models:
        with st.expander(f"{model['Name']} - Accuracy: {model['Accuracy']}"):
            st.write(model["Description"])

# Reports & Analytics Page
elif page == "Reports & Analytics":
    st.markdown('<h2 class="section-header">Reports & Analytics</h2>', unsafe_allow_html=True)
    
    # Sample data for analytics
    procedures = ["CT Scan", "MRI", "X-Ray", "Ultrasound", "PET Scan", "Radiation Therapy"]
    departments = ["Radiology", "Cardiology", "Neurology", "Oncology", "Orthopedics"]
    
    # Generate sample data
    procedure_counts = {proc: random.randint(50, 200) for proc in procedures}
    department_counts = {dept: random.randint(30, 150) for dept in departments}
    
    # Create visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Procedure distribution pie chart
        fig1 = px.pie(
            values=list(procedure_counts.values()),
            names=list(procedure_counts.keys()),
            title="Procedure Distribution"
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Department workload bar chart
        fig2 = px.bar(
            x=list(department_counts.keys()),
            y=list(department_counts.values()),
            title="Department Workload",
            labels={"x": "Department", "y": "Number of Procedures"}
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Monthly trend (sample data)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    monthly_data = {
        "CT Scan": [45, 52, 48, 60, 55, 58],
        "MRI": [35, 38, 42, 45, 40, 43],
        "X-Ray": [120, 115, 125, 130, 128, 135]
    }
    
    st.subheader("Monthly Procedure Trends")
    fig3 = go.Figure()
    for procedure, counts in monthly_data.items():
        fig3.add_trace(go.Scatter(x=months, y=counts, mode='lines+markers', name=procedure))
    
    fig3.update_layout(
        xaxis_title="Month",
        yaxis_title="Number of Procedures",
        height=400
    )
    st.plotly_chart(fig3, use_container_width=True)
    
    # Report generation
    st.markdown('<h2 class="section-header">Report Generation</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        report_type = st.selectbox("Report Type", 
                                  ["Procedure Summary", "Department Performance", "AI Analysis Summary", "Billing Report"])
        
        date_range = st.date_input("Select Date Range", 
                                  [datetime.now() - timedelta(days=30), datetime.now()])
    
    with col2:
        format_type = st.selectbox("Export Format", ["PDF", "CSV", "Excel"])
        
        if st.button("Generate Report"):
            st.success(f"{report_type} generated successfully!")
            st.info("Download link would be available here in a real application.")

# Footer
st.markdown("---")
st.markdown("DTIS - Diagnostics & Therapeutic Information System | Healthcare Informatics Platform")