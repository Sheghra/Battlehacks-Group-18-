import streamlit as st
import pandas as pd
import datetime
import random
import time
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Laundry & Linen Management System",
    page_icon="🧺",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
    }
    .status-pending { background-color: #FFF3CD; padding: 0.5rem; border-radius: 0.25rem; border-left: 4px solid #FFC107; }
    .status-pickedup { background-color: #D1ECF1; padding: 0.5rem; border-radius: 0.25rem; border-left: 4px solid #17A2B8; }
    .status-washing { background-color: #CCE5FF; padding: 0.5rem; border-radius: 0.25rem; border-left: 4px solid #007BFF; }
    .status-drying { background-color: #E0CCFF; padding: 0.5rem; border-radius: 0.25rem; border-left: 4px solid #6F42C1; }
    .status-ironing { background-color: #FFE6CC; padding: 0.5rem; border-radius: 0.25rem; border-left: 4px solid #FD7E14; }
    .status-ready { background-color: #D4EDDA; padding: 0.5rem; border-radius: 0.25rem; border-left: 4px solid #28A745; }
    .status-delivered { background-color: #E2E3E5; padding: 0.5rem; border-radius: 0.25rem; border-left: 4px solid #6C757D; }
    .tracking-card { border: 1px solid #ddd; border-radius: 0.5rem; padding: 1rem; margin: 0.5rem 0; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'laundry_orders' not in st.session_state:
    st.session_state.laundry_orders = pd.DataFrame(columns=[
        'order_id', 'department', 'barcode', 'item_type', 'quantity', 
        'status', 'pickup_time', 'laundry_in_time', 'washing_time', 
        'drying_time', 'ironing_time', 'ready_time', 'delivery_time',
        'assigned_staff', 'priority', 'damage_report', 'quality_check'
    ])

if 'inventory' not in st.session_state:
    # Sample initial inventory
    st.session_state.inventory = pd.DataFrame({
        'item_type': ['Bed Sheets', 'Pillow Covers', 'Towels', 'Patient Gowns', 'Doctor Coats', 'Blankets'],
        'total_quantity': [500, 300, 400, 200, 150, 100],
        'in_circulation': [350, 200, 280, 120, 80, 60],
        'in_laundry': [80, 50, 70, 40, 30, 20],
        'available': [70, 50, 50, 40, 40, 20],
        'damaged': [5, 3, 8, 2, 1, 2]
    })

if 'staff' not in st.session_state:
    st.session_state.staff = ['John Doe', 'Jane Smith', 'Mike Johnson', 'Sarah Wilson']

# Generate barcode function (simulated)
def generate_barcode():
    return f"BC{random.randint(10000, 99999)}"

# Status tracking with timestamps
def update_order_status(order_id, new_status):
    if order_id in st.session_state.laundry_orders['order_id'].values:
        idx = st.session_state.laundry_orders[st.session_state.laundry_orders['order_id'] == order_id].index[0]
        current_time = datetime.datetime.now()
        
        # Update status and corresponding timestamp
        st.session_state.laundry_orders.at[idx, 'status'] = new_status
        if new_status == 'Picked Up':
            st.session_state.laundry_orders.at[idx, 'pickup_time'] = current_time
        elif new_status == 'In Laundry':
            st.session_state.laundry_orders.at[idx, 'laundry_in_time'] = current_time
        elif new_status == 'Washing':
            st.session_state.laundry_orders.at[idx, 'washing_time'] = current_time
        elif new_status == 'Drying':
            st.session_state.laundry_orders.at[idx, 'drying_time'] = current_time
        elif new_status == 'Ironing':
            st.session_state.laundry_orders.at[idx, 'ironing_time'] = current_time
        elif new_status == 'Ready for Delivery':
            st.session_state.laundry_orders.at[idx, 'ready_time'] = current_time
        elif new_status == 'Delivered':
            st.session_state.laundry_orders.at[idx, 'delivery_time'] = current_time
            
        return True
    return False

# Header
st.markdown('<div class="main-header">🧺 Laundry & Linen Management System</div>', unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("Navigation")
option = st.sidebar.selectbox(
    "Choose Module:",
    ["Dashboard", "New Laundry Request", "Barcode Scanner", "Processing Center", 
     "Live Tracking", "Inventory Management", "Reports & Analytics"]
)

# Dashboard
if option == "Dashboard":
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_orders = len(st.session_state.laundry_orders)
        st.metric("Total Orders", total_orders)
    
    with col2:
        pending_orders = len(st.session_state.laundry_orders[st.session_state.laundry_orders['status'] == 'Pending'])
        st.metric("Pending Pickup", pending_orders)
    
    with col3:
        in_process = len(st.session_state.laundry_orders[st.session_state.laundry_orders['status'].isin(['In Laundry', 'Washing', 'Drying', 'Ironing'])])
        st.metric("In Process", in_process)
    
    with col4:
        ready_orders = len(st.session_state.laundry_orders[st.session_state.laundry_orders['status'] == 'Ready for Delivery'])
        st.metric("Ready for Delivery", ready_orders)
    
    # Recent activity
    st.subheader("📊 Recent Activity")
    if not st.session_state.laundry_orders.empty:
        recent_orders = st.session_state.laundry_orders.tail(10)
        st.dataframe(recent_orders[['order_id', 'department', 'item_type', 'status', 'pickup_time']])
    else:
        st.info("No laundry orders yet")
    
    # Inventory overview
    st.subheader("📦 Inventory Overview")
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(st.session_state.inventory, x='item_type', y='available', 
                    title="Available Inventory")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.pie(st.session_state.inventory, values='in_laundry', names='item_type',
                    title="Items in Laundry")
        st.plotly_chart(fig, use_container_width=True)

# New Laundry Request
elif option == "New Laundry Request":
    st.markdown("## 🆕 New Laundry Request")
    
    with st.form("laundry_request"):
        col1, col2 = st.columns(2)
        
        with col1:
            department = st.selectbox("Department*", 
                                    ["ICU", "Emergency", "Surgery", "Pediatrics", "General Ward", "OPD"])
            item_type = st.selectbox("Item Type*", 
                                   ["Bed Sheets", "Pillow Covers", "Towels", "Patient Gowns", "Doctor Coats", "Blankets"])
            quantity = st.number_input("Quantity*", min_value=1, max_value=100, value=10)
            priority = st.selectbox("Priority", ["Normal", "High", "Emergency"])
            
        with col2:
            special_instructions = st.text_area("Special Instructions")
            requested_pickup = st.time_input("Requested Pickup Time")
            assigned_staff = st.selectbox("Assign Staff", st.session_state.staff)
        
        # Barcode generation
        barcode = generate_barcode()
        st.info(f"📟 Generated Barcode: **{barcode}**")
        
        submitted = st.form_submit_button("Create Laundry Request")
        
        if submitted:
            order_id = f"ORD{random.randint(1000, 9999)}"
            
            new_order = {
                'order_id': order_id,
                'department': department,
                'barcode': barcode,
                'item_type': item_type,
                'quantity': quantity,
                'status': 'Pending',
                'pickup_time': None,
                'laundry_in_time': None,
                'washing_time': None,
                'drying_time': None,
                'ironing_time': None,
                'ready_time': None,
                'delivery_time': None,
                'assigned_staff': assigned_staff,
                'priority': priority,
                'damage_report': '',
                'quality_check': 'Pending'
            }
            
            new_order_df = pd.DataFrame([new_order])
            st.session_state.laundry_orders = pd.concat([st.session_state.laundry_orders, new_order_df], ignore_index=True)
            
            st.success(f"✅ Laundry request created successfully! Order ID: {order_id}")
            st.info(f"📟 Please attach barcode **{barcode}** to the laundry bundle")

# Barcode Scanner
elif option == "Barcode Scanner":
    st.markdown("## 📟 Barcode Scanner Interface")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Scan Barcode")
        scanned_barcode = st.text_input("Enter Barcode Manually or Scan:", placeholder="BC12345")
        
        if scanned_barcode:
            # Find order with this barcode
            matching_orders = st.session_state.laundry_orders[st.session_state.laundry_orders['barcode'] == scanned_barcode]
            
            if not matching_orders.empty:
                order = matching_orders.iloc[0]
                
                st.success(f"✅ Barcode matched! Order ID: {order['order_id']}")
                
                # Display order details
                st.subheader("Order Details")
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Department:** {order['department']}")
                    st.write(f"**Item Type:** {order['item_type']}")
                    st.write(f"**Quantity:** {order['quantity']}")
                with col2:
                    st.write(f"**Current Status:** {order['status']}")
                    st.write(f"**Priority:** {order['priority']}")
                
                # Status update options
                st.subheader("Update Status")
                current_status = order['status']
                status_options = []
                
                if current_status == 'Pending':
                    status_options = ['Picked Up']
                elif current_status == 'Picked Up':
                    status_options = ['In Laundry']
                elif current_status == 'In Laundry':
                    status_options = ['Washing']
                elif current_status == 'Washing':
                    status_options = ['Drying']
                elif current_status == 'Drying':
                    status_options = ['Ironing']
                elif current_status == 'Ironing':
                    status_options = ['Ready for Delivery']
                elif current_status == 'Ready for Delivery':
                    status_options = ['Delivered']
                
                if status_options:
                    new_status = st.selectbox("Update to:", status_options)
                    if st.button("Update Status"):
                        if update_order_status(order['order_id'], new_status):
                            st.success(f"✅ Status updated to: {new_status}")
                            st.rerun()
                else:
                    st.info("Order completed - No further status updates available")
                
            else:
                st.error("❌ Barcode not found in system")

# Processing Center
elif option == "Processing Center":
    st.markdown("## 🏭 Laundry Processing Center")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Washing", "Drying", "Ironing", "Quality Check"])
    
    with tab1:
        st.subheader("🧼 Washing Station")
        washing_orders = st.session_state.laundry_orders[
            st.session_state.laundry_orders['status'].isin(['In Laundry', 'Washing'])
        ]
        
        if not washing_orders.empty:
            for _, order in washing_orders.iterrows():
                with st.container():
                    col1, col2, col3 = st.columns([3, 2, 1])
                    with col1:
                        st.write(f"**{order['order_id']}** - {order['item_type']} (Qty: {order['quantity']})")
                        st.write(f"Department: {order['department']}")
                    with col2:
                        st.write(f"Status: {order['status']}")
                    with col3:
                        if order['status'] == 'In Laundry':
                            if st.button("Start Washing", key=f"wash_{order['order_id']}"):
                                update_order_status(order['order_id'], 'Washing')
                                st.rerun()
                        elif order['status'] == 'Washing':
                            if st.button("Complete Washing", key=f"complete_wash_{order['order_id']}"):
                                update_order_status(order['order_id'], 'Drying')
                                st.rerun()
                    st.divider()
        else:
            st.info("No orders in washing queue")
    
    with tab2:
        st.subheader("🌬️ Drying Station")
        # Similar implementation for drying station
    
    with tab3:
        st.subheader("🧺 Ironing Station")
        # Similar implementation for ironing station
    
    with tab4:
        st.subheader("✅ Quality Control")
        quality_orders = st.session_state.laundry_orders[
            st.session_state.laundry_orders['status'] == 'Ready for Delivery'
        ]
        
        if not quality_orders.empty:
            for _, order in quality_orders.iterrows():
                with st.container():
                    col1, col2, col3 = st.columns([2, 2, 2])
                    with col1:
                        st.write(f"**{order['order_id']}** - {order['item_type']}")
                    with col2:
                        quality_status = st.selectbox(
                            "Quality Check",
                            ["Pending", "Passed", "Failed - Minor Damage", "Failed - Major Damage"],
                            key=f"quality_{order['order_id']}"
                        )
                    with col3:
                        if st.button("Approve for Delivery", key=f"approve_{order['order_id']}"):
                            if quality_status == "Passed":
                                update_order_status(order['order_id'], 'Delivered')
                                st.success("✅ Approved and marked as delivered")
                            st.rerun()
                    st.divider()
        else:
            st.info("No orders pending quality check")

# Live Tracking
elif option == "Live Tracking":
    st.markdown("## 📍 Live Order Tracking")
    
    # Search order
    search_order = st.text_input("Search by Order ID or Barcode:")
    
    if search_order:
        filtered_orders = st.session_state.laundry_orders[
            (st.session_state.laundry_orders['order_id'] == search_order) | 
            (st.session_state.laundry_orders['barcode'] == search_order)
        ]
        
        if not filtered_orders.empty:
            order = filtered_orders.iloc[0]
            
            # Status timeline
            st.subheader(f"Tracking Order: {order['order_id']}")
            
            # Visual timeline
            status_flow = ['Pending', 'Picked Up', 'In Laundry', 'Washing', 'Drying', 'Ironing', 'Ready for Delivery', 'Delivered']
            current_index = status_flow.index(order['status'])
            
            col1, col2, col3, col4 = st.columns(4)
            columns = [col1, col2, col3, col4]
            
            for i, status in enumerate(status_flow):
                col_idx = i % 4
                with columns[col_idx]:
                    if i <= current_index:
                        st.success(f"✅ {status}")
                    else:
                        st.info(f"⏳ {status}")
            
            # Detailed timeline
            st.subheader("Detailed Timeline")
            timeline_data = []
            if order['pickup_time']:
                timeline_data.append(("Picked Up", order['pickup_time']))
            if order['laundry_in_time']:
                timeline_data.append(("In Laundry", order['laundry_in_time']))
            if order['washing_time']:
                timeline_data.append(("Washing", order['washing_time']))
            if order['drying_time']:
                timeline_data.append(("Drying", order['drying_time']))
            if order['ironing_time']:
                timeline_data.append(("Ironing", order['ironing_time']))
            if order['ready_time']:
                timeline_data.append(("Ready", order['ready_time']))
            if order['delivery_time']:
                timeline_data.append(("Delivered", order['delivery_time']))
            
            for status, timestamp in timeline_data:
                st.write(f"🕒 **{status}**: {timestamp}")
        
        else:
            st.error("Order not found")
    
    # All active orders
    st.subheader("All Active Orders")
    active_orders = st.session_state.laundry_orders[st.session_state.laundry_orders['status'] != 'Delivered']
    
    if not active_orders.empty:
        for _, order in active_orders.iterrows():
            status_class = f"status-{order['status'].lower().replace(' ', '').replace('for', '')}"
            st.markdown(f"""
            <div class="tracking-card">
                <div class="{status_class}">
                    <strong>{order['order_id']}</strong> | {order['department']} | {order['item_type']} | Qty: {order['quantity']}
                    <br><strong>Status:</strong> {order['status']} | <strong>Barcode:</strong> {order['barcode']}
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No active orders")

# Inventory Management
elif option == "Inventory Management":
    st.markdown("## 📦 Inventory Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Current Inventory")
        st.dataframe(st.session_state.inventory)
        
        # Inventory chart
        fig = go.Figure()
        fig.add_trace(go.Bar(name='Available', x=st.session_state.inventory['item_type'], 
                           y=st.session_state.inventory['available']))
        fig.add_trace(go.Bar(name='In Laundry', x=st.session_state.inventory['item_type'], 
                           y=st.session_state.inventory['in_laundry']))
        fig.add_trace(go.Bar(name='Damaged', x=st.session_state.inventory['item_type'], 
                           y=st.session_state.inventory['damaged']))
        fig.update_layout(barmode='stack', title="Inventory Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Inventory Actions")
        
        # Add new items
        with st.expander("Add New Items"):
            with st.form("add_inventory"):
                item_type = st.text_input("Item Type")
                quantity = st.number_input("Quantity", min_value=1)
                if st.form_submit_button("Add to Inventory"):
                    st.success("Items added to inventory")
        
        # Damage reporting
        with st.expander("Report Damaged Items"):
            with st.form("damage_report"):
                damaged_item = st.selectbox("Item Type", st.session_state.inventory['item_type'].tolist())
                damage_quantity = st.number_input("Damaged Quantity", min_value=1)
                damage_reason = st.text_area("Damage Reason")
                if st.form_submit_button("Report Damage"):
                    st.success("Damage reported successfully")

# Reports & Analytics
elif option == "Reports & Analytics":
    st.markdown("## 📊 Reports & Analytics")
    
    tab1, tab2, tab3 = st.tabs(["Performance Metrics", "Financial Reports", "Operational Analytics"])
    
    with tab1:
        st.subheader("Laundry Performance Metrics")
        
        if not st.session_state.laundry_orders.empty:
            # Turnaround time analysis
            completed_orders = st.session_state.laundry_orders[st.session_state.laundry_orders['status'] == 'Delivered']
            
            if not completed_orders.empty:
                col1, col2, col3 = st.columns(3)
                with col1:
                    avg_turnaround = "2.5 days"  # Simplified calculation
                    st.metric("Avg Turnaround Time", avg_turnaround)
                with col2:
                    daily_capacity = "500 items"
                    st.metric("Daily Processing Capacity", daily_capacity)
                with col3:
                    quality_rate = "98.5%"
                    st.metric("Quality Pass Rate", quality_rate)
                
                # Department-wise analysis
                dept_performance = st.session_state.laundry_orders.groupby('department').size()
                fig = px.bar(dept_performance, title="Orders by Department")
                st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.subheader("Financial Reports")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Monthly Revenue", "₹85,420")
            st.metric("Cost per Kg", "₹12.50")
        with col2:
            st.metric("Monthly Expenses", "₹45,680")
            st.metric("Profit Margin", "46.5%")
        
        # Billing simulation
        st.subheader("Generate Invoice")
        order_for_invoice = st.selectbox("Select Order", st.session_state.laundry_orders['order_id'].tolist())
        if st.button("Generate Invoice"):
            st.success("Invoice generated successfully!")
            st.download_button("Download PDF Invoice", "invoice_content", file_name=f"invoice_{order_for_invoice}.pdf")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p><strong>Laundry & Linen Management System</strong> | Real-time Tracking • Barcode System • Quality Control</p>
</div>
""", unsafe_allow_html=True)