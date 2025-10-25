import streamlit as st
import pandas as pd
import datetime
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
import random

# -------------------- Page Config --------------------
st.set_page_config(
    page_title="Laboratory Information System",
    page_icon="🔬",
    layout="wide"
)

# -------------------- Professional Styling --------------------
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        background: #F8F9FA;
        border-radius: 10px;
    }
    .section-header {
        color: #2E86AB;
        border-bottom: 2px solid #2E86AB;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
    }
    .lab-card {
        background: #FFFFFF;
        padding: 1.5rem;
        margin: 1rem 0;
        border-radius: 8px;
        border: 1px solid #E9ECEF;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .status-pending {
        border-left: 6px solid #FFD700;
        background: #FFF9E6;
    }
    .status-in-progress {
        border-left: 6px solid #0066FF;
        background: #E6F0FF;
    }
    .status-completed {
        border-left: 6px solid #00AA00;
        background: #E6FFE6;
    }
    .status-critical {
        border-left: 6px solid #FF0000;
        background: #FFE6E6;
    }
    .sample-card {
        background: #F8F9FA;
        padding: 1rem;
        border-radius: 6px;
        margin: 0.5rem 0;
        border-left: 4px solid #2E86AB;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- Laboratory Database --------------------
LAB_TESTS = {
    "Hematology": {
        "CBC": {
            "test_code": "CBC",
            "description": "Complete Blood Count",
            "specimen": "Blood",
            "container": "Lavender Top",
            "volume": "3mL",
            "turnaround_time": 2,
            "price": 1200,
            "parameters": ["WBC", "RBC", "Hemoglobin", "Hematocrit", "Platelets"]
        },
        "ESR": {
            "test_code": "ESR",
            "description": "Erythrocyte Sedimentation Rate",
            "specimen": "Blood",
            "container": "Black Top",
            "volume": "2mL",
            "turnaround_time": 1,
            "price": 800,
            "parameters": ["ESR"]
        }
    },
    "Biochemistry": {
        "LFT": {
            "test_code": "LFT",
            "description": "Liver Function Test",
            "specimen": "Blood",
            "container": "Red Top",
            "volume": "4mL",
            "turnaround_time": 4,
            "price": 1500,
            "parameters": ["ALT", "AST", "ALP", "Total Bilirubin", "Albumin"]
        },
        "RFT": {
            "test_code": "RFT",
            "description": "Renal Function Test",
            "specimen": "Blood",
            "container": "Red Top",
            "volume": "4mL",
            "turnaround_time": 4,
            "price": 1400,
            "parameters": ["Urea", "Creatinine", "Sodium", "Potassium"]
        },
        "Blood Glucose": {
            "test_code": "GLUC",
            "description": "Blood Glucose",
            "specimen": "Blood",
            "container": "Gray Top",
            "volume": "2mL",
            "turnaround_time": 1,
            "price": 600,
            "parameters": ["Glucose"]
        }
    },
    "Microbiology": {
        "Culture & Sensitivity": {
            "test_code": "C&S",
            "description": "Culture and Sensitivity",
            "specimen": "Variable",
            "container": "Sterile Container",
            "volume": "As per site",
            "turnaround_time": 48,
            "price": 2500,
            "parameters": ["Organism", "Sensitivity"]
        },
        "Urine R/E": {
            "test_code": "URINE",
            "description": "Urine Routine Examination",
            "specimen": "Urine",
            "container": "Sterile Container",
            "volume": "10mL",
            "turnaround_time": 2,
            "price": 900,
            "parameters": ["Color", "Appearance", "Protein", "Glucose", "Microscopy"]
        }
    }
}

# Normal reference ranges
REFERENCE_RANGES = {
    "WBC": {"low": 4.0, "high": 11.0, "unit": "x10³/μL"},
    "RBC": {"low": 4.5, "high": 6.0, "unit": "x10⁶/μL"},
    "Hemoglobin": {"low": 13.0, "high": 17.0, "unit": "g/dL"},
    "Hematocrit": {"low": 40.0, "high": 52.0, "unit": "%"},
    "Platelets": {"low": 150, "high": 450, "unit": "x10³/μL"},
    "ESR": {"low": 0, "high": 20, "unit": "mm/hr"},
    "ALT": {"low": 7, "high": 56, "unit": "U/L"},
    "AST": {"low": 5, "high": 40, "unit": "U/L"},
    "ALP": {"low": 44, "high": 147, "unit": "U/L"},
    "Total Bilirubin": {"low": 0.1, "high": 1.2, "unit": "mg/dL"},
    "Albumin": {"low": 3.4, "high": 5.4, "unit": "g/dL"},
    "Urea": {"low": 7, "high": 20, "unit": "mg/dL"},
    "Creatinine": {"low": 0.6, "high": 1.3, "unit": "mg/dL"},
    "Sodium": {"low": 135, "high": 145, "unit": "mmol/L"},
    "Potassium": {"low": 3.5, "high": 5.1, "unit": "mmol/L"},
    "Glucose": {"low": 70, "high": 100, "unit": "mg/dL"}
}

# -------------------- Initialize Session State --------------------
if "test_orders" not in st.session_state:
    st.session_state.test_orders = []

if "samples" not in st.session_state:
    st.session_state.samples = []

if "test_results" not in st.session_state:
    st.session_state.test_results = []

if "critical_alerts" not in st.session_state:
    st.session_state.critical_alerts = []

if "emr_updates" not in st.session_state:
    st.session_state.emr_updates = []

# -------------------- Helper Functions --------------------
def generate_order_id():
    return f"LAB{datetime.now().strftime('%Y%m%d')}{len(st.session_state.test_orders) + 1:03d}"

def generate_sample_id():
    return f"SMP{datetime.now().strftime('%Y%m%d')}{len(st.session_state.samples) + 1:03d}"

def create_test_order(patient_id, doctor_id, tests, priority, clinical_notes):
    """Create new test order"""
    order_id = generate_order_id()
    
    order = {
        "order_id": order_id,
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "tests": tests,
        "priority": priority,
        "clinical_notes": clinical_notes,
        "status": "Ordered",
        "billing_status": "Pending"
    }
    
    st.session_state.test_orders.append(order)
    
    # Generate EMR update
    st.session_state.emr_updates.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "patient_id": patient_id,
        "order_id": order_id,
        "update_type": "Lab Order Created",
        "details": f"Lab tests ordered: {', '.join([test['test_name'] for test in tests])}"
    })
    
    return order_id

def create_sample(order_id, patient_id, tests):
    """Create sample for testing"""
    sample_id = generate_sample_id()
    
    sample = {
        "sample_id": sample_id,
        "order_id": order_id,
        "patient_id": patient_id,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "tests": tests,
        "status": "Collected",
        "collection_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "collector_id": "PHLEB001"
    }
    
    st.session_state.samples.append(sample)
    return sample_id

def process_sample(sample_id, technician_id):
    """Process sample in laboratory"""
    sample = next((s for s in st.session_state.samples if s["sample_id"] == sample_id), None)
    
    if sample:
        sample["status"] = "In Progress"
        sample["technician_id"] = technician_id
        sample["processing_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Generate results (simulated)
        for test in sample["tests"]:
            test_code = test["test_code"]
            if test_code in [t["test_code"] for category in LAB_TESTS.values() for t in category.values()]:
                result_id = f"RES{datetime.now().strftime('%Y%m%d')}{len(st.session_state.test_results) + 1:03d}"
                
                # Simulate test results with some abnormal values
                results = {}
                for param in test.get("parameters", []):
                    if param in REFERENCE_RANGES:
                        ref = REFERENCE_RANGES[param]
                        # 20% chance of abnormal result for demonstration
                        if random.random() < 0.2:
                            if random.random() < 0.5:
                                results[param] = {
                                    "value": round(ref["low"] - random.uniform(1, 5), 2),
                                    "unit": ref["unit"],
                                    "status": "LOW"
                                }
                            else:
                                results[param] = {
                                    "value": round(ref["high"] + random.uniform(1, 10), 2),
                                    "unit": ref["unit"],
                                    "status": "HIGH"
                                }
                        else:
                            results[param] = {
                                "value": round(random.uniform(ref["low"], ref["high"]), 2),
                                "unit": ref["unit"],
                                "status": "NORMAL"
                            }
                
                result = {
                    "result_id": result_id,
                    "order_id": sample["order_id"],
                    "sample_id": sample_id,
                    "patient_id": sample["patient_id"],
                    "test_code": test_code,
                    "test_name": test["test_name"],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "results": results,
                    "technician_id": technician_id,
                    "status": "Completed",
                    "verified_by": None
                }
                
                st.session_state.test_results.append(result)
        
        sample["status"] = "Processed"

def verify_result(result_id, pathologist_id):
    """Verify test result by pathologist"""
    result = next((r for r in st.session_state.test_results if r["result_id"] == result_id), None)
    
    if result:
        result["verified_by"] = pathologist_id
        result["verification_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        result["status"] = "Verified"
        
        # Check for critical values and generate alerts
        critical_params = []
        for param, value_info in result["results"].items():
            if value_info["status"] in ["HIGH", "LOW"]:
                ref = REFERENCE_RANGES.get(param, {})
                current_value = value_info["value"]
                
                # Define critical thresholds (beyond reference ranges)
                if "low" in ref and "high" in ref:
                    if current_value < ref["low"] * 0.7 or current_value > ref["high"] * 1.5:
                        critical_params.append(f"{param}: {current_value} {value_info['unit']}")
        
        if critical_params:
            alert = {
                "alert_id": f"ALT{datetime.now().strftime('%Y%m%d')}{len(st.session_state.critical_alerts) + 1:03d}",
                "patient_id": result["patient_id"],
                "order_id": result["order_id"],
                "result_id": result_id,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "critical_parameters": critical_params,
                "status": "Active",
                "acknowledged_by": None
            }
            st.session_state.critical_alerts.append(alert)
        
        # Update EMR
        st.session_state.emr_updates.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "patient_id": result["patient_id"],
            "order_id": result["order_id"],
            "update_type": "Lab Result Available",
            "details": f"Test results available for {result['test_name']}"
        })

def calculate_billing(order_id):
    """Calculate billing for lab order"""
    order = next((o for o in st.session_state.test_orders if o["order_id"] == order_id), None)
    
    if order:
        total_amount = 0
        for test in order["tests"]:
            test_code = test["test_code"]
            for category in LAB_TESTS.values():
                if test_code in category:
                    total_amount += category[test_code]["price"]
        
        order["total_amount"] = total_amount
        order["billing_status"] = "Generated"
        
        return total_amount
    
    return 0

# -------------------- Main Application --------------------
st.markdown('<div class="main-header">🔬 Laboratory Information System</div>', unsafe_allow_html=True)

# Tabs for different LIS modules
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📋 Test Orders", "🧪 Sample Tracking", "📊 Results Entry", 
    "🚨 Critical Alerts", "💳 Billing", "📈 Analytics"
])

with tab1:
    st.markdown('<div class="section-header">Test Order Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.form("test_order_form"):
            st.subheader("New Test Order")
            
            patient_id = st.text_input("Patient ID*", placeholder="P001")
            doctor_id = st.text_input("Ordering Doctor ID*", placeholder="D001")
            priority = st.selectbox("Priority*", ["Routine", "Urgent", "Stat"])
            clinical_notes = st.text_area("Clinical Notes", placeholder="Relevant clinical information...")
            
            st.subheader("Select Tests")
            selected_tests = []
            
            for category, tests in LAB_TESTS.items():
                with st.expander(f"📁 {category}"):
                    for test_name, test_info in tests.items():
                        if st.checkbox(f"{test_info['test_code']} - {test_name}", key=f"test_{test_info['test_code']}"):
                            selected_tests.append({
                                "test_code": test_info["test_code"],
                                "test_name": test_name,
                                "specimen": test_info["specimen"],
                                "container": test_info["container"]
                            })
            
            submitted = st.form_submit_button("📥 Create Lab Order", use_container_width=True)
            
            if submitted:
                if patient_id and doctor_id and selected_tests:
                    order_id = create_test_order(patient_id, doctor_id, selected_tests, priority, clinical_notes)
                    st.success(f"✅ Lab Order **{order_id}** created successfully!")
                    
                    # Auto-create sample
                    sample_id = create_sample(order_id, patient_id, selected_tests)
                    st.info(f"🧪 Sample **{sample_id}** created for collection")
                else:
                    st.error("Please fill all required fields and select at least one test")
    
    with col2:
        st.subheader("Recent Orders")
        if st.session_state.test_orders:
            for order in reversed(st.session_state.test_orders[-5:]):
                status_class = f"status-{order['status'].lower().replace(' ', '-')}"
                st.markdown(f"""
                <div class="lab-card {status_class}">
                    <strong>Order: {order['order_id']}</strong><br>
                    <small>Patient: {order['patient_id']} | Doctor: {order['doctor_id']}</small><br>
                    <small>Tests: {len(order['tests'])} | Priority: {order['priority']}</small><br>
                    <small>Status: {order['status']} | Time: {order['timestamp']}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No test orders yet")

with tab2:
    st.markdown('<div class="section-header">Sample Tracking & Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Sample Processing")
        
        # Samples awaiting processing
        pending_samples = [s for s in st.session_state.samples if s["status"] in ["Collected", "In Progress"]]
        
        if pending_samples:
            for sample in pending_samples:
                status_class = f"status-{sample['status'].lower().replace(' ', '-')}"
                
                with st.container():
                    st.markdown(f"""
                    <div class="lab-card {status_class}">
                        <strong>Sample: {sample['sample_id']}</strong><br>
                        <small>Order: {sample['order_id']} | Patient: {sample['patient_id']}</small><br>
                        <small>Tests: {', '.join([test['test_name'] for test in sample['tests']])}</small><br>
                        <small>Status: {sample['status']} | Collected: {sample['collection_time']}</small>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if sample["status"] == "Collected":
                        tech_id = st.text_input("Technician ID", key=f"tech_{sample['sample_id']}", placeholder="TECH001")
                        if st.button("Start Processing", key=f"process_{sample['sample_id']}"):
                            if tech_id:
                                process_sample(sample["sample_id"], tech_id)
                                st.success(f"Sample {sample['sample_id']} processing started!")
                                st.rerun()
                            else:
                                st.error("Please enter Technician ID")
        
        else:
            st.success("No samples awaiting processing")
    
    with col2:
        st.subheader("Sample Status Overview")
        
        status_counts = {}
        for sample in st.session_state.samples:
            status = sample["status"]
            status_counts[status] = status_counts.get(status, 0) + 1
        
        if status_counts:
            for status, count in status_counts.items():
                st.metric(f"{status} Samples", count)
        else:
            st.info("No samples in system")

with tab3:
    st.markdown('<div class="section-header">Test Results & Verification</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Results Awaiting Verification")
        
        unverified_results = [r for r in st.session_state.test_results if r["status"] == "Completed"]
        
        if unverified_results:
            for result in unverified_results:
                with st.expander(f"🔬 {result['test_name']} - {result['result_id']}"):
                    st.write(f"**Patient:** {result['patient_id']} | **Order:** {result['order_id']}")
                    st.write(f"**Sample:** {result['sample_id']} | **Technician:** {result['technician_id']}")
                    
                    # Display results table
                    results_data = []
                    for param, value_info in result["results"].items():
                        ref = REFERENCE_RANGES.get(param, {})
                        status_icon = "🟢" if value_info["status"] == "NORMAL" else "🟡" if value_info["status"] == "HIGH" else "🔴"
                        results_data.append({
                            "Parameter": param,
                            "Value": f"{value_info['value']}",
                            "Unit": value_info["unit"],
                            "Reference Range": f"{ref.get('low', 'N/A')} - {ref.get('high', 'N/A')}",
                            "Status": f"{status_icon} {value_info['status']}"
                        })
                    
                    st.table(pd.DataFrame(results_data))
                    
                    pathologist_id = st.text_input("Pathologist ID", key=f"path_{result['result_id']}", placeholder="PATH001")
                    if st.button("Verify Result", key=f"verify_{result['result_id']}"):
                        if pathologist_id:
                            verify_result(result["result_id"], pathologist_id)
                            st.success(f"Result {result['result_id']} verified!")
                            st.rerun()
                        else:
                            st.error("Please enter Pathologist ID")
        else:
            st.success("All results have been verified")
    
    with col2:
        st.subheader("Verified Results")
        verified_results = [r for r in st.session_state.test_results if r["status"] == "Verified"]
        
        if verified_results:
            for result in verified_results[-3:]:
                st.markdown(f"""
                <div class="sample-card">
                    <strong>✅ {result['test_name']}</strong><br>
                    <small>Patient: {result['patient_id']}</small><br>
                    <small>Verified by: {result['verified_by']}</small><br>
                    <small>Time: {result.get('verification_time', 'N/A')}</small>
                </div>
                """, unsafe_allow_html=True)

with tab4:
    st.markdown('<div class="section-header">Critical Value Alerts</div>', unsafe_allow_html=True)
    
    active_alerts = [a for a in st.session_state.critical_alerts if a["status"] == "Active"]
    
    if active_alerts:
        st.error("**🚨 CRITICAL ALERTS REQUIRING ATTENTION**")
        
        for alert in active_alerts:
            st.markdown(f"""
            <div class="lab-card status-critical">
                <h4>🚨 CRITICAL ALERT - {alert['alert_id']}</h4>
                <p><strong>Patient:</strong> {alert['patient_id']} | <strong>Order:</strong> {alert['order_id']}</p>
                <p><strong>Critical Parameters:</strong></p>
                <ul>
            """, unsafe_allow_html=True)
            
            for param in alert["critical_parameters"]:
                st.markdown(f"<li>🔴 {param}</li>", unsafe_allow_html=True)
            
            st.markdown("""
                </ul>
                <p><strong>Time:</strong> {}</p>
            </div>
            """.format(alert["timestamp"]), unsafe_allow_html=True)
            
            acknowledged_by = st.text_input("Acknowledged by", key=f"ack_{alert['alert_id']}", placeholder="MD001")
            if st.button("Acknowledge Alert", key=f"ack_btn_{alert['alert_id']}"):
                if acknowledged_by:
                    alert["status"] = "Acknowledged"
                    alert["acknowledged_by"] = acknowledged_by
                    st.success(f"Alert {alert['alert_id']} acknowledged!")
                    st.rerun()
                else:
                    st.error("Please enter your ID")
    else:
        st.success("✅ No active critical alerts")

with tab5:
    st.markdown('<div class="section-header">Billing & Invoicing</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Bills")
        pending_orders = [o for o in st.session_state.test_orders if o.get("billing_status") == "Pending"]
        
        if pending_orders:
            for order in pending_orders:
                with st.expander(f"Order {order['order_id']} - {order['patient_id']}"):
                    st.write(f"**Doctor:** {order['doctor_id']} | **Priority:** {order['priority']}")
                    
                    # Calculate total
                    total = calculate_billing(order["order_id"])
                    
                    st.write("**Tests Ordered:**")
                    for test in order["tests"]:
                        test_info = None
                        for category in LAB_TESTS.values():
                            if test["test_code"] in category:
                                test_info = category[test["test_code"]]
                                break
                        
                        if test_info:
                            st.write(f"• {test['test_name']} - ₹{test_info['price']}")
                    
                    st.write(f"**Total Amount: ₹{total}**")
                    
                    if st.button("Generate Invoice", key=f"bill_{order['order_id']}"):
                        order["billing_status"] = "Invoiced"
                        st.success("Invoice generated successfully!")
                        st.rerun()
        else:
            st.info("No pending bills to generate")
    
    with col2:
        st.subheader("Billing Summary")
        total_orders = len(st.session_state.test_orders)
        billed_orders = len([o for o in st.session_state.test_orders if o.get("billing_status") == "Invoiced"])
        total_revenue = sum([o.get("total_amount", 0) for o in st.session_state.test_orders])
        
        st.metric("Total Orders", total_orders)
        st.metric("Billed Orders", billed_orders)
        st.metric("Total Revenue", f"₹{total_revenue:,.2f}")

with tab6:
    st.markdown('<div class="section-header">Laboratory Analytics</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Test Volume by Department")
        
        dept_counts = {}
        for order in st.session_state.test_orders:
            for test in order["tests"]:
                for dept, tests in LAB_TESTS.items():
                    if test["test_code"] in tests:
                        dept_counts[dept] = dept_counts.get(dept, 0) + 1
        
        if dept_counts:
            fig = px.pie(
                values=list(dept_counts.values()),
                names=list(dept_counts.keys()),
                title="Test Distribution by Department"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Turnaround Time Analysis")
        
        # Simulate some turnaround time data
        if st.session_state.test_results:
            st.metric("Average TAT", "4.2 hours")
            st.metric("Stat Tests TAT", "1.1 hours")
            st.metric("Routine Tests TAT", "6.8 hours")
        
        st.subheader("Quality Metrics")
        total_results = len(st.session_state.test_results)
        verified_results = len([r for r in st.session_state.test_results if r["status"] == "Verified"])
        
        if total_results > 0:
            verification_rate = (verified_results / total_results) * 100
            st.metric("Result Verification Rate", f"{verification_rate:.1f}%")

# -------------------- Footer --------------------
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; font-size: 0.9rem;'>"
    "🔬 Laboratory Information System v2.0 | Integrated Diagnostic Management"
    "</div>",
    unsafe_allow_html=True
)