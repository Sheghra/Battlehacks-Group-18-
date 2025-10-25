import streamlit as st
import pandas as pd
import datetime
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# -------------------- Page Config --------------------
st.set_page_config(page_title="Pharmacy Information System", layout="wide")

# -------------------- Custom Styling --------------------
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
    .alert-critical {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .alert-warning {
        background: linear-gradient(135deg, #ffd93d 0%, #ff9a3d 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .prescription-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #28a745;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- Initialize Session State --------------------
if 'inventory' not in st.session_state:
    st.session_state.inventory = pd.DataFrame({
        'Item ID': ['OX001', 'EP002', 'NS003', 'IN004', 'PP005'],
        'Item Name': ['Oxygen Cylinders', 'Epinephrine Pens', 'Normal Saline Bags', 'Insulin Vials', 'PPE Kits'],
        'Category': ['Respiratory', 'Emergency', 'IV Fluids', 'Diabetes', 'Safety'],
        'Initial Stock': [100, 500, 2000, 300, 1000],
        'Current Stock': [25, 120, 450, 85, 250],
        'Safety Threshold (%)': [30, 30, 30, 25, 20],
        'Unit Price': [150, 25, 8, 45, 12],
        'Status': ['Good', 'Good', 'Good', 'Good', 'Good']
    })

if 'e_prescriptions' not in st.session_state:
    st.session_state.e_prescriptions = []

if 'grn_details' not in st.session_state:
    st.session_state.grn_details = []

if 'transfer_requests' not in st.session_state:
    st.session_state.transfer_requests = []

if 'dispensing_records' not in st.session_state:
    st.session_state.dispensing_records = []

if 'bills' not in st.session_state:
    st.session_state.bills = []

if 'stock_alerts' not in st.session_state:
    st.session_state.stock_alerts = []

if 'transfer_confirmations' not in st.session_state:
    st.session_state.transfer_confirmations = []

if 'emr_updates' not in st.session_state:
    st.session_state.emr_updates = []

# -------------------- Helper Functions --------------------
def check_inventory():
    """Check inventory levels and generate alerts"""
    st.session_state.stock_alerts = []
    for idx, row in st.session_state.inventory.iterrows():
        safety_qty = (row['Initial Stock'] * row['Safety Threshold (%)'] / 100)
        if row['Current Stock'] <= safety_qty:
            alert_level = "CRITICAL" if row['Current Stock'] <= safety_qty * 0.5 else "WARNING"
            st.session_state.stock_alerts.append({
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'item_id': row['Item ID'],
                'item_name': row['Item Name'],
                'current_stock': row['Current Stock'],
                'safety_level': safety_qty,
                'alert_level': alert_level
            })
            
            # Update status
            st.session_state.inventory.loc[idx, 'Status'] = '⚠️ LOW STOCK' if alert_level == "WARNING" else '🔴 CRITICAL'

def process_e_prescription(patient_id, doctor_id, medications):
    """Process e-prescription and generate dispensing record"""
    prescription_id = f"RX{datetime.now().strftime('%Y%m%d')}{len(st.session_state.e_prescriptions) + 1:03d}"
    
    prescription = {
        'prescription_id': prescription_id,
        'patient_id': patient_id,
        'doctor_id': doctor_id,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'medications': medications,
        'status': 'Pending'
    }
    st.session_state.e_prescriptions.append(prescription)
    
    # Generate EMR update
    st.session_state.emr_updates.append({
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'patient_id': patient_id,
        'update_type': 'Prescription Issued',
        'details': f'Prescription {prescription_id} issued by Dr. {doctor_id}',
        'prescription_id': prescription_id
    })
    
    return prescription_id

def dispense_medication(prescription_id, pharmacist_id):
    """Dispense medications and update inventory"""
    prescription = next((p for p in st.session_state.e_prescriptions if p['prescription_id'] == prescription_id), None)
    
    if prescription and prescription['status'] == 'Pending':
        total_amount = 0
        dispensed_meds = []
        
        for med in prescription['medications']:
            # Find item in inventory
            item_idx = st.session_state.inventory[st.session_state.inventory['Item Name'] == med['drug']].index
            if not item_idx.empty:
                idx = item_idx[0]
                if st.session_state.inventory.loc[idx, 'Current Stock'] >= med['quantity']:
                    # Update inventory
                    st.session_state.inventory.loc[idx, 'Current Stock'] -= med['quantity']
                    
                    # Calculate cost
                    cost = med['quantity'] * st.session_state.inventory.loc[idx, 'Unit Price']
                    total_amount += cost
                    
                    dispensed_meds.append({
                        'drug': med['drug'],
                        'quantity': med['quantity'],
                        'unit_price': st.session_state.inventory.loc[idx, 'Unit Price'],
                        'total_cost': cost
                    })
        
        # Create dispensing record
        dispensing_record = {
            'dispensing_id': f"DISP{datetime.now().strftime('%Y%m%d')}{len(st.session_state.dispensing_records) + 1:03d}",
            'prescription_id': prescription_id,
            'patient_id': prescription['patient_id'],
            'pharmacist_id': pharmacist_id,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'medications': dispensed_meds,
            'total_amount': total_amount
        }
        st.session_state.dispensing_records.append(dispensing_record)
        
        # Update prescription status
        prescription['status'] = 'Dispensed'
        
        # Generate bill
        bill_id = f"BILL{datetime.now().strftime('%Y%m%d')}{len(st.session_state.bills) + 1:03d}"
        bill = {
            'bill_id': bill_id,
            'patient_id': prescription['patient_id'],
            'prescription_id': prescription_id,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'items': dispensed_meds,
            'total_amount': total_amount,
            'status': 'Generated'
        }
        st.session_state.bills.append(bill)
        
        # Update EMR
        st.session_state.emr_updates.append({
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'patient_id': prescription['patient_id'],
            'update_type': 'Medication Dispensed',
            'details': f'Medications dispensed for prescription {prescription_id}',
            'pharmacist_id': pharmacist_id
        })
        
        check_inventory()  # Recheck inventory after dispensing
        
        return dispensing_record
    
    return None

def process_grn(supplier_name, items_received):
    """Process Goods Received Note"""
    grn_id = f"GRN{datetime.now().strftime('%Y%m%d')}{len(st.session_state.grn_details) + 1:03d}"
    
    grn = {
        'grn_id': grn_id,
        'supplier_name': supplier_name,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'items_received': items_received
    }
    st.session_state.grn_details.append(grn)
    
    # Update inventory
    for item in items_received:
        item_idx = st.session_state.inventory[st.session_state.inventory['Item Name'] == item['item_name']].index
        if not item_idx.empty:
            idx = item_idx[0]
            st.session_state.inventory.loc[idx, 'Current Stock'] += item['quantity']
    
    check_inventory()  # Recheck inventory after GRN
    
    return grn_id

def process_transfer_request(from_dept, to_dept, items, reason):
    """Process transfer requests between departments"""
    transfer_id = f"TRF{datetime.now().strftime('%Y%m%d')}{len(st.session_state.transfer_requests) + 1:03d}"
    
    transfer_request = {
        'transfer_id': transfer_id,
        'from_department': from_dept,
        'to_department': to_dept,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'items': items,
        'reason': reason,
        'status': 'Pending'
    }
    st.session_state.transfer_requests.append(transfer_request)
    
    return transfer_id

def confirm_transfer(transfer_id, approver_id):
    """Confirm transfer and update inventory"""
    transfer = next((t for t in st.session_state.transfer_requests if t['transfer_id'] == transfer_id), None)
    
    if transfer and transfer['status'] == 'Pending':
        # Update inventory (simplified - in real scenario, would have department-wise inventory)
        for item in transfer['items']:
            item_idx = st.session_state.inventory[st.session_state.inventory['Item Name'] == item['item_name']].index
            if not item_idx.empty:
                idx = item_idx[0]
                # For demo, we'll just reduce main inventory
                st.session_state.inventory.loc[idx, 'Current Stock'] -= item['quantity']
        
        transfer['status'] = 'Completed'
        transfer['approved_by'] = approver_id
        transfer['completion_time'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Generate transfer confirmation
        confirmation = {
            'confirmation_id': f"TCF{datetime.now().strftime('%Y%m%d')}{len(st.session_state.transfer_confirmations) + 1:03d}",
            'transfer_id': transfer_id,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'details': f'Transfer from {transfer["from_department"]} to {transfer["to_department"]} completed'
        }
        st.session_state.transfer_confirmations.append(confirmation)
        
        check_inventory()
        
        return confirmation
    
    return None

# -------------------- Main Application --------------------
st.markdown('<div class="main-header">🏥 Pharmacy Information System</div>', unsafe_allow_html=True)

# Initial inventory check
check_inventory()

# Tabs for different functionalities
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Dashboard", "💊 E-Prescriptions", "📦 GRN Management", 
    "🔄 Transfers", "🧾 Billing", "📋 Records"
])

with tab1:
    st.subheader("Pharmacy Dashboard")
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_items = len(st.session_state.inventory)
        st.metric("Total Items", total_items)
    
    with col2:
        pending_prescriptions = len([p for p in st.session_state.e_prescriptions if p['status'] == 'Pending'])
        st.metric("Pending Prescriptions", pending_prescriptions)
    
    with col3:
        critical_alerts = len([a for a in st.session_state.stock_alerts if a['alert_level'] == 'CRITICAL'])
        st.metric("Critical Alerts", critical_alerts)
    
    with col4:
        total_sales = sum(bill['total_amount'] for bill in st.session_state.bills)
        st.metric("Total Sales", f"₹{total_sales:,.2f}")
    
    # Stock Alerts
    st.subheader("🚨 Stock Alerts")
    if st.session_state.stock_alerts:
        for alert in st.session_state.stock_alerts[-5:]:  # Show last 5 alerts
            alert_class = "alert-critical" if alert['alert_level'] == 'CRITICAL' else "alert-warning"
            st.markdown(f"""
            <div class="{alert_class}">
                <strong>{alert['alert_level']}:</strong> {alert['item_name']} 
                | Current: {alert['current_stock']} | Safety Level: {alert['safety_level']:.0f}
                | Time: {alert['timestamp']}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("No stock alerts at this time")
    
    # Inventory Overview
    st.subheader("📦 Inventory Overview")
    st.dataframe(st.session_state.inventory, use_container_width=True)

with tab2:
    st.subheader("💊 E-Prescription Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### New E-Prescription")
        with st.form("e_prescription_form"):
            patient_id = st.text_input("Patient ID")
            doctor_id = st.text_input("Doctor ID")
            
            st.markdown("**Add Medications:**")
            med_name = st.selectbox("Medication", st.session_state.inventory['Item Name'])
            med_quantity = st.number_input("Quantity", min_value=1, value=1)
            med_duration = st.text_input("Duration", placeholder="e.g., 7 days")
            med_instructions = st.text_input("Instructions", placeholder="e.g., After meals")
            
            if st.form_submit_button("Add Medication"):
                if 'current_meds' not in st.session_state:
                    st.session_state.current_meds = []
                
                st.session_state.current_meds.append({
                    'drug': med_name,
                    'quantity': med_quantity,
                    'duration': med_duration,
                    'instructions': med_instructions
                })
                st.success(f"Added {med_name} to prescription")
            
            if st.form_submit_button("💾 Save Prescription"):
                if patient_id and doctor_id and st.session_state.get('current_meds'):
                    prescription_id = process_e_prescription(patient_id, doctor_id, st.session_state.current_meds)
                    st.success(f"Prescription {prescription_id} created successfully!")
                    st.session_state.current_meds = []
                else:
                    st.error("Please fill all fields and add at least one medication")
    
    with col2:
        st.markdown("### Pending Prescriptions")
        pending_rx = [p for p in st.session_state.e_prescriptions if p['status'] == 'Pending']
        
        for prescription in pending_rx:
            with st.expander(f"Prescription {prescription['prescription_id']} - Patient {prescription['patient_id']}"):
                st.write(f"**Doctor:** {prescription['doctor_id']}")
                st.write(f"**Time:** {prescription['timestamp']}")
                
                for med in prescription['medications']:
                    st.write(f"• {med['drug']} - {med['quantity']} units - {med['duration']}")
                
                pharmacist_id = st.text_input("Pharmacist ID", key=f"pharm_{prescription['prescription_id']}")
                if st.button("Dispense Medications", key=f"disp_{prescription['prescription_id']}"):
                    if pharmacist_id:
                        result = dispense_medication(prescription['prescription_id'], pharmacist_id)
                        if result:
                            st.success(f"Medications dispensed! Bill generated.")
                            st.rerun()
                    else:
                        st.error("Please enter Pharmacist ID")

with tab3:
    st.subheader("📦 Goods Received Note (GRN) Management")
    
    with st.form("grn_form"):
        st.markdown("### New GRN Entry")
        supplier_name = st.text_input("Supplier Name")
        
        st.markdown("**Items Received:**")
        grn_item = st.selectbox("Item", st.session_state.inventory['Item Name'])
        grn_quantity = st.number_input("Quantity Received", min_value=1, value=10)
        grn_batch = st.text_input("Batch Number")
        
        if st.form_submit_button("➕ Add Item"):
            if 'grn_items' not in st.session_state:
                st.session_state.grn_items = []
            
            st.session_state.grn_items.append({
                'item_name': grn_item,
                'quantity': grn_quantity,
                'batch_number': grn_batch
            })
            st.success(f"Added {grn_item} to GRN")
        
        if st.form_submit_button("📥 Process GRN"):
            if supplier_name and st.session_state.get('grn_items'):
                grn_id = process_grn(supplier_name, st.session_state.grn_items)
                st.success(f"GRN {grn_id} processed successfully! Inventory updated.")
                st.session_state.grn_items = []
            else:
                st.error("Please fill all fields")

with tab4:
    st.subheader("🔄 Transfer Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### New Transfer Request")
        with st.form("transfer_form"):
            from_dept = st.selectbox("From Department", ["Main Pharmacy", "ICU Pharmacy", "ER Pharmacy", "Ward Pharmacy"])
            to_dept = st.selectbox("To Department", ["Main Pharmacy", "ICU Pharmacy", "ER Pharmacy", "Ward Pharmacy"])
            transfer_reason = st.text_area("Reason for Transfer")
            
            transfer_item = st.selectbox("Item to Transfer", st.session_state.inventory['Item Name'])
            transfer_qty = st.number_input("Transfer Quantity", min_value=1, value=1)
            
            if st.form_submit_button("📤 Submit Transfer Request"):
                if from_dept != to_dept:
                    transfer_id = process_transfer_request(from_dept, to_dept, 
                                                         [{'item_name': transfer_item, 'quantity': transfer_qty}], 
                                                         transfer_reason)
                    st.success(f"Transfer request {transfer_id} submitted!")
                else:
                    st.error("Source and destination departments cannot be the same")
    
    with col2:
        st.markdown("### Pending Transfers")
        pending_transfers = [t for t in st.session_state.transfer_requests if t['status'] == 'Pending']
        
        for transfer in pending_transfers:
            with st.expander(f"Transfer {transfer['transfer_id']}"):
                st.write(f"**From:** {transfer['from_department']} → **To:** {transfer['to_department']}")
                st.write(f"**Reason:** {transfer['reason']}")
                
                for item in transfer['items']:
                    st.write(f"• {item['item_name']} - {item['quantity']} units")
                
                approver_id = st.text_input("Approver ID", key=f"app_{transfer['transfer_id']}")
                if st.button("✅ Confirm Transfer", key=f"conf_{transfer['transfer_id']}"):
                    if approver_id:
                        confirmation = confirm_transfer(transfer['transfer_id'], approver_id)
                        if confirmation:
                            st.success(f"Transfer confirmed! {confirmation['confirmation_id']}")
                            st.rerun()
                    else:
                        st.error("Please enter Approver ID")

with tab5:
    st.subheader("🧾 Billing & Dispensing")
    
    if st.session_state.bills:
        for bill in st.session_state.bills[-5:]:  # Show last 5 bills
            with st.expander(f"Bill {bill['bill_id']} - Patient {bill['patient_id']}"):
                st.write(f"**Prescription:** {bill['prescription_id']}")
                st.write(f"**Time:** {bill['timestamp']}")
                
                for item in bill['items']:
                    st.write(f"• {item['drug']} - {item['quantity']} × ₹{item['unit_price']} = ₹{item['total_cost']}")
                
                st.write(f"**Total Amount:** ₹{bill['total_amount']:.2f}")
                
                if st.button("🖨️ Print Bill", key=f"print_{bill['bill_id']}"):
                    st.success("Bill sent to printer")

with tab6:
    st.subheader("📋 System Records")
    
    record_type = st.selectbox("View Records", [
        "Dispensing Records", "EMR Updates", "Transfer Confirmations", "GRN History"
    ])
    
    if record_type == "Dispensing Records":
        if st.session_state.dispensing_records:
            df = pd.DataFrame(st.session_state.dispensing_records)
            st.dataframe(df, use_container_width=True)
    
    elif record_type == "EMR Updates":
        if st.session_state.emr_updates:
            for update in st.session_state.emr_updates[-10:]:
                st.markdown(f"""
                <div class="metric-card">
                    <strong>{update['timestamp']}</strong> | Patient: {update['patient_id']}<br>
                    <strong>Type:</strong> {update['update_type']}<br>
                    <strong>Details:</strong> {update['details']}
                </div>
                """, unsafe_allow_html=True)
    
    elif record_type == "Transfer Confirmations":
        if st.session_state.transfer_confirmations:
            df = pd.DataFrame(st.session_state.transfer_confirmations)
            st.dataframe(df, use_container_width=True)
    
    elif record_type == "GRN History":
        if st.session_state.grn_details:
            df = pd.DataFrame(st.session_state.grn_details)
            st.dataframe(df, use_container_width=True)

# -------------------- Footer --------------------
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "🏥 Pharmacy Information System v3.0 | Integrated Inventory & Prescription Management"
    "</div>",
    unsafe_allow_html=True
)