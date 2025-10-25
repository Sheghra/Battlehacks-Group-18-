import streamlit as st
import sqlite3
from collections import defaultdict
import datetime

# Connect to diet database
conn = sqlite3.connect('19/data/diet.db', check_same_thread=False)
cursor = conn.cursor()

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


# Parse meal plan into structured meals
def parse_meals(plan):
    meals = {"Breakfast": [], "Lunch": [], "Dinner": []}
    for line in plan.split('\n'):
        if ':' in line:
            slot, items = line.split(':')
            meals[slot.strip()] = [i.strip() for i in items.split(',')]
    return meals

# Aggregate production list
def get_production_list():
    cursor.execute('SELECT meal_plan FROM diet_plans')
    plans = cursor.fetchall()
    production = defaultdict(int)
    for (plan,) in plans:
        meals = parse_meals(plan)
        for slot in meals:
            for item in meals[slot]:
                production[f"{slot} - {item}"] += 1
    return production

# Streamlit UI
st.title("🍽️ F&B Production & Delivery System")

menu = st.sidebar.radio("Choose Action", ["Production List", "Tray Dispatch", "Delivery Logs"])

if menu == "Production List":
    st.subheader("📦 Meal Production Summary")
    prod = get_production_list()
    for item, count in prod.items():
        st.write(f"{item}: {count} trays")

elif menu == "Tray Dispatch":
    st.subheader("🚚 Tray Verification & Dispatch")
    pid = st.text_input("Scan Patient ID")
    if st.button("Verify & Dispatch"):
        cursor.execute('SELECT name, meal_plan FROM diet_plans WHERE patient_id = ?', (pid,))
        data = cursor.fetchone()
        if data:
            name, plan = data
            st.success(f"Tray for {name} verified.")
            st.text(plan)
            # Log delivery
            with open("data/delivery_log.txt", "a") as f:
                f.write(f"{datetime.datetime.now()} | Delivered tray to {name} (ID: {pid})\n")
        else:
            st.error("Patient ID not found in diet plans.")

elif menu == "Delivery Logs":
    st.subheader("📋 Delivery History")
    try:
        with open("data/delivery_log.txt", "r") as f:
            logs = f.readlines()
            for line in logs[::-1]:
                st.write(line.strip())
    except FileNotFoundError:
        st.info("No deliveries logged yet.")
