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
    page_title="Purchase & Store Management System",
    page_icon="📦",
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
    .status-ordered { background-color: #cce7ff; color: #004085; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-delivered { background-color: #d1ecf1; color: #0c5460; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .stock-critical { background-color: #e74c3c; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .stock-low { background-color: #f39c12; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .stock-adequate { background-color: #27ae60; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .alert-critical { background-color: #e74c3c; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
    .alert-warning { background-color: #f39c12; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
    .alert-info { background-color: #3498db; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
    .item-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #3498db;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">📦 Purchase & Store Management System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Automated Procurement, Inventory Tracking & Supply Chain Optimization</div>', unsafe_allow_html=True)

# Sample data generation functions
def generate_inventory_data():
    categories = ['Medical Supplies', 'Pharmaceuticals', 'Equipment', 'Office Supplies', 'IT Hardware', 'Consumables']
    items = [
        {'Name': 'Surgical Masks', 'Category': 'Medical Supplies', 'Unit': 'Box'},
        {'Name': 'Paracetamol 500mg', 'Category': 'Pharmaceuticals', 'Unit': 'Tablets'},
        {'Name': 'IV Fluids', 'Category': 'Medical Supplies', 'Unit': 'Bottles'},
        {'Name': 'Laptop', 'Category': 'IT Hardware', 'Unit': 'Units'},
        {'Name': 'Printer Paper', 'Category': 'Office Supplies', 'Unit': 'Reams'},
        {'Name': 'Syringes', 'Category': 'Medical Supplies', 'Unit': 'Boxes'},
        {'Name': 'Antibiotics', 'Category': 'Pharmaceuticals', 'Unit': 'Bottles'},
        {'Name': 'Desk Chairs', 'Category': 'Equipment', 'Unit': 'Units'},
        {'Name': 'Hand Sanitizer', 'Category': 'Consumables', 'Unit': 'Bottles'},
        {'Name': 'Monitor', 'Category': 'IT Hardware', 'Unit': 'Units'}
    ]
    
    inventory = []
    for i, item in enumerate(items):
        min_stock = np.random.randint(10, 50)
        max_stock = np.random.randint(100, 500)
        current_stock = np.random.randint(5, 150)
        
        inventory.append({
            'Item_ID': f'ITEM-{1000 + i}',
            'Item_Name': item['Name'],
            'Category': item['Category'],
            'Unit': item['Unit'],
            'Current_Stock': current_stock,
            'Min_Stock_Level': min_stock,
            'Max_Stock_Level': max_stock,
            'Unit_Cost': np.random.uniform(1, 100),
            'Supplier': f'Supplier {np.random.randint(1, 6)}',
            'Storage_Location': f'Shelf-{np.random.randint(1, 10)}',
            'Last_Updated': datetime.now() - timedelta(days=np.random.randint(1, 30)),
            'Reordering_Point': min_stock * 1.5
        })
    return pd.DataFrame(inventory)

def generate_requisitions_data():
    departments = ['Emergency', 'ICU', 'Surgery', 'Pharmacy', 'Admin', 'IT', 'Lab']
    statuses = ['Pending', 'Approved', 'Rejected', 'Ordered', 'Delivered']
    priorities = ['High', 'Medium', 'Low']
    
    requisitions = []
    for i in range(50):
        req_date = datetime.now() - timedelta(days=np.random.randint(1, 60))
        approval_date = req_date + timedelta(days=np.random.randint(1, 7)) if np.random.random() > 0.3 else None
        
        requisitions.append({
            'Requisition_ID': f'REQ-{5000 + i}',
            'Item_Name': np.random.choice(['Surgical Masks', 'Paracetamol', 'IV Fluids', 'Laptop', 'Printer Paper']),
            'Category': np.random.choice(['Medical Supplies', 'Pharmaceuticals', 'IT Hardware', 'Office Supplies']),
            'Quantity': np.random.randint(5, 100),
            'Department': np.random.choice(departments),
            'Requested_By': f'User {np.random.randint(1, 20)}',
            'Request_Date': req_date,
            'Approval_Date': approval_date,
            'Status': np.random.choice(statuses, p=[0.2, 0.4, 0.1, 0.2, 0.1]),
            'Priority': np.random.choice(priorities, p=[0.2, 0.5, 0.3]),
            'Approved_By': f'Manager {np.random.choice(["A", "B", "C"])}' if approval_date else None,
            'Urgency': np.random.choice(['Routine', 'Urgent', 'Emergency'], p=[0.6, 0.3, 0.1]),
            'Justification': f'Required for {np.random.choice(["patient care", "routine maintenance", "project implementation"])}'
        })
    return pd.DataFrame(requisitions)

def generate_purchase_orders_data():
    vendors = ['MediSupply Corp', 'PharmaDist Ltd', 'TechSolutions Inc', 'OfficeWorld', 'Global Medical']
    statuses = ['Draft', 'Sent', 'Confirmed', 'Shipped', 'Delivered', 'Cancelled']
    
    purchase_orders = []
    for i in range(30):
        po_date = datetime.now() - timedelta(days=np.random.randint(1, 45))
        delivery_date = po_date + timedelta(days=np.random.randint(7, 30))
        
        purchase_orders.append({
            'PO_ID': f'PO-{8000 + i}',
            'Vendor': np.random.choice(vendors),
            'Total_Amount': np.random.uniform(500, 10000),
            'PO_Date': po_date,
            'Expected_Delivery': delivery_date,
            'Actual_Delivery': delivery_date + timedelta(days=np.random.randint(-2, 5)) if np.random.random() > 0.3 else None,
            'Status': np.random.choice(statuses, p=[0.1, 0.2, 0.3, 0.2, 0.15, 0.05]),
            'Items_Count': np.random.randint(1, 10),
            'Department': np.random.choice(['Emergency', 'ICU', 'Surgery', 'Pharmacy', 'Admin']),
            'Approved_By': f'Director {np.random.choice(["X", "Y", "Z"])}',
            'Payment_Terms': np.random.choice(['Net 30', 'Net 45', 'Net 60', 'Immediate']),
            'Shipping_Method': np.random.choice(['Express', 'Standard', 'Courier'])
        })
    return pd.DataFrame(purchase_orders)

def generate_suppliers_data():
    categories = ['Medical', 'Pharmaceutical', 'IT', 'Office', 'Equipment']
    
    suppliers = []
    for i in range(15):
        suppliers.append({
            'Supplier_ID': f'SUP-{2000 + i}',
            'Supplier_Name': f'Supplier {i+1} Corp',
            'Category': np.random.choice(categories),
            'Contact_Person': f'Person {i+1}',
            'Email': f'contact@supplier{i+1}.com',
            'Phone': f'555-{np.random.randint(100, 999)}-{np.random.randint(1000, 9999)}',
            'Rating': np.random.uniform(3, 5),
            'Delivery_Time_Days': np.random.randint(1, 14),
            'Payment_Terms': np.random.choice(['Net 30', 'Net 45', 'Net 60']),
            'Status': np.random.choice(['Active', 'Inactive', 'Under Review'], p=[0.8, 0.1, 0.1]),
            'Last_Order_Date': datetime.now() - timedelta(days=np.random.randint(1, 90))
        })
    return pd.DataFrame(suppliers)

# Load sample data
inventory_data = generate_inventory_data()
requisitions_data = generate_requisitions_data()
purchase_orders_data = generate_purchase_orders_data()
suppliers_data = generate_suppliers_data()

# Calculate KPIs
def calculate_procurement_kpis():
    total_items = len(inventory_data)
    critical_stock = len(inventory_data[inventory_data['Current_Stock'] <= inventory_data['Min_Stock_Level']])
    low_stock = len(inventory_data[
        (inventory_data['Current_Stock'] > inventory_data['Min_Stock_Level']) & 
        (inventory_data['Current_Stock'] <= inventory_data['Reordering_Point'])
    ])
    
    total_requisitions = len(requisitions_data)
    pending_requisitions = len(requisitions_data[requisitions_data['Status'] == 'Pending'])
    total_po_value = purchase_orders_data['Total_Amount'].sum()
    
    on_time_delivery = len(purchase_orders_data[
        (purchase_orders_data['Actual_Delivery'] <= purchase_orders_data['Expected_Delivery']) & 
        (purchase_orders_data['Status'] == 'Delivered')
    ])
    total_delivered = len(purchase_orders_data[purchase_orders_data['Status'] == 'Delivered'])
    on_time_rate = (on_time_delivery / total_delivered * 100) if total_delivered > 0 else 0
    
    return {
        'Total_Inventory_Items': total_items,
        'Critical_Stock_Items': critical_stock,
        'Low_Stock_Items': low_stock,
        'Total_Requisitions': total_requisitions,
        'Pending_Requisitions': pending_requisitions,
        'Total_PO_Value': total_po_value,
        'On_Time_Delivery_Rate': on_time_rate,
        'Inventory_Value': (inventory_data['Current_Stock'] * inventory_data['Unit_Cost']).sum()
    }

procurement_kpis = calculate_procurement_kpis()

# Sidebar for navigation
st.sidebar.title("🔧 Navigation")
section = st.sidebar.radio("Select Section:", [
    "📊 Procurement Dashboard",
    "📋 Requisition Management", 
    "🛒 Purchase Order Processing",
    "📦 Inventory Management",
    "🏢 Supplier Management",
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

category_filter = st.sidebar.multiselect(
    "Category:",
    inventory_data['Category'].unique(),
    default=inventory_data['Category'].unique()
)

department_filter = st.sidebar.multiselect(
    "Department:",
    requisitions_data['Department'].unique(),
    default=requisitions_data['Department'].unique()
)

# Apply filters
if category_filter:
    inventory_data = inventory_data[inventory_data['Category'].isin(category_filter)]
    requisitions_data = requisitions_data[requisitions_data['Category'].isin(category_filter)]

if department_filter:
    requisitions_data = requisitions_data[requisitions_data['Department'].isin(department_filter)]

if len(date_range) == 2:
    start_date, end_date = date_range
    requisitions_data = requisitions_data[
        (requisitions_data['Request_Date'] >= pd.to_datetime(start_date)) & 
        (requisitions_data['Request_Date'] <= pd.to_datetime(end_date))
    ]
    purchase_orders_data = purchase_orders_data[
        (purchase_orders_data['PO_Date'] >= pd.to_datetime(start_date)) & 
        (purchase_orders_data['PO_Date'] <= pd.to_datetime(end_date))
    ]

# Main application logic
if section == "📊 Procurement Dashboard":
    st.markdown('<div class="section-header">📊 Procurement & Inventory Dashboard</div>', unsafe_allow_html=True)
    
    # Top Level KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>📦 Inventory Items</h3>
            <h2>{procurement_kpis["Total_Inventory_Items"]}</h2>
            <p>Value: ${procurement_kpis["Inventory_Value"]:,.0f}</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>⚠ Stock Alerts</h3>
            <h2>{procurement_kpis["Critical_Stock_Items"]}</h2>
            <p>Low Stock: {procurement_kpis["Low_Stock_Items"]}</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>📋 Pending Requisitions</h3>
            <h2>{procurement_kpis["Pending_Requisitions"]}</h2>
            <p>Total: {procurement_kpis["Total_Requisitions"]}</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>🚚 On-Time Delivery</h3>
            <h2>{procurement_kpis["On_Time_Delivery_Rate"]:.1f}%</h2>
            <p>Supplier Performance</p>
        </div>
        ''', unsafe_allow_html=True)
    
    # Second Row Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total PO Value", f"${procurement_kpis['Total_PO_Value']:,.0f}", "+12.5%")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        urgent_requisitions = len(requisitions_data[requisitions_data['Urgency'] == 'Emergency'])
        st.metric("Emergency Requests", urgent_requisitions, "+2")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        active_suppliers = len(suppliers_data[suppliers_data['Status'] == 'Active'])
        st.metric("Active Suppliers", active_suppliers)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        avg_delivery_time = suppliers_data['Delivery_Time_Days'].mean()
        st.metric("Avg Delivery Time", f"{avg_delivery_time:.1f} days", "-0.5")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Stock Levels by Category")
        category_stock = inventory_data.groupby('Category')['Current_Stock'].sum().reset_index()
        fig = px.bar(category_stock, x='Category', y='Current_Stock',
                    color='Category', title='Current Stock Levels by Category')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📈 Requisition Trends")
        daily_requisitions = requisitions_data.groupby(
            pd.Grouper(key='Request_Date', freq='D')
        ).size().reset_index(name='Count')
        fig = px.line(daily_requisitions, x='Request_Date', y='Count',
                     title='Daily Requisition Volume')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Critical Alerts
    st.subheader("🚨 Critical Alerts & Notifications")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Stock alerts
        critical_stock = inventory_data[inventory_data['Current_Stock'] <= inventory_data['Min_Stock_Level']]
        if not critical_stock.empty:
            for _, item in critical_stock.head(3).iterrows():
                st.markdown(f'<div class="alert-critical">CRITICAL STOCK: {item["Item_Name"]} - {item["Current_Stock"]} {item["Unit"]}</div>', unsafe_allow_html=True)
        
        low_stock = inventory_data[
            (inventory_data['Current_Stock'] > inventory_data['Min_Stock_Level']) & 
            (inventory_data['Current_Stock'] <= inventory_data['Reordering_Point'])
        ]
        if not low_stock.empty:
            for _, item in low_stock.head(2).iterrows():
                st.markdown(f'<div class="alert-warning">LOW STOCK: {item["Item_Name"]} - {item["Current_Stock"]} {item["Unit"]}</div>', unsafe_allow_html=True)
    
    with col2:
        # Pending requisitions
        pending_req = requisitions_data[requisitions_data['Status'] == 'Pending']
        if not pending_req.empty:
            for _, req in pending_req.head(3).iterrows():
                st.markdown(f'<div class="alert-warning">PENDING: {req["Item_Name"]} - {req["Department"]}</div>', unsafe_allow_html=True)
        
        # Urgent requisitions
        urgent_req = requisitions_data[requisitions_data['Urgency'] == 'Emergency']
        if not urgent_req.empty:
            for _, req in urgent_req.head(2).iterrows():
                st.markdown(f'<div class="alert-critical">URGENT: {req["Item_Name"]} - {req["Department"]}</div>', unsafe_allow_html=True)
    
    with col3:
        # Delayed POs
        delayed_pos = purchase_orders_data[
            (purchase_orders_data['Expected_Delivery'] < datetime.now()) & 
            (purchase_orders_data['Status'] != 'Delivered')
        ]
        if not delayed_pos.empty:
            for _, po in delayed_pos.head(3).iterrows():
                days_late = (datetime.now() - po['Expected_Delivery']).days
                st.markdown(f'<div class="alert-warning">DELAYED PO: {po["PO_ID"]} - {days_late} days late</div>', unsafe_allow_html=True)

elif section == "📋 Requisition Management":
    st.markdown('<div class="section-header">📋 Requisition Management & Approval</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Requisition Queue")
        
        # Display requisitions with status badges
        for _, requisition in requisitions_data.head(10).iterrows():
            with st.container():
                col1, col2, col3 = st.columns([1, 2, 1])
                with col1:
                    st.write(f"{requisition['Requisition_ID']}")
                    st.write(f"Dept: {requisition['Department']}")
                    st.write(f"Priority: {requisition['Priority']}")
                with col2:
                    st.write(f"{requisition['Item_Name']}")
                    st.write(f"Qty: {requisition['Quantity']} | Category: {requisition['Category']}")
                    st.write(f"Requested: {requisition['Request_Date'].strftime('%Y-%m-%d')}")
                    st.write(f"Urgency: {requisition['Urgency']}")
                with col3:
                    status_class = f"status-{requisition['Status'].lower()}"
                    st.markdown(f'<div class="{status_class}">{requisition["Status"]}</div>', unsafe_allow_html=True)
                    if requisition['Approved_By']:
                        st.write(f"Approved by: {requisition['Approved_By']}")
                st.divider()
    
    with col2:
        st.subheader("New Requisition")
        with st.form("new_requisition"):
            item_name = st.text_input("Item Name")
            category = st.selectbox("Category", inventory_data['Category'].unique())
            quantity = st.number_input("Quantity", min_value=1, value=1)
            department = st.selectbox("Department", requisitions_data['Department'].unique())
            urgency = st.selectbox("Urgency", ["Routine", "Urgent", "Emergency"])
            justification = st.text_area("Justification")
            
            if st.form_submit_button("Submit Requisition"):
                # Auto-validation logic
                st.success("Requisition submitted successfully!")
                st.info("Auto-validation: Item availability and budget check completed")
        
        # Quick actions for approvers
        st.subheader("Approval Actions")
        selected_req = st.selectbox("Select Requisition to Action", 
                                  requisitions_data[requisitions_data['Status'] == 'Pending']['Requisition_ID'].head(5))
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Approve"):
                st.success(f"Requisition {selected_req} approved!")
        with col2:
            if st.button("❌ Reject"):
                st.error(f"Requisition {selected_req} rejected!")

elif section == "🛒 Purchase Order Processing":
    st.markdown('<div class="section-header">🛒 Purchase Order Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Purchase Orders")
        
        for _, po in purchase_orders_data.head(10).iterrows():
            with st.container():
                col1, col2, col3 = st.columns([1, 2, 1])
                with col1:
                    st.write(f"{po['PO_ID']}")
                    st.write(f"Vendor: {po['Vendor']}")
                    st.write(f"Items: {po['Items_Count']}")
                with col2:
                    st.write(f"Amount: ${po['Total_Amount']:,.2f}")
                    st.write(f"Order Date: {po['PO_Date'].strftime('%Y-%m-%d')}")
                    st.write(f"Expected: {po['Expected_Delivery'].strftime('%Y-%m-%d')}")
                    if po['Actual_Delivery']:
                        st.write(f"Delivered: {po['Actual_Delivery'].strftime('%Y-%m-%d')}")
                with col3:
                    status_class = f"status-{po['Status'].lower()}"
                    st.markdown(f'<div class="{status_class}">{po["Status"]}</div>', unsafe_allow_html=True)
                    st.write(f"Dept: {po['Department']}")
                st.divider()
    
    with col2:
        st.subheader("Create Purchase Order")
        with st.form("create_po"):
            vendor = st.selectbox("Vendor", suppliers_data[suppliers_data['Status'] == 'Active']['Supplier_Name'])
            department = st.selectbox("Department", requisitions_data['Department'].unique())
            items_count = st.number_input("Number of Items", min_value=1, value=1)
            total_amount = st.number_input("Total Amount ($)", min_value=0.0, value=1000.0)
            expected_delivery = st.date_input("Expected Delivery")
            payment_terms = st.selectbox("Payment Terms", ['Net 30', 'Net 45', 'Net 60', 'Immediate'])
            
            if st.form_submit_button("Create PO"):
                st.success("Purchase Order created successfully!")
                st.info("PO sent to vendor and inventory updated")
        
        # PO automation
        st.subheader("Auto-PO Generation")
        auto_approved = requisitions_data[
            (requisitions_data['Status'] == 'Approved') & 
            (requisitions_data['Urgency'] == 'Routine')
        ]
        if not auto_approved.empty:
            if st.button("🔄 Generate Auto-POs"):
                st.success(f"Generated {len(auto_approved)} purchase orders automatically!")

elif section == "📦 Inventory Management":
    st.markdown('<div class="section-header">📦 Inventory Tracking & Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Current Inventory")
        
        for _, item in inventory_data.iterrows():
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                with col1:
                    st.write(f"{item['Item_Name']}")
                    st.write(f"ID: {item['Item_ID']} | Category: {item['Category']}")
                    st.write(f"Location: {item['Storage_Location']} | Supplier: {item['Supplier']}")
                with col2:
                    stock_ratio = item['Current_Stock'] / item['Max_Stock_Level']
                    if stock_ratio <= 0.2:
                        st.markdown(f'<div class="stock-critical">{item["Current_Stock"]} {item["Unit"]}</div>', unsafe_allow_html=True)
                    elif stock_ratio <= 0.5:
                        st.markdown(f'<div class="stock-low">{item["Current_Stock"]} {item["Unit"]}</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="stock-adequate">{item["Current_Stock"]} {item["Unit"]}</div>', unsafe_allow_html=True)
                with col3:
                    st.write(f"Min: {item['Min_Stock_Level']}")
                    st.write(f"Max: {item['Max_Stock_Level']}")
                    st.write(f"Reorder: {item['Reordering_Point']:.0f}")
                with col4:
                    st.write(f"Cost: ${item['Unit_Cost']:.2f}")
                    st.write(f"Value: ${item['Current_Stock'] * item['Unit_Cost']:.2f}")
                st.progress(stock_ratio)
                st.divider()
    
    with col2:
        st.subheader("Inventory Actions")
        
        # Stock adjustment
        with st.form("stock_adjustment"):
            st.write("*Stock Adjustment*")
            item_select = st.selectbox("Select Item", inventory_data['Item_Name'])
            adjustment_type = st.selectbox("Adjustment Type", ["Receive Stock", "Issue Stock", "Damage", "Correction"])
            quantity = st.number_input("Quantity", min_value=1, value=1)
            reason = st.text_area("Reason")
            
            if st.form_submit_button("Update Stock"):
                st.success("Stock adjustment recorded!")
        
        # Inventory count
        st.subheader("Physical Count")
        with st.form("physical_count"):
            count_item = st.selectbox("Item for Count", inventory_data['Item_Name'])
            counted_qty = st.number_input("Counted Quantity", min_value=0, value=0)
            variance_reason = st.text_area("Variance Reason")
            
            if st.form_submit_button("Record Count"):
                st.success("Physical count recorded!")

elif section == "🏢 Supplier Management":
    st.markdown('<div class="section-header">🏢 Supplier Performance & Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Supplier Directory")
        
        for _, supplier in suppliers_data.iterrows():
            with st.container():
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.write(f"{supplier['Supplier_Name']}")
                    st.write(f"ID: {supplier['Supplier_ID']} | Category: {supplier['Category']}")
                    st.write(f"Contact: {supplier['Contact_Person']} | {supplier['Email']}")
                with col2:
                    st.write(f"Rating: {supplier['Rating']:.1f} ⭐")
                    st.write(f"Delivery: {supplier['Delivery_Time_Days']} days")
                    st.write(f"Terms: {supplier['Payment_Terms']}")
                with col3:
                    status_color = "status-active" if supplier['Status'] == 'Active' else "status-pending" if supplier['Status'] == 'Under Review' else "status-rejected"
                    st.markdown(f'<div class="{status_color}">{supplier["Status"]}</div>', unsafe_allow_html=True)
                    st.write(f"Last Order: {supplier['Last_Order_Date'].strftime('%m/%d/%Y')}")
                st.divider()
    
    with col2:
        st.subheader("Add New Supplier")
        with st.form("new_supplier"):
            supplier_name = st.text_input("Supplier Name")
            category = st.selectbox("Supplier Category", suppliers_data['Category'].unique())
            contact_person = st.text_input("Contact Person")
            email = st.text_input("Email")
            phone = st.text_input("Phone")
            delivery_time = st.number_input("Delivery Time (days)", min_value=1, value=7)
            payment_terms = st.selectbox("Payment Terms", ['Net 30', 'Net 45', 'Net 60'])
            
            if st.form_submit_button("Add Supplier"):
                st.success("Supplier added successfully!")
        
        # Supplier performance
        st.subheader("Supplier Analytics")
        avg_rating = suppliers_data['Rating'].mean()
        st.metric("Average Supplier Rating", f"{avg_rating:.1f} ⭐")
        
        fast_delivery = len(suppliers_data[suppliers_data['Delivery_Time_Days'] <= 3])
        st.metric("Fast Delivery Suppliers", fast_delivery)

elif section == "📈 Analytics & Reports":
    st.markdown('<div class="section-header">📈 Procurement Analytics & Reporting</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Reports")
        report_type = st.selectbox("Report Type", [
            "Inventory Status Report",
            "Procurement Performance",
            "Supplier Evaluation",
            "Requisition Analysis",
            "Stock Movement Report",
            "Compliance Audit Report",
            "Cost Analysis Report"
        ])
        
        report_period = st.selectbox("Report Period", [
            "Last 30 Days", "Last Quarter", "Last 6 Months", "Last Year", "Custom Range"
        ])
        
        include_trends = st.checkbox("Include Trend Analysis", value=True)
        benchmark_comparison = st.checkbox("Include Benchmarks", value=True)
        
        if st.button("Generate Report"):
            with st.spinner("Generating comprehensive report..."):
                import time
                time.sleep(3)
                st.success("Report generated successfully!")
                
                # Sample report data
                report_data = pd.DataFrame({
                    'Metric': ['Inventory Turnover', 'Stockout Rate', 'Procurement Cycle Time', 
                              'Cost Savings', 'Supplier Performance', 'Requisition Approval Rate'],
                    'Value': ['5.2x', '2.1%', '7.3 days', '12.5%', '94.2%', '88.7%'],
                    'Benchmark': ['6.0x', '1.5%', '5.0 days', '15.0%', '95.0%', '90.0%'],
                    'Status': ['⚠', '⚠', '⚠', '✅', '✅', '✅']
                })
                
                st.dataframe(report_data, use_container_width=True)
    
    with col2:
        st.subheader("Cost Analysis")
        
        # Cost by category
        cost_by_category = inventory_data.groupby('Category').apply(
            lambda x: (x['Current_Stock'] * x['Unit_Cost']).sum()
        ).reset_index(name='Total_Value')
        
        fig = px