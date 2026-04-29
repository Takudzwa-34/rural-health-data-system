# app.py (UPDATED - With User Login and Offline Sync)
# Run with: streamlit run app.py

import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import plotly.express as px

# Import our new modules
from auth import require_auth, logout, login_ui, get_user_by_username
from sync_manager import SyncManager, sync_status_ui

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Rural Health Data System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# DATABASE FUNCTIONS
# ============================================================

DB_FILE = "health_data.db"


def get_db_connection():
    """Create a connection to the SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    return conn


def get_all_reports(user_id=None, role='staff'):
    """Fetch reports - filter by user if staff"""
    conn = get_db_connection()

    if role == 'admin':
        query = "SELECT * FROM clinic_reports ORDER BY date DESC, id DESC"
        df = pd.read_sql_query(query, conn)
    else:
        query = "SELECT * FROM clinic_reports WHERE user_id = ? ORDER BY date DESC, id DESC"
        df = pd.read_sql_query(query, conn, params=[user_id])

    conn.close()
    return df


def get_summary_stats(user_id=None, role='staff'):
    """Get summary statistics - filtered by user if staff"""
    conn = get_db_connection()
    cursor = conn.cursor()

    if role == 'admin':
        cursor.execute("SELECT COUNT(*) FROM clinic_reports")
    else:
        cursor.execute("SELECT COUNT(*) FROM clinic_reports WHERE user_id = ?", (user_id,))

    total_reports = cursor.fetchone()[0]

    if total_reports == 0:
        conn.close()
        return {
            'total_reports': 0,
            'total_malaria': 0,
            'total_tb': 0,
            'total_maternal': 0,
            'total_vaccinations': 0,
            'unique_clinics': 0,
            'avg_malaria': 0
        }

    if role == 'admin':
        cursor.execute('''
            SELECT 
                SUM(malaria_cases) as total_malaria,
                SUM(tb_cases) as total_tb,
                SUM(maternal_visits) as total_maternal,
                SUM(under5_vaccinations) as total_vaccinations,
                COUNT(DISTINCT clinic_name) as unique_clinics,
                AVG(malaria_cases) as avg_malaria
            FROM clinic_reports
        ''')
    else:
        cursor.execute('''
            SELECT 
                SUM(malaria_cases) as total_malaria,
                SUM(tb_cases) as total_tb,
                SUM(maternal_visits) as total_maternal,
                SUM(under5_vaccinations) as total_vaccinations,
                COUNT(DISTINCT clinic_name) as unique_clinics,
                AVG(malaria_cases) as avg_malaria
            FROM clinic_reports
            WHERE user_id = ?
        ''', (user_id,))

    stats = cursor.fetchone()
    conn.close()

    return {
        'total_reports': total_reports,
        'total_malaria': stats[0] or 0,
        'total_tb': stats[1] or 0,
        'total_maternal': stats[2] or 0,
        'total_vaccinations': stats[3] or 0,
        'unique_clinics': stats[4] or 0,
        'avg_malaria': stats[5] or 0
    }


# ============================================================
# CHECK AUTHENTICATION
# ============================================================

# Check if user is logged in
if 'user' not in st.session_state:
    login_ui()
    st.stop()

# Get current user
current_user = st.session_state['user']
user_details = get_user_by_username(current_user['username'])

# Initialize sync manager
sync_mgr = SyncManager()

# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title(f"👤 Welcome, {current_user['username']}")
st.sidebar.caption(f"Role: {current_user['role'].title()} | Clinic: {current_user['clinic_name']}")

# Show sync status
sync_status_ui()

st.sidebar.markdown("---")

# Navigation
page = st.sidebar.radio(
    "Go to:",
    ["📝 Add Report", "📊 Dashboard", "📋 My Reports", "🔍 Search", "📤 Export Data"]
)

# Admin-only pages
if current_user['role'] == 'admin':
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔧 Admin")
    admin_page = st.sidebar.radio(
        "Admin Tools:",
        ["👥 Manage Users", "📡 Sync Queue"]
    )
else:
    admin_page = None

st.sidebar.markdown("---")
if st.sidebar.button("🚪 Logout"):
    logout()

# ============================================================
# PAGE 1: ADD REPORT (WITH OFFLINE CAPABILITY)
# ============================================================

if page == "📝 Add Report":
    st.title("📝 Add New Clinic Report")

    # Show offline status
    if not sync_mgr.is_online():
        st.warning("📡 You are OFFLINE. Reports will be saved locally and synced when internet returns.")
    else:
        st.success("✅ You are ONLINE. Reports will be saved directly.")

    with st.form("add_report_form"):
        col1, col2 = st.columns(2)

        with col1:
            # Pre-fill clinic name from user's profile
            default_clinic = current_user['clinic_name']
            if default_clinic == "District Office":
                clinic_name = st.text_input("🏥 Clinic Name", placeholder="e.g., Silobela Rural Clinic")
            else:
                clinic_name = st.text_input("🏥 Clinic Name", value=default_clinic)

            date = st.date_input("📅 Report Date", datetime.now())

        with col2:
            malaria = st.number_input("🦟 Malaria Cases", min_value=0, step=1, value=0)
            tb = st.number_input("💊 TB Cases", min_value=0, step=1, value=0)
            maternal = st.number_input("🤰 Maternal Visits", min_value=0, step=1, value=0)
            vaccinations = st.number_input("💉 Under-5 Vaccinations", min_value=0, step=1, value=0)

        submitted = st.form_submit_button("✅ Save Report", use_container_width=True)

        if submitted:
            if not clinic_name:
                st.error("❌ Clinic name cannot be empty")
            else:
                report_data = {
                    'date': date.strftime("%Y-%m-%d"),
                    'clinic_name': clinic_name.title(),
                    'malaria_cases': malaria,
                    'tb_cases': tb,
                    'maternal_visits': maternal,
                    'under5_vaccinations': vaccinations,
                    'user_id': current_user['id']
                }

                # Use offline-capable save
                result = sync_mgr.add_report_offline_capable(report_data)

                if result['success']:
                    if result['mode'] == 'online':
                        st.success(f"✅ Report saved successfully for {clinic_name.title()}!")
                    else:
                        st.info(f"📱 {result['message']}")
                    st.balloons()
                else:
                    st.error("❌ Failed to save report")

# ============================================================
# PAGE 2: DASHBOARD
# ============================================================

elif page == "📊 Dashboard":
    st.title("📊 Health Data Dashboard")

    stats = get_summary_stats(current_user['id'], current_user['role'])

    if stats['total_reports'] == 0:
        st.info("📭 No data yet. Add some reports to see the dashboard!")
        st.stop()

    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📋 Total Reports", stats['total_reports'])
    with col2:
        st.metric("🏥 Clinics Reporting", stats['unique_clinics'])
    with col3:
        st.metric("🦟 Total Malaria Cases", f"{stats['total_malaria']:,}")
    with col4:
        st.metric("📈 Avg Malaria/Report", f"{stats['avg_malaria']:.1f}")

    st.markdown("---")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("💊 Total TB Cases", f"{stats['total_tb']:,}")
    with col2:
        st.metric("🤰 Total Maternal Visits", f"{stats['total_maternal']:,}")
    with col3:
        st.metric("💉 Total Vaccinations", f"{stats['total_vaccinations']:,}")

    st.markdown("---")

    # Charts (only if data exists)
    df = get_all_reports(current_user['id'], current_user['role'])

    if not df.empty:
        st.subheader("📈 Malaria Cases Over Time")
        df_chart = df.groupby('date')['malaria_cases'].sum().reset_index()
        df_chart = df_chart.sort_values('date')

        fig = px.line(df_chart, x='date', y='malaria_cases',
                      title="Daily Malaria Cases",
                      markers=True)
        st.plotly_chart(fig, use_container_width=True)

# ============================================================
# PAGE 3: MY REPORTS
# ============================================================

elif page == "📋 My Reports":
    st.title("📋 My Clinic Reports")

    df = get_all_reports(current_user['id'], current_user['role'])

    if df.empty:
        st.info("📭 No reports yet. Go to 'Add Report' to get started.")
    else:
        display_df = df[['date', 'clinic_name', 'malaria_cases', 'tb_cases',
                         'maternal_visits', 'under5_vaccinations']]
        display_df.columns = ['Date', 'Clinic', 'Malaria', 'TB', 'Maternal', 'Vaccinations']

        st.dataframe(display_df, use_container_width=True)

# ============================================================
# PAGE 4: SEARCH
# ============================================================

elif page == "🔍 Search":
    st.title("🔍 Search Reports")

    search_term = st.text_input("Enter clinic name:", placeholder="e.g., Silobela")

    if search_term:
        df = get_all_reports(current_user['id'], current_user['role'])
        df = df[df['clinic_name'].str.contains(search_term, case=False)]

        if df.empty:
            st.warning(f"❌ No reports found for '{search_term}'")
        else:
            st.success(f"✅ Found {len(df)} report(s)")
            st.dataframe(df[['date', 'clinic_name', 'malaria_cases', 'tb_cases']])

# ============================================================
# PAGE 5: EXPORT
# ============================================================

elif page == "📤 Export Data":
    st.title("📤 Export My Data")

    df = get_all_reports(current_user['id'], current_user['role'])

    if df.empty:
        st.info("📭 No data to export.")
    else:
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name=f"my_reports_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

# ============================================================
# ADMIN: MANAGE USERS
# ============================================================

if current_user['role'] == 'admin' and admin_page == "👥 Manage Users":
    st.title("👥 Manage Users")

    from auth import get_all_users, create_user

    st.subheader("📋 Existing Users")
    users = get_all_users()

    if users:
        user_df = pd.DataFrame(users, columns=['ID', 'Username', 'Clinic', 'Role', 'Created'])
        st.dataframe(user_df)
    else:
        st.info("No users found")

    st.markdown("---")
    st.subheader("➕ Add New User")

    with st.form("add_user_form"):
        new_username = st.text_input("Username")
        new_password = st.text_input("Password", type="password")
        new_clinic = st.text_input("Clinic Name")
        new_role = st.selectbox("Role", ["staff", "manager", "admin"])

        if st.form_submit_button("Create User"):
            if new_username and new_password and new_clinic:
                from auth import create_user as create_new_user

                success, message = create_new_user(new_username, new_password, new_clinic, new_role)
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
            else:
                st.error("All fields required")

# ============================================================
# ADMIN: SYNC QUEUE
# ============================================================

if current_user['role'] == 'admin' and admin_page == "📡 Sync Queue":
    st.title("📡 Offline Sync Queue")

    queued = sync_mgr.get_all_queued_reports()

    if not queued:
        st.info("✅ No pending reports in sync queue")
    else:
        st.warning(f"📤 {len(queued)} reports waiting to sync")

        for report in queued:
            with st.expander(f"Report from {report['created_at']}"):
                st.json(report['data'])
                st.caption(f"Sync attempts: {report['attempts']}")

        if sync_mgr.is_online():
            if st.button("🔄 Sync All Now", type="primary"):
                with st.spinner("Syncing..."):
                    result = sync_mgr.sync_all()
                    st.success(f"✅ Synced {result['synced']} reports")
                    if result['failed'] > 0:
                        st.warning(f"⚠️ {result['failed']} reports failed")
                st.rerun()
        else:
            st.info("📡 No internet connection. Connect to internet to sync.")

# ============================================================
# FOOTER
# ============================================================

st.markdown("---")
st.markdown(
    f"""
    <div style='text-align: center; color: gray;'>
    🏥 Rural Health Data System | Logged in as: {current_user['username']} ({current_user['role']})
    </div>
    """,
    unsafe_allow_html=True
)