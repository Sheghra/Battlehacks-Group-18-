import streamlit as st
import pandas as pd
import datetime
import time
import os
import uuid
from io import StringIO

# ------------------ CONFIG ------------------
st.set_page_config(page_title="Patient Feedback Management System", layout="wide", initial_sidebar_state="expanded")

DATA_FILE = "feedback_data.csv"            # persistent storage for feedback
PORTAL_FILE = "patient_portal.csv"         # persistent storage for patient-portal visible data
ADMIN_PASSWORD = "admin123"                # default admin password (change in production)

# ------------------ DARK MODE (CUSTOM CSS) ------------------
# Streamlit theming can be set in .streamlit/config.toml but we'll inject CSS for a full-screen dark look
DARK_CSS = '''
<style>
:root { color-scheme: dark; }
html, body, .main, .block-container { background-color: #0f1724 !important; color: #e6eef8 !important; }
.sidebar .sidebar-content { background-color: #071126 !important; }
.stButton>button { background-color: #0b5cff !important; color: white !important; }
.stDownloadButton>button { background-color: #0b5cff !important; color: white !important; }
.stTextInput>div>div>input, .stSelectbox>div>div>div>select, textarea { background-color: #071126 !important; color: #e6eef8 !important; }
.stDataFrame, .stTable { background-color: #071126 !important; color: #e6eef8 !important; }
</style>
'''
st.markdown(DARK_CSS, unsafe_allow_html=True)

# ------------------ UTILS ------------------

def ensure_files():
    """Make sure CSV files exist and have headers."""
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=[
            "feedback_id", "patient_id", "nurse_id", "department", "feedback_type",
            "rating", "description", "datetime", "status"
        ])
        df.to_csv(DATA_FILE, index=False)
    if not os.path.exists(PORTAL_FILE):
        df = pd.DataFrame(columns=["patient_id", "latest_feedback_id", "last_update"])
        df.to_csv(PORTAL_FILE, index=False)


def load_data():
    ensure_files()
    return pd.read_csv(DATA_FILE)


def save_data(df: pd.DataFrame):
    df.to_csv(DATA_FILE, index=False)


def load_portal():
    ensure_files()
    return pd.read_csv(PORTAL_FILE)


def save_portal(df: pd.DataFrame):
    df.to_csv(PORTAL_FILE, index=False)


def add_feedback(entry: dict):
    df = load_data()
    df = pd.concat([df, pd.DataFrame([entry])], ignore_index=True)
    save_data(df)

    # update patient portal
    p = load_portal()
    pid = entry["patient_id"]
    if pid in p["patient_id"].astype(str).values:
        p.loc[p["patient_id"].astype(str) == str(pid), ["latest_feedback_id", "last_update"]] = [entry["feedback_id"], entry["datetime"]]
    else:
        p = pd.concat([p, pd.DataFrame([{"patient_id": pid, "latest_feedback_id": entry["feedback_id"], "last_update": entry["datetime"]}])], ignore_index=True)
    save_portal(p)

# ------------------ UI: SIDEBAR ------------------
st.sidebar.title("Patient Feedback System")
mode = st.sidebar.selectbox("Choose mode", ["Submit Feedback", "Patient Portal", "Admin Panel"])

st.sidebar.markdown("---")
st.sidebar.markdown("**Notes:** App saves data to CSV files in the same folder as this script.")
st.sidebar.markdown("Default admin password: `admin123` — change before production.")

# Auto-refresh control
auto_refresh = st.sidebar.checkbox("Auto-refresh time every 5 seconds", value=False)
if auto_refresh:
    time.sleep(5)
    st.experimental_rerun()

# ------------------ COMMON: CURRENT DATETIME ------------------
now = datetime.datetime.now()
now_str = now.strftime("%Y-%m-%d %H:%M:%S")
st.markdown(f"### ⏱️ Current server time: **{now_str}**")

# ------------------ MODE: SUBMIT FEEDBACK ------------------
if mode == "Submit Feedback":
    st.header("Submit Patient Feedback")
    with st.form("feedback_form", clear_on_submit=True):
        col1, col2 = st.columns([2, 2])
        with col1:
            patient_id = st.text_input("Patient ID", placeholder="e.g. P12345", key="patient_id")
            nurse_id = st.text_input("Nurse ID", placeholder="e.g. N678", key="nurse_id")
            department = st.selectbox("Department", ["OPD", "Pharmacy", "Nursing", "Laboratory", "Billing", "Radiology", "Other"], index=2)
        with col2:
            feedback_type = st.radio("Feedback Type", ["Complaint", "Suggestion", "Appreciation"], horizontal=True)
            rating = st.slider("Rating (1 - worst to 5 - best)", 1, 5, 4)
            anonymous = st.checkbox("Submit anonymously (patient name not stored)")

        description = st.text_area("Feedback description", height=140, placeholder="Describe the issue, suggestion, or appreciation...")
        submitted = st.form_submit_button("Submit Feedback")

        if submitted:
            if not patient_id:
                st.error("Please enter Patient ID before submitting.")
            elif description.strip() == "":
                st.error("Please enter the feedback description.")
            else:
                fid = str(uuid.uuid4())
                entry = {
                    "feedback_id": fid,
                    "patient_id": "ANON" if anonymous else str(patient_id),
                    "nurse_id": str(nurse_id) if nurse_id else "",
                    "department": department,
                    "feedback_type": feedback_type,
                    "rating": rating,
                    "description": description.strip(),
                    "datetime": now_str,
                    "status": "New"
                }
                add_feedback(entry)
                st.success("Feedback submitted — thank you!")
                st.info(f"Feedback ID: {fid}")

# ------------------ MODE: PATIENT PORTAL ------------------
elif mode == "Patient Portal":
    st.header("Patient Portal — View your latest feedback")
    portal = load_portal()

    pid = st.text_input("Enter Patient ID to view portal", placeholder="e.g. P12345", key="portal_pid")
    if pid:
        p = portal[portal["patient_id"].astype(str) == str(pid)]
        if p.empty:
            st.warning("No feedback found for this Patient ID.")
        else:
            latest_fid = p.iloc[-1]["latest_feedback_id"]
            st.write(f"Latest feedback ID: **{latest_fid}** (updated: {p.iloc[-1]['last_update']})")
            df = load_data()
            my = df[df["feedback_id"] == latest_fid]
            if not my.empty:
                st.subheader("Feedback details")
                st.write(my.T)
            # show complete history for this patient (except if anonymous)
            hist = df[df["patient_id"].astype(str) == str(pid)]
            if hist.empty:
                st.info("No non-anonymous history available. If earlier submissions were anonymous they won't appear here.")
            else:
                st.subheader("All feedback (this Patient ID)")
                st.dataframe(hist.sort_values(by="datetime", ascending=False))

# ------------------ MODE: ADMIN PANEL ------------------
elif mode == "Admin Panel":
    st.header("Admin Panel")
    pwd = st.text_input("Enter admin password", type="password")
    if pwd != ADMIN_PASSWORD:
        st.warning("Enter admin password to unlock management features.")
    else:
        st.success("Admin access granted")
        df = load_data()

        tab1, tab2, tab3 = st.tabs(["All Feedback", "Analytics", "Export & Maintenance"])

        with tab1:
            st.subheader("All feedback entries")
            if df.empty:
                st.info("No feedback has been submitted yet.")
            else:
                st.dataframe(df.sort_values(by="datetime", ascending=False))

                st.markdown("**Quick actions**")
                sel_id = st.text_input("Enter Feedback ID to update status or delete (paste full ID)")
                colu1, colu2 = st.columns(2)
                with colu1:
                    new_status = st.selectbox("Set status", ["New", "In Progress", "Resolved", "Closed"]) if sel_id else None
                    if st.button("Update status") and sel_id:
                        if sel_id in df["feedback_id"].values:
                            df.loc[df["feedback_id"] == sel_id, "status"] = new_status
                            save_data(df)
                            st.success("Status updated")
                            st.experimental_rerun()
                        else:
                            st.error("Feedback ID not found")
                with colu2:
                    if st.button("Delete feedback") and sel_id:
                        if sel_id in df["feedback_id"].values:
                            df = df[df["feedback_id"] != sel_id]
                            save_data(df)
                            st.success("Deleted")
                            st.experimental_rerun()
                        else:
                            st.error("Feedback ID not found")

        with tab2:
            st.subheader("Analytics")
            if df.empty:
                st.info("No data to analyze.")
            else:
                avg_rating = df["rating"].mean()
                st.metric("Average rating", f"{avg_rating:.2f}")

                counts_by_dept = df.groupby("department").size().reset_index(name="count").sort_values(by="count", ascending=False)
                st.write("Feedback count by department")
                st.table(counts_by_dept)

                counts_by_type = df.groupby("feedback_type").size().reset_index(name="count")
                st.write("Feedback count by type")
                st.table(counts_by_type)

                # simple recent feedback list
                st.write("Most recent feedbacks")
                st.table(df.sort_values(by="datetime", ascending=False).head(10)[["feedback_id","patient_id","department","feedback_type","rating","datetime","status"]])

        with tab3:
            st.subheader("Export & Maintenance")
            csv = df.to_csv(index=False)
            st.download_button("Download CSV of all feedback", data=csv, file_name="feedback_data.csv", mime="text/csv")

            if st.button("Delete all data (RESET)"):
                # cautious: require confirmation text
                confirm = st.text_input("Type RESET to confirm deletion")
                if confirm == "RESET":
                    df = pd.DataFrame(columns=["feedback_id", "patient_id", "nurse_id", "department", "feedback_type", "rating", "description", "datetime", "status"])
                    save_data(df)
                    save_portal(pd.DataFrame(columns=["patient_id", "latest_feedback_id", "last_update"]))
                    st.success("All data deleted — fresh start")
                    st.experimental_rerun()
                else:
                    st.info("Type RESET to confirm")

# ------------------ FOOTER ------------------
st.markdown("---")
st.caption("Patient Feedback Management System — Streamlit app. Files: feedback_data.csv and patient_portal.csv saved next to this script.")

# Optional: quick startup message for first-run
if __name__ == '__main__':
    pass
