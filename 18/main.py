import streamlit as st
import sqlite3
import pandas as pd
import datetime
import os
from datetime import datetime, timedelta

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Initialize databases
def init_databases():
    # Kitchen database
    kitchen_conn = sqlite3.connect('data/kitchen.db', check_same_thread=False)
    kitchen_cursor = kitchen_conn.cursor()
    
    # Inventory table
    kitchen_cursor.execute('''
    CREATE TABLE IF NOT EXISTS inventory (
        item_id TEXT PRIMARY KEY,
        item_name TEXT NOT NULL,
        category TEXT,
        current_stock REAL,
        unit TEXT,
        min_stock REAL,
        unit_cost REAL,
        last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Recipes table
    kitchen_cursor.execute('''
    CREATE TABLE IF NOT EXISTS recipes (
        recipe_id TEXT PRIMARY KEY,
        recipe_name TEXT NOT NULL,
        diet_type TEXT,
        ingredients TEXT,
        instructions TEXT,
        portion_size TEXT,
        cooking_time INTEGER,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Production plans table
    kitchen_cursor.execute('''
    CREATE TABLE IF NOT EXISTS production_plans (
        plan_id TEXT PRIMARY KEY,
        plan_date DATE,
        meal_type TEXT,
        patient_count INTEGER,
        staff_count INTEGER,
        recipes TEXT,
        status TEXT DEFAULT 'Planned',
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Tray tracking table
    kitchen_cursor.execute('''
    CREATE TABLE IF NOT EXISTS tray_tracking (
        tray_id TEXT PRIMARY KEY,
        patient_id TEXT,
        meal_type TEXT,
        diet_plan TEXT,
        status TEXT DEFAULT 'Preparing',
        prepared_time DATETIME,
        delivered_time DATETIME,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Waste tracking table
    kitchen_cursor.execute('''
    CREATE TABLE IF NOT EXISTS waste_tracking (
        waste_id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE,
        item_name TEXT,
        quantity REAL,
        unit TEXT,
        reason TEXT,
        cost_loss REAL,
        recorded_by TEXT,
        created_date DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    kitchen_conn.commit()
    
    # Add sample data if empty
    add_sample_data(kitchen_cursor, kitchen_conn)
    
    return kitchen_conn, kitchen_cursor

def add_sample_data(cursor, conn):
    # Sample inventory
    sample_inventory = [
        ('INV001', 'Rice', 'Grains', 50.0, 'kg', 10.0, 0.8),
        ('INV002', 'Wheat Flour', 'Grains', 25.0, 'kg', 5.0, 0.6),
        ('INV003', 'Lentils', 'Pulses', 15.0, 'kg', 3.0, 1.2),
        ('INV004', 'Vegetables', 'Produce', 20.0, 'kg', 5.0, 0.5),
        ('INV005', 'Milk', 'Dairy', 30.0, 'liters', 10.0, 0.7),
        ('INV006', 'Chicken', 'Protein', 10.0, 'kg', 2.0, 5.0),
        ('INV007', 'Fruits', 'Produce', 15.0, 'kg', 3.0, 1.0),
    ]
    
    for item in sample_inventory:
        cursor.execute('INSERT OR IGNORE INTO inventory VALUES (?, ?, ?, ?, ?, ?, ?, ?)', 
                      (*item, datetime.now()))
    
    # Sample recipes
    sample_recipes = [
        ('REC001', 'Vegetable Khichdi', 'Soft Diet', 
         'Rice:200g, Lentils:100g, Vegetables:300g, Spices:20g',
         'Cook rice and lentils with vegetables and spices', '1 bowl', 30),
        ('REC002', 'Grilled Chicken', 'High Protein',
         'Chicken:150g, Spices:15g, Oil:10ml',
         'Marinate and grill chicken', '1 serving', 25),
        ('REC003', 'Fruit Salad', 'Diabetic',
         'Fruits:200g, Yogurt:100g, Honey:10ml',
         'Chop fruits and mix with yogurt', '1 bowl', 10),
    ]
    
    for recipe in sample_recipes:
        cursor.execute('INSERT OR IGNORE INTO recipes VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                      (*recipe, datetime.now()))
    
    conn.commit()

# Fetch diet plans from diet database
def get_patient_diet_plans():
    try:
        diet_conn = sqlite3.connect('data/diet.db', check_same_thread=False)
        diet_cursor = diet_conn.cursor()
        diet_cursor.execute('SELECT patient_id, name, meal_plan FROM diet_plans')
        plans = diet_cursor.fetchall()
        diet_conn.close()
        return plans
    except:
        return []

# Kitchen Management Functions
def calculate_ingredient_requirements(patient_plans, staff_count=50):
    """Calculate total ingredient requirements based on patient diet plans"""
    ingredient_requirements = {}
    
    # Standard meal requirements (grams per person)
    standard_requirements = {
        'Rice': 150, 'Wheat Flour': 100, 'Lentils': 80, 'Vegetables': 200,
        'Milk': 200, 'Chicken': 120, 'Fruits': 150, 'Spices': 10, 'Oil': 15
    }
    
    total_people = len(patient_plans) + staff_count
    
    # Calculate for all people
    for ingredient, amount in standard_requirements.items():
        ingredient_requirements[ingredient] = amount * total_people / 1000  # Convert to kg
    
    return ingredient_requirements

def generate_production_plan(patient_plans, meal_type, plan_date):
    """Generate production plan based on patient diet plans"""
    plan_id = f"PLAN_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Calculate requirements
    requirements = calculate_ingredient_requirements(patient_plans)
    
    # Select appropriate recipes based on diet types
    recipes_needed = ["Vegetable Khichdi", "Grilled Chicken", "Fruit Salad"]
    
    production_plan = {
        'plan_id': plan_id,
        'plan_date': plan_date,
        'meal_type': meal_type,
        'patient_count': len(patient_plans),
        'staff_count': 50,  # Assuming 50 staff members
        'recipes': ', '.join(recipes_needed),
        'requirements': requirements
    }
    
    return production_plan

def check_inventory_availability(requirements, cursor):
    """Check if inventory is sufficient for production"""
    shortages = {}
    for item, required in requirements.items():
        cursor.execute('SELECT current_stock, min_stock FROM inventory WHERE item_name = ?', (item,))
        result = cursor.fetchone()
        if result:
            current_stock, min_stock = result
            if current_stock < required:
                shortages[item] = {
                    'required': required,
                    'available': current_stock,
                    'shortage': required - current_stock
                }
    return shortages

# Streamlit App
def main():
    st.set_page_config(page_title="Kitchen Management System", layout="wide")
    st.title("🏪 Comprehensive Kitchen Management System")
    
    # Initialize database
    kitchen_conn, kitchen_cursor = init_databases()
    
    # Sidebar navigation
    st.sidebar.title("Kitchen Operations")
    menu = st.sidebar.radio("Navigation", [
        "📊 Dashboard",
        "📋 Production Planning", 
        "📦 Inventory Management",
        "🍽️ Tray Tracking",
        "🗑️ Waste Management",
        "📈 Analytics & Reports"
    ])
    
    if menu == "📊 Dashboard":
        show_dashboard(kitchen_cursor)
    
    elif menu == "📋 Production Planning":
        show_production_planning(kitchen_cursor, kitchen_conn)
    
    elif menu == "📦 Inventory Management":
        show_inventory_management(kitchen_cursor, kitchen_conn)
    
    elif menu == "🍽️ Tray Tracking":
        show_tray_tracking(kitchen_cursor, kitchen_conn)
    
    elif menu == "🗑️ Waste Management":
        show_waste_management(kitchen_cursor, kitchen_conn)
    
    elif menu == "📈 Analytics & Reports":
        show_analytics(kitchen_cursor)
    
    kitchen_conn.close()

def show_dashboard(cursor):
    st.header("📊 Kitchen Operations Dashboard")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    # Total patients with diet plans
    patient_plans = get_patient_diet_plans()
    
    with col1:
        st.metric("Patients with Diet Plans", len(patient_plans))
    
    # Inventory status
    cursor.execute('SELECT COUNT(*) FROM inventory WHERE current_stock < min_stock')
    low_stock_items = cursor.fetchone()[0]
    
    with col2:
        st.metric("Low Stock Items", low_stock_items, delta_color="inverse")
    
    # Today's production
    today = datetime.now().date()
    cursor.execute('SELECT COUNT(*) FROM production_plans WHERE plan_date = ?', (today,))
    today_plans = cursor.fetchone()[0]
    
    with col3:
        st.metric("Today's Production Plans", today_plans)
    
    # Waste today
    cursor.execute('SELECT SUM(cost_loss) FROM waste_tracking WHERE date = ?', (today,))
    today_waste = cursor.fetchone()[0] or 0
    
    with col4:
        st.metric("Today's Waste Cost", f"₹{today_waste:.2f}")
    
    # Recent alerts
    st.subheader("🚨 Alerts & Notifications")
    
    # Low stock alerts
    cursor.execute('''
        SELECT item_name, current_stock, min_stock 
        FROM inventory 
        WHERE current_stock < min_stock
    ''')
    low_stock = cursor.fetchall()
    
    if low_stock:
        st.warning("**Low Stock Items:**")
        for item in low_stock:
            st.write(f"• {item[0]}: {item[1]} {item[2]} (Min: {item[2]})")
    else:
        st.success("✅ All inventory items are sufficiently stocked")
    
    # Today's diet plans summary
    st.subheader("🍽️ Today's Diet Plan Summary")
    if patient_plans:
        df_plans = pd.DataFrame(patient_plans, columns=['Patient ID', 'Name', 'Meal Plan'])
        st.dataframe(df_plans, use_container_width=True)
    else:
        st.info("No diet plans found for today")

def show_production_planning(cursor, conn):
    st.header("📋 Production Planning")
    
    # Get patient diet plans
    patient_plans = get_patient_diet_plans()
    
    col1, col2 = st.columns(2)
    
    with col1:
        plan_date = st.date_input("Plan Date", datetime.now().date())
        meal_type = st.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner"])
    
    with col2:
        staff_count = st.number_input("Staff Meal Count", min_value=0, value=50)
        production_notes = st.text_area("Production Notes")
    
    if st.button("🔄 Generate Production Plan", type="primary"):
        if patient_plans:
            # Generate production plan
            production_plan = generate_production_plan(patient_plans, meal_type, plan_date)
            
            # Calculate requirements
            requirements = calculate_ingredient_requirements(patient_plans, staff_count)
            
            # Check inventory
            shortages = check_inventory_availability(requirements, cursor)
            
            # Display production plan
            st.subheader("📋 Generated Production Plan")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.info(f"**Plan ID:** {production_plan['plan_id']}")
                st.info(f"**Meal Type:** {production_plan['meal_type']}")
                st.info(f"**Patient Count:** {production_plan['patient_count']}")
                st.info(f"**Staff Count:** {production_plan['staff_count']}")
            
            with col2:
                st.info(f"**Recipes Needed:** {production_plan['recipes']}")
                st.info(f"**Plan Date:** {production_plan['plan_date']}")
            
            # Display ingredient requirements
            st.subheader("🥬 Ingredient Requirements")
            req_df = pd.DataFrame(list(requirements.items()), columns=['Ingredient', 'Required (kg)'])
            st.dataframe(req_df, use_container_width=True)
            
            # Display shortages
            if shortages:
                st.subheader("⚠️ Inventory Shortages")
                shortage_df = pd.DataFrame([
                    {
                        'Item': item,
                        'Required': data['required'],
                        'Available': data['available'],
                        'Shortage': data['shortage']
                    }
                    for item, data in shortages.items()
                ])
                st.dataframe(shortage_df, use_container_width=True)
                
                # Generate purchase recommendations
                st.subheader("🛒 Purchase Recommendations")
                for item, data in shortages.items():
                    st.write(f"• **{item}**: {data['shortage']:.2f} kg needed")
            else:
                st.success("✅ Sufficient inventory for production")
            
            # Save production plan
            if st.button("💾 Save Production Plan"):
                cursor.execute('''
                    INSERT INTO production_plans (plan_id, plan_date, meal_type, patient_count, staff_count, recipes)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    production_plan['plan_id'],
                    production_plan['plan_date'],
                    production_plan['meal_type'],
                    production_plan['patient_count'],
                    production_plan['staff_count'],
                    production_plan['recipes']
                ))
                conn.commit()
                st.success("✅ Production plan saved successfully!")
        else:
            st.error("❌ No patient diet plans found!")

def show_inventory_management(cursor, conn):
    st.header("📦 Inventory Management")
    
    tab1, tab2, tab3 = st.tabs(["Current Inventory", "Add/Update Items", "Purchase Orders"])
    
    with tab1:
        st.subheader("📊 Current Inventory Status")
        
        cursor.execute('SELECT * FROM inventory ORDER BY category, item_name')
        inventory = cursor.fetchall()
        
        if inventory:
            df = pd.DataFrame(inventory, columns=[
                'ID', 'Item Name', 'Category', 'Current Stock', 'Unit', 
                'Min Stock', 'Unit Cost', 'Last Updated'
            ])
            
            # Add status column
            df['Status'] = df.apply(
                lambda row: '🟢 Adequate' if row['Current Stock'] >= row['Min Stock'] else '🔴 Low Stock', 
                axis=1
            )
            
            st.dataframe(df, use_container_width=True)
            
            # Inventory summary
            col1, col2, col3 = st.columns(3)
            total_items = len(df)
            low_stock_items = len(df[df['Current Stock'] < df['Min Stock']])
            total_value = (df['Current Stock'] * df['Unit Cost']).sum()
            
            with col1:
                st.metric("Total Items", total_items)
            with col2:
                st.metric("Low Stock Items", low_stock_items, delta_color="inverse")
            with col3:
                st.metric("Total Inventory Value", f"₹{total_value:.2f}")
        else:
            st.info("No inventory items found")
    
    with tab2:
        st.subheader("➕ Add/Update Inventory Item")
        
        col1, col2 = st.columns(2)
        
        with col1:
            item_id = st.text_input("Item ID")
            item_name = st.text_input("Item Name")
            category = st.selectbox("Category", ["Grains", "Pulses", "Produce", "Dairy", "Protein", "Spices", "Other"])
            unit = st.selectbox("Unit", ["kg", "liters", "pieces", "packets"])
        
        with col2:
            current_stock = st.number_input("Current Stock", min_value=0.0, value=0.0)
            min_stock = st.number_input("Minimum Stock", min_value=0.0, value=0.0)
            unit_cost = st.number_input("Unit Cost (₹)", min_value=0.0, value=0.0)
        
        if st.button("💾 Save Inventory Item", type="primary"):
            if item_id and item_name:
                cursor.execute('''
                    INSERT OR REPLACE INTO inventory 
                    (item_id, item_name, category, current_stock, unit, min_stock, unit_cost, last_updated)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (item_id, item_name, category, current_stock, unit, min_stock, unit_cost, datetime.now()))
                conn.commit()
                st.success("✅ Inventory item saved successfully!")
                st.rerun()
            else:
                st.error("❌ Please fill in Item ID and Item Name")

def show_tray_tracking(cursor, conn):
    st.header("🍽️ Tray Tracking System")
    
    # Get patient diet plans
    patient_plans = get_patient_diet_plans()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Prepare Patient Trays")
        
        if patient_plans:
            for patient_id, name, meal_plan in patient_plans:
                with st.expander(f"👤 {name} (ID: {patient_id})"):
                    st.write(f"**Diet Plan:** {meal_plan}")
                    
                    tray_id = f"TRAY_{patient_id}_{datetime.now().strftime('%H%M%S')}"
                    
                    if st.button(f"🍽️ Prepare Tray", key=f"prepare_{patient_id}"):
                        cursor.execute('''
                            INSERT INTO tray_tracking (tray_id, patient_id, meal_type, diet_plan, status, prepared_time)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (tray_id, patient_id, "Lunch", meal_plan, "Prepared", datetime.now()))
                        conn.commit()
                        st.success(f"✅ Tray prepared for {name}")
        
        else:
            st.info("No patient diet plans found")
    
    with col2:
        st.subheader("Tray Status")
        
        cursor.execute('SELECT * FROM tray_tracking ORDER BY created_date DESC LIMIT 10')
        trays = cursor.fetchall()
        
        if trays:
            for tray in trays:
                tray_id, patient_id, meal_type, diet_plan, status, prepared, delivered, created = tray
                
                status_color = {
                    'Preparing': '🟡',
                    'Prepared': '🟠', 
                    'Delivered': '🟢'
                }.get(status, '⚪')
                
                st.write(f"{status_color} **Tray {tray_id}**")
                st.write(f"Patient: {patient_id} | Status: {status}")
                st.write(f"Prepared: {prepared}")
                
                if status == "Prepared":
                    if st.button(f"🚚 Mark Delivered", key=f"deliver_{tray_id}"):
                        cursor.execute('''
                            UPDATE tray_tracking 
                            SET status = ?, delivered_time = ?
                            WHERE tray_id = ?
                        ''', ("Delivered", datetime.now(), tray_id))
                        conn.commit()
                        st.success("✅ Tray marked as delivered!")
                        st.rerun()
                
                st.markdown("---")
        else:
            st.info("No trays in progress")

def show_waste_management(cursor, conn):
    st.header("🗑️ Waste Tracking & Management")
    
    tab1, tab2 = st.tabs(["Record Waste", "Waste Analytics"])
    
    with tab1:
        st.subheader("📝 Record Food Waste")
        
        col1, col2 = st.columns(2)
        
        with col1:
            waste_date = st.date_input("Waste Date", datetime.now().date())
            item_name = st.text_input("Item Wasted")
            quantity = st.number_input("Quantity", min_value=0.0, value=0.0)
            unit = st.selectbox("Unit", ["kg", "liters", "pieces"])
        
        with col2:
            reason = st.selectbox("Waste Reason", [
                "Overproduction", "Spoilage", "Preparation Error", 
                "Patient Refusal", "Expired", "Other"
            ])
            unit_cost = st.number_input("Unit Cost (₹)", min_value=0.0, value=0.0)
            recorded_by = st.text_input("Recorded By")
        
        if st.button("📊 Record Waste", type="primary"):
            if item_name and quantity > 0:
                cost_loss = quantity * unit_cost
                
                cursor.execute('''
                    INSERT INTO waste_tracking (date, item_name, quantity, unit, reason, cost_loss, recorded_by)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (waste_date, item_name, quantity, unit, reason, cost_loss, recorded_by))
                conn.commit()
                
                st.error(f"⚠️ Waste recorded: {quantity} {unit} of {item_name}")
                st.error(f"💰 Cost loss: ₹{cost_loss:.2f}")
            else:
                st.error("❌ Please fill in item name and quantity")
    
    with tab2:
        st.subheader("📈 Waste Analytics")
        
        # Weekly waste summary
        cursor.execute('''
            SELECT date, SUM(cost_loss) as total_loss, SUM(quantity) as total_quantity
            FROM waste_tracking 
            WHERE date >= date('now', '-7 days')
            GROUP BY date
            ORDER BY date
        ''')
        weekly_waste = cursor.fetchall()
        
        if weekly_waste:
            dates = [row[0] for row in weekly_waste]
            costs = [row[1] for row in weekly_waste]
            quantities = [row[2] for row in weekly_waste]
            
            waste_df = pd.DataFrame({
                'Date': dates,
                'Cost Loss (₹)': costs,
                'Quantity': quantities
            })
            
            st.bar_chart(waste_df.set_index('Date')['Cost Loss (₹)'])
            
            # Waste by reason
            cursor.execute('''
                SELECT reason, SUM(cost_loss) as total_loss
                FROM waste_tracking
                GROUP BY reason
                ORDER BY total_loss DESC
            ''')
            reason_waste = cursor.fetchall()
            
            if reason_waste:
                reasons = [row[0] for row in reason_waste]
                losses = [row[1] for row in reason_waste]
                
                reason_df = pd.DataFrame({
                    'Reason': reasons,
                    'Cost Loss': losses
                })
                
                st.subheader("Waste by Reason")
                st.dataframe(reason_df, use_container_width=True)

def show_analytics(cursor):
    st.header("📈 Kitchen Analytics & Reports")
    
    tab1, tab2, tab3 = st.tabs(["Cost Analytics", "Efficiency Reports", "Compliance Reports"])
    
    with tab1:
        st.subheader("💰 Cost Analytics")
        
        # Calculate total inventory value
        cursor.execute('SELECT SUM(current_stock * unit_cost) FROM inventory')
        total_inv_value = cursor.fetchone()[0] or 0
        
        # Calculate weekly waste cost
        cursor.execute('''
            SELECT SUM(cost_loss) 
            FROM waste_tracking 
            WHERE date >= date('now', '-7 days')
        ''')
        weekly_waste = cursor.fetchone()[0] or 0
        
        # Calculate meal cost (estimated)
        patient_plans = get_patient_diet_plans()
        estimated_meal_cost = len(patient_plans) * 50  # ₹50 per meal estimate
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Inventory Value", f"₹{total_inv_value:.2f}")
        with col2:
            st.metric("Weekly Waste Cost", f"₹{weekly_waste:.2f}")
        with col3:
            st.metric("Today's Meal Cost", f"₹{estimated_meal_cost:.2f}")
    
    with tab2:
        st.subheader("⚡ Efficiency Reports")
        
        # Tray preparation efficiency
        cursor.execute('''
            SELECT COUNT(*) as total_trays,
                   SUM(CASE WHEN status = 'Delivered' THEN 1 ELSE 0 END) as delivered_trays
            FROM tray_tracking 
            WHERE date(created_date) = date('now')
        ''')
        tray_stats = cursor.fetchone()
        
        if tray_stats and tray_stats[0] > 0:
            efficiency = (tray_stats[1] / tray_stats[0]) * 100
            st.metric("Tray Delivery Efficiency", f"{efficiency:.1f}%")
        else:
            st.info("No tray data for today")
    
    with tab3:
        st.subheader("📋 Compliance Reports")
        
        # Diet plan compliance
        patient_plans = get_patient_diet_plans()
        cursor.execute('SELECT COUNT(DISTINCT patient_id) FROM tray_tracking WHERE date(created_date) = date("now")')
        trays_prepared = cursor.fetchone()[0] or 0
        
        if patient_plans:
            compliance_rate = (trays_prepared / len(patient_plans)) * 100
            st.metric("Diet Plan Compliance", f"{compliance_rate:.1f}%")
            
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"Patients with Diet Plans: {len(patient_plans)}")
            with col2:
                st.info(f"Trays Prepared Today: {trays_prepared}")
        else:
            st.info("No diet plans to track compliance")

if __name__ == "__main__":
    main()