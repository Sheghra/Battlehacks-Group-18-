import streamlit as st
import sqlite3
import datetime
import os

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Connect to database with proper error handling
try:
    conn = sqlite3.connect('17/data/diet.db', check_same_thread=False)
    cursor = conn.cursor()

    # Create tables
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS diet_plans (
        patient_id TEXT,
        name TEXT,
        age INTEGER,
        calories INTEGER,
        avoid TEXT,
        meal_plan TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    conn.commit()
    st.success("✅ Database connected successfully!")
    
except Exception as e:
    st.error(f"❌ Database error: {e}")
    st.stop()

# Simulated AI planner
def generate_meal_plan(calories, avoid):
    base_meals = {
        "Breakfast": "Oats, Banana, Almonds, Milk",
        "Lunch": "Rice, Dal, Mixed Vegetables, Salad",
        "Dinner": "Chapati, Paneer, Salad, Yogurt",
        "Snacks": "Fruits, Nuts, Green Tea"
    }
    
    # Filter out avoided foods
    if avoid:
        avoid_list = [item.strip().lower() for item in avoid.split(',')]
        for key in base_meals:
            ingredients = base_meals[key].split(', ')
            filtered_ingredients = [ing for ing in ingredients if not any(avoid_item in ing.lower() for avoid_item in avoid_list)]
            base_meals[key] = ', '.join(filtered_ingredients) if filtered_ingredients else "Consult dietitian"
    
    # Adjust based on calories
    if calories < 1500:
        base_meals["Snacks"] = "Fruits only"
    elif calories > 2500:
        base_meals["Snacks"] += ", Protein shake"
    
    plan = ""
    for meal, items in base_meals.items():
        plan += f"🍽️ {meal}: {items}\n"
    
    return plan

# Save diet plan
def save_diet_plan(pid, name, age, calories, avoid, plan):
    try:
        cursor.execute('''
            INSERT INTO diet_plans (patient_id, name, age, calories, avoid, meal_plan)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (pid, name, age, calories, avoid, plan))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Error saving plan: {e}")
        return False

# Add some sample data for testing
def add_sample_data():
    sample_plans = [
        ('PAT001', 'John Doe', 35, 2000, 'dairy, nuts', 'Breakfast: Oats, Banana\nLunch: Rice, Dal, Mixed Vegetables\nDinner: Chapati, Salad'),
        ('PAT002', 'Jane Smith', 28, 1800, 'gluten', 'Breakfast: Fruits, Eggs\nLunch: Quinoa, Vegetables\nDinner: Soup, Salad')
    ]
    
    for plan in sample_plans:
        try:
            cursor.execute('INSERT OR IGNORE INTO diet_plans (patient_id, name, age, calories, avoid, meal_plan) VALUES (?, ?, ?, ?, ?, ?)', plan)
        except:
            pass
    conn.commit()

# Initialize sample data
if 'sample_added' not in st.session_state:
    add_sample_data()
    st.session_state.sample_added = True

# Streamlit UI
st.set_page_config(page_title="Diet Planning", layout="wide")
st.title("🥗 AI-Powered Diet Planning System")

st.sidebar.title("Navigation")
menu = st.sidebar.radio("Choose Action", ["Create Diet Plan", "View Plans", "Tray Labels"])

if menu == "Create Diet Plan":
    st.subheader("👨‍⚕️ Doctor Prescribes Diet Plan")
    
    col1, col2 = st.columns(2)
    
    with col1:
        patient_id = st.text_input("Patient ID *", placeholder="e.g., PAT001")
        patient_name = st.text_input("Patient Name *", placeholder="e.g., John Doe")
        age = st.number_input("Age *", min_value=1, max_value=120, value=30)
    
    with col2:
        calories = st.slider("Target Calories *", min_value=1000, max_value=4000, value=2000, step=100)
        avoid = st.text_input("Foods to Avoid", placeholder="e.g., dairy, nuts, gluten")
        condition = st.selectbox("Medical Condition", 
                               ["None", "Diabetes", "Hypertension", "Obesity", "Cardiac", "Renal", "Other"])
    
    if st.button("🎯 Generate Diet Plan", type="primary"):
        if patient_id and patient_name and age:
            # Generate meal plan
            plan = generate_meal_plan(calories, avoid)
            
            # Add condition-specific recommendations
            if condition != "None":
                plan += f"\n💊 Special Notes for {condition}: "
                if condition == "Diabetes":
                    plan += "Monitor carb intake, avoid sugar"
                elif condition == "Hypertension":
                    plan += "Low sodium diet recommended"
                elif condition == "Cardiac":
                    plan += "Low fat, high fiber diet"
            
            # Save to database
            if save_diet_plan(patient_id, patient_name, age, calories, avoid, plan):
                st.success("✅ Diet plan saved successfully!")
                st.balloons()
                
                # Display the generated plan
                st.subheader("📋 Generated Meal Plan")
                st.text_area("Meal Plan Details", plan, height=200)
                
                # Show summary
                st.subheader("📊 Plan Summary")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Patient", patient_name)
                with col2:
                    st.metric("Target Calories", f"{calories} kcal")
                with col3:
                    st.metric("Age", f"{age} years")
        else:
            st.error("❌ Please fill in all required fields (*)")

elif menu == "View Plans":
    st.subheader("📊 All Diet Plans")
    
    try:
        cursor.execute('SELECT * FROM diet_plans ORDER BY timestamp DESC')
        plans = cursor.fetchall()
        
        if plans:
            st.success(f"📈 Found {len(plans)} diet plan(s)")
            
            for plan in plans:
                patient_id, name, age, calories, avoid, meal_plan, timestamp = plan
                
                with st.expander(f"👤 {name} (ID: {patient_id}) - {timestamp}", expanded=False):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Patient ID:** {patient_id}")
                        st.write(f"**Name:** {name}")
                        st.write(f"**Age:** {age} years")
                        st.write(f"**Target Calories:** {calories} kcal")
                        
                        if avoid:
                            st.write(f"**Foods to Avoid:** {avoid}")
                        else:
                            st.write("**Foods to Avoid:** None specified")
                    
                    with col2:
                        st.write("**Meal Plan:**")
                        st.text(meal_plan)
                    
                    st.write(f"**Created:** {timestamp}")
        else:
            st.info("No diet plans found. Create your first plan!")
            
    except Exception as e:
        st.error(f"Error loading plans: {e}")

elif menu == "Tray Labels":
    st.subheader("🏷️ Tray Label Generator")
    
    try:
        cursor.execute('SELECT patient_id, name, meal_plan FROM diet_plans ORDER BY timestamp DESC')
        labels = cursor.fetchall()
        
        if labels:
            st.info("Print-ready tray labels for kitchen staff")
            
            for patient_id, name, meal_plan in labels:
                # Extract first meal (breakfast) for tray label
                first_meal = ""
                for line in meal_plan.split('\n'):
                    if line.strip() and ':' in line:
                        first_meal = line.split(':', 1)[1].strip()
                        break
                
                # Create a printable label
                st.markdown(f"""
                <div style="border: 2px solid #4CAF50; padding: 15px; margin: 10px 0; border-radius: 10px; background: #f9fff9;">
                    <h3 style="margin: 0; color: #2E7D32;">🍽️ Patient Tray</h3>
                    <hr style="margin: 5px 0;">
                    <p style="margin: 5px 0;"><strong>Patient:</strong> {name}</p>
                    <p style="margin: 5px 0;"><strong>ID:</strong> {patient_id}</p>
                    <p style="margin: 5px 0;"><strong>First Meal:</strong> {first_meal}</p>
                    <p style="margin: 5px 0; font-size: 0.8em; color: #666;">Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Print button for each label
                col1, col2 = st.columns([3, 1])
                with col2:
                    if st.button(f"🖨️ Print Label", key=f"print_{patient_id}"):
                        st.success(f"Label for {name} sent to printer!")
        else:
            st.info("No patients found. Create diet plans first!")
            
    except Exception as e:
        st.error(f"Error generating labels: {e}")

# Add some helpful information
st.sidebar.markdown("---")
st.sidebar.info("""
**🥗 Diet Planning System**

Features:
- AI-powered meal plans
- Medical condition support
- Tray label generation
- Patient history tracking
""")

if st.sidebar.button("🔄 Refresh Data"):
    st.rerun()

# Footer
st.sidebar.markdown("---")
st.sidebar.caption("Diet Planning System v1.0")

# Close connection (commented for Streamlit, but important in production)
# conn.close()