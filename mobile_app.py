# mobile_app.py - Modern Mobile-Optimized Version
# Run with: streamlit run mobile_app.py

import streamlit as st
import sqlite3
import hashlib
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px

DB_FILE = "health_data.db"

# ============================================================
# MODERN MOBILE CSS DESIGN SYSTEM
# ============================================================

MODERN_MOBILE_CSS = """
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    * {
        font-family: 'Inter', sans-serif;
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    /* Main App Background */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    /* Mobile Container */
    .mobile-container {
        max-width: 100%;
        padding: 0;
        margin: 0;
    }

    /* Header */
    .mobile-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem 1rem;
        text-align: center;
        color: white;
        border-radius: 0 0 25px 25px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
        margin-bottom: 1rem;
    }

    .mobile-header h1 {
        font-size: 1.5rem;
        font-weight: 700;
        margin: 0;
    }

    .mobile-header p {
        font-size: 0.75rem;
        opacity: 0.9;
        margin-top: 0.25rem;
    }

    /* User Profile Bar */
    .user-bar {
        background: rgba(255, 255, 255, 0.95);
        margin: 0.5rem 1rem;
        padding: 0.75rem 1rem;
        border-radius: 25px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        backdrop-filter: blur(10px);
    }

    .user-info {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }

    .user-avatar {
        width: 40px;
        height: 40px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 1.25rem;
    }

    .user-details {
        display: flex;
        flex-direction: column;
    }

    .user-name {
        font-weight: 700;
        font-size: 0.9rem;
        color: #333;
    }

    .user-role {
        font-size: 0.7rem;
        color: #667eea;
        font-weight: 600;
    }

    /* Stats Grid */
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 0.75rem;
        padding: 0 1rem;
        margin: 1rem 0;
    }

    .stat-card {
        background: white;
        border-radius: 20px;
        padding: 1rem;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
        transition: transform 0.2s ease;
    }

    .stat-card:active {
        transform: scale(0.98);
    }

    .stat-icon {
        font-size: 1.5rem;
        margin-bottom: 0.5rem;
    }

    .stat-value {
        font-size: 1.5rem;
        font-weight: 800;
        color: #333;
        margin: 0.25rem 0;
    }

    .stat-label {
        font-size: 0.7rem;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Alert Banner */
    .alert-banner {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        margin: 0.5rem 1rem;
        padding: 0.75rem 1rem;
        border-radius: 15px;
        color: white;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        animation: pulse 2s infinite;
        cursor: pointer;
    }

    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.02); }
    }

    .alert-icon {
        font-size: 1.5rem;
    }

    .alert-content {
        flex: 1;
    }

    .alert-title {
        font-weight: 700;
        font-size: 0.85rem;
    }

    .alert-message {
        font-size: 0.7rem;
        opacity: 0.9;
    }

    /* Section Cards */
    .section-card {
        background: white;
        margin: 1rem;
        border-radius: 20px;
        padding: 1.25rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
    }

    .section-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #333;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Form Elements */
    .form-group {
        margin-bottom: 1rem;
    }

    .form-label {
        font-size: 0.8rem;
        font-weight: 600;
        color: #555;
        margin-bottom: 0.25rem;
        display: block;
    }

    /* Report Card */
    .report-card {
        background: #f8f9fa;
        border-radius: 15px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        transition: all 0.2s ease;
        border-left: 4px solid #667eea;
    }

    .report-card.alert {
        background: #fff5f5;
        border-left-color: #f5576c;
    }

    .report-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }

    .report-clinic {
        font-weight: 700;
        font-size: 0.9rem;
        color: #333;
    }

    .report-date {
        font-size: 0.7rem;
        color: #999;
    }

    .report-stats {
        display: flex;
        flex-wrap: wrap;
        gap: 0.75rem;
        margin-top: 0.5rem;
    }

    .report-stat {
        font-size: 0.75rem;
    }

    .report-stat strong {
        color: #667eea;
    }

    .alert-badge {
        background: #f5576c;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 20px;
        font-size: 0.6rem;
        font-weight: 600;
    }

    /* Bottom Navigation */
    .bottom-nav {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background: white;
        display: flex;
        justify-content: space-around;
        padding: 0.5rem 1rem 0.75rem;
        box-shadow: 0 -2px 20px rgba(0, 0, 0, 0.1);
        border-radius: 20px 20px 0 0;
        z-index: 100;
    }

    .nav-item {
        text-align: center;
        padding: 0.5rem;
        border-radius: 30px;
        transition: all 0.2s ease;
        cursor: pointer;
        flex: 1;
    }

    .nav-item.active {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    .nav-item.active .nav-icon, 
    .nav-item.active .nav-label {
        color: white;
    }

    .nav-icon {
        font-size: 1.25rem;
        color: #999;
        margin-bottom: 0.2rem;
    }

    .nav-label {
        font-size: 0.6rem;
        color: #999;
        font-weight: 600;
    }

    /* Padding for bottom navigation */
    .main-content {
        padding-bottom: 70px;
    }

    /* Buttons */
    .btn-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 30px;
        padding: 0.75rem;
        font-weight: 600;
        width: 100%;
        transition: all 0.2s ease;
    }

    .btn-primary:active {
        transform: scale(0.97);
    }

    /* Input Fields */
    input, textarea, select {
        width: 100%;
        padding: 0.75rem;
        border: 2px solid #e0e0e0;
        border-radius: 15px;
        font-size: 0.9rem;
        transition: all 0.2s ease;
    }

    input:focus, textarea:focus, select:focus {
        border-color: #667eea;
        outline: none;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }

    /* Number Input Grid */
    .number-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 0.75rem;
        margin: 1rem 0;
    }

    /* Empty State */
    .empty-state {
        text-align: center;
        padding: 2rem;
        color: #999;
    }

    .empty-icon {
        font-size: 3rem;
        margin-bottom: 0.5rem;
    }

    /* Loading Animation */
    @keyframes shimmer {
        0% { background-position: -1000px 0; }
        100% { background-position: 1000px 0; }
    }

    /* Toast Message */
    .toast-success {
        background: #00c851;
        color: white;
        padding: 0.75rem;
        border-radius: 15px;
        text-align: center;
        margin: 1rem;
        animation: slideIn 0.3s ease;
    }

    @keyframes slideIn {
        from {
            transform: translateY(-20px);
            opacity: 0;
        }
        to {
            transform: translateY(0);
            opacity: 1;
        }
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 4px;
    }

    ::-webkit-scrollbar-track {
        background: #f1f1f1;
    }

    ::-webkit-scrollbar-thumb {
        background: #667eea;
        border-radius: 10px;
    }
</style>
"""


# ============================================================
# DATABASE FUNCTIONS
# ============================================================

def setup_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            clinic_name TEXT NOT NULL,
            role TEXT DEFAULT 'staff',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clinic_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            clinic_name TEXT NOT NULL,
            malaria_cases INTEGER NOT NULL,
            tb_cases INTEGER NOT NULL,
            maternal_visits INTEGER NOT NULL,
            under5_vaccinations INTEGER NOT NULL,
            user_id INTEGER,
            alert_triggered BOOLEAN DEFAULT 0,
            alert_message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alert_thresholds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disease TEXT UNIQUE NOT NULL,
            threshold INTEGER DEFAULT 50
        )
    ''')

    cursor.execute('INSERT OR IGNORE INTO alert_thresholds (disease, threshold) VALUES (?, ?)', ('malaria', 50))
    cursor.execute('INSERT OR IGNORE INTO alert_thresholds (disease, threshold) VALUES (?, ?)', ('tb', 20))

    admin_hash = hashlib.sha256("admin123".encode()).hexdigest()
    try:
        cursor.execute('''
            INSERT INTO users (username, password_hash, clinic_name, role)
            VALUES (?, ?, ?, ?)
        ''', ('admin', admin_hash, 'District Office', 'admin'))
    except:
        pass

    conn.commit()
    conn.close()


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def authenticate_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute('SELECT id, username, clinic_name, role FROM users WHERE username = ? AND password_hash = ?',
                   (username.lower(), password_hash))
    user = cursor.fetchone()
    conn.close()
    if user:
        return {'id': user[0], 'username': user[1], 'clinic_name': user[2], 'role': user[3], 'authenticated': True}
    return {'authenticated': False}


def register_user(username, password, clinic_name):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    try:
        cursor.execute('INSERT INTO users (username, password_hash, clinic_name) VALUES (?, ?, ?)',
                       (username.lower(), password_hash, clinic_name))
        conn.commit()
        return True, "User created!"
    except:
        return False, "Username exists!"
    finally:
        conn.close()


def save_report(report_data, user):
    thresholds = get_alert_thresholds()
    alert_triggered = 0
    alert_message = None

    if report_data['malaria_cases'] > thresholds.get('malaria', 50):
        alert_triggered = 1
        alert_message = f"High malaria: {report_data['malaria_cases']} cases"

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO clinic_reports (date, clinic_name, malaria_cases, tb_cases, maternal_visits, 
                                   under5_vaccinations, user_id, alert_triggered, alert_message)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (report_data['date'], report_data['clinic_name'], report_data['malaria_cases'],
          report_data['tb_cases'], report_data['maternal_visits'], report_data['under5_vaccinations'],
          report_data['user_id'], alert_triggered, alert_message))
    conn.commit()
    conn.close()
    return alert_triggered, alert_message


def get_all_reports(user_id=None, role='staff'):
    conn = sqlite3.connect(DB_FILE)
    if role == 'admin':
        query = "SELECT * FROM clinic_reports ORDER BY date DESC, id DESC"
        df = pd.read_sql_query(query, conn)
    else:
        query = "SELECT * FROM clinic_reports WHERE user_id = ? ORDER BY date DESC, id DESC"
        df = pd.read_sql_query(query, conn, params=[user_id])
    conn.close()
    return df


def get_active_alerts(user_id=None, role='staff'):
    df = get_all_reports(user_id, role)
    if df.empty:
        return df
    return df[df['alert_triggered'] == 1]


def get_alert_thresholds():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT disease, threshold FROM alert_thresholds')
    thresholds = cursor.fetchall()
    conn.close()
    return dict(thresholds)


def resolve_alert(report_id, user_id, role):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    if role == 'admin':
        cursor.execute('UPDATE clinic_reports SET alert_triggered = 0 WHERE id = ?', (report_id,))
    else:
        cursor.execute('UPDATE clinic_reports SET alert_triggered = 0 WHERE id = ? AND user_id = ?',
                       (report_id, user_id))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def delete_report(report_id, user_id, role):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    if role == 'admin':
        cursor.execute("DELETE FROM clinic_reports WHERE id = ?", (report_id,))
    else:
        cursor.execute("DELETE FROM clinic_reports WHERE id = ? AND user_id = ?", (report_id, user_id))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0, "Report deleted!"


def get_report_by_id(report_id, user_id, role):
    conn = sqlite3.connect(DB_FILE)
    if role == 'admin':
        query = "SELECT * FROM clinic_reports WHERE id = ?"
        df = pd.read_sql_query(query, conn, params=[report_id])
    else:
        query = "SELECT * FROM clinic_reports WHERE id = ? AND user_id = ?"
        df = pd.read_sql_query(query, conn, params=[report_id, user_id])
    conn.close()
    if df.empty:
        return None
    return df.iloc[0].to_dict()


def update_report(report_id, report_data, user_id, role):
    thresholds = get_alert_thresholds()
    alert_triggered = 0
    if report_data['malaria_cases'] > thresholds.get('malaria', 50):
        alert_triggered = 1

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    if role == 'admin':
        cursor.execute('''
            UPDATE clinic_reports 
            SET date = ?, clinic_name = ?, malaria_cases = ?, tb_cases = ?, 
                maternal_visits = ?, under5_vaccinations = ?, alert_triggered = ?
            WHERE id = ?
        ''', (report_data['date'], report_data['clinic_name'], report_data['malaria_cases'],
              report_data['tb_cases'], report_data['maternal_visits'], report_data['under5_vaccinations'],
              alert_triggered, report_id))
    else:
        cursor.execute('''
            UPDATE clinic_reports 
            SET date = ?, clinic_name = ?, malaria_cases = ?, tb_cases = ?, 
                maternal_visits = ?, under5_vaccinations = ?, alert_triggered = ?
            WHERE id = ? AND user_id = ?
        ''', (report_data['date'], report_data['clinic_name'], report_data['malaria_cases'],
              report_data['tb_cases'], report_data['maternal_visits'], report_data['under5_vaccinations'],
              alert_triggered, report_id, user_id))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0, "Report updated!"


# ============================================================
# LOGIN PAGE
# ============================================================

def show_login():
    st.markdown(MODERN_MOBILE_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="mobile-header">
        <h1>🏥 Rural Health System</h1>
        <p>Mobile-Optimized | Offline-First</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

        with tab1:
            with st.form("login_form"):
                st.text_input("Username", key="login_username", placeholder="Enter your username")
                st.text_input("Password", type="password", key="login_password", placeholder="Enter your password")
                submitted = st.form_submit_button("Login", use_container_width=True)

                if submitted:
                    user = authenticate_user(st.session_state.login_username, st.session_state.login_password)
                    if user['authenticated']:
                        st.session_state['user'] = user
                        st.success(f"✅ Welcome back, {user['username']}!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")

        with tab2:
            with st.form("register_form"):
                st.text_input("Username", key="reg_username", placeholder="Choose a username")
                st.text_input("Password", type="password", key="reg_password", placeholder="Choose a password")
                st.text_input("Confirm Password", type="password", key="reg_confirm", placeholder="Confirm password")
                st.text_input("Clinic Name", key="reg_clinic", placeholder="Your clinic name")

                if st.form_submit_button("Register", use_container_width=True):
                    if st.session_state.reg_password != st.session_state.reg_confirm:
                        st.error("❌ Passwords don't match")
                    elif len(st.session_state.reg_password) < 4:
                        st.error("❌ Password too short")
                    elif not st.session_state.reg_username or not st.session_state.reg_clinic:
                        st.error("❌ All fields required")
                    else:
                        success, msg = register_user(st.session_state.reg_username, st.session_state.reg_password,
                                                     st.session_state.reg_clinic)
                        if success:
                            st.success(f"✅ {msg}")
                            st.info("🔐 Please login with your new account")
                        else:
                            st.error(f"❌ {msg}")

        st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# MAIN APP
# ============================================================

def logged_in_app():
    user = st.session_state['user']

    st.markdown(MODERN_MOBILE_CSS, unsafe_allow_html=True)

    # Header
    st.markdown(f"""
    <div class="mobile-header">
        <h1>🏥 Rural Health System</h1>
        <p>Empowering Rural Healthcare</p>
    </div>

    <div class="user-bar">
        <div class="user-info">
            <div class="user-avatar">
                {user['username'][0].upper()}
            </div>
            <div class="user-details">
                <div class="user-name">{user['username']}</div>
                <div class="user-role">{user['role'].title()} • {user['clinic_name']}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Get data
    df = get_all_reports(user['id'], user['role'])
    alerts = get_active_alerts(user['id'], user['role'])

    # Alert banner if active alerts
    if not alerts.empty:
        st.markdown(f"""
        <div class="alert-banner" onclick="alert('Go to Reports to view alerts')">
            <div class="alert-icon">🚨</div>
            <div class="alert-content">
                <div class="alert-title">{len(alerts)} Active Alert(s)</div>
                <div class="alert-message">Tap to review urgent reports</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Stats grid
    if not df.empty:
        st.markdown("""
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-icon">📋</div>
                <div class="stat-value">{}</div>
                <div class="stat-label">Reports</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">🦟</div>
                <div class="stat-value">{}</div>
                <div class="stat-label">Malaria</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">💊</div>
                <div class="stat-value">{}</div>
                <div class="stat-label">TB Cases</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">🤰</div>
                <div class="stat-value">{}</div>
                <div class="stat-label">Maternal</div>
            </div>
        </div>
        """.format(len(df), df['malaria_cases'].sum(), df['tb_cases'].sum(), df['maternal_visits'].sum()),
                    unsafe_allow_html=True)

    # Navigation - Simple radio for mobile
    st.markdown('<div class="main-content">', unsafe_allow_html=True)

    nav = st.radio(
        "Menu",
        ["📝 Add Report", "📊 Dashboard", "📋 Reports", "⚙️ Settings"],
        horizontal=True,
        label_visibility="collapsed"
    )

    # ========================================================
    # ADD REPORT
    # ========================================================

    if nav == "📝 Add Report":
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📝 New Clinic Report</div>', unsafe_allow_html=True)

        thresholds = get_alert_thresholds()
        st.caption(f"⚠️ Alert: >{thresholds.get('malaria', 50)} malaria cases triggers alert")

        with st.form("mobile_report_form"):
            if user['clinic_name'] != "District Office":
                clinic = st.text_input("Clinic Name", value=user['clinic_name'])
            else:
                clinic = st.text_input("Clinic Name", placeholder="e.g., Silobela Clinic")

            date = st.date_input("Report Date", datetime.now())

            st.markdown('<div class="number-grid">', unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                malaria = st.number_input("🦟 Malaria", min_value=0, value=0, step=1)
                maternal = st.number_input("🤰 Maternal", min_value=0, value=0, step=1)
            with col2:
                tb = st.number_input("💊 TB", min_value=0, value=0, step=1)
                vaccinations = st.number_input("💉 Vaccinations", min_value=0, value=0, step=1)
            st.markdown('</div>', unsafe_allow_html=True)

            submitted = st.form_submit_button("💾 Save Report", use_container_width=True)

            if submitted:
                if not clinic:
                    st.error("❌ Clinic name required")
                else:
                    report = {
                        'date': date.strftime("%Y-%m-%d"),
                        'clinic_name': clinic.title(),
                        'malaria_cases': malaria,
                        'tb_cases': tb,
                        'maternal_visits': maternal,
                        'under5_vaccinations': vaccinations,
                        'user_id': user['id']
                    }

                    alert_triggered, alert_msg = save_report(report, user)

                    if alert_triggered:
                        st.error(f"🚨 {alert_msg}")
                    else:
                        st.success(f"✅ Report saved for {clinic.title()}!")
                        st.balloons()

                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # DASHBOARD
    # ========================================================

    elif nav == "📊 Dashboard":
        if df.empty:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">📭</div>
                <div>No data yet</div>
                <div style="font-size: 0.8rem;">Add your first report to see insights</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Malaria trend chart
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">📈 Malaria Trend</div>', unsafe_allow_html=True)

            trend_data = df.groupby('date')['malaria_cases'].sum().reset_index()
            trend_data = trend_data.sort_values('date').tail(7)

            if not trend_data.empty:
                fig = px.line(trend_data, x='date', y='malaria_cases',
                              title="Last 7 Days",
                              labels={'date': '', 'malaria_cases': 'Cases'})
                fig.update_layout(height=250, margin=dict(l=10, r=10, t=40, b=10),
                                  plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                fig.update_traces(line=dict(color='#667eea', width=3))
                st.plotly_chart(fig, use_container_width=True)

            st.markdown('</div>', unsafe_allow_html=True)

            # Top clinics
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">🏆 Top Clinics</div>', unsafe_allow_html=True)

            top_clinics = df.groupby('clinic_name')['malaria_cases'].sum().sort_values(ascending=False).head(5)

            for clinic, cases in top_clinics.items():
                percentage = (cases / df['malaria_cases'].sum() * 100) if df['malaria_cases'].sum() > 0 else 0
                st.markdown(f"""
                <div style="margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
                        <strong style="font-size: 0.85rem;">{clinic}</strong>
                        <span style="font-size: 0.75rem; color: #666;">{cases} cases</span>
                    </div>
                    <div style="background: #e0e0e0; border-radius: 10px; height: 6px; overflow: hidden;">
                        <div style="background: linear-gradient(90deg, #667eea, #764ba2); width: {percentage}%; height: 100%;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # REPORTS LIST
    # ========================================================

    elif nav == "📋 Reports":
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📋 All Reports</div>', unsafe_allow_html=True)

        if df.empty:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">📭</div>
                <div>No reports yet</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Search
            search = st.text_input("🔍 Search", placeholder="Filter by clinic...")

            filtered_df = df
            if search:
                filtered_df = df[df['clinic_name'].str.contains(search, case=False)]

            # Export button
            csv = filtered_df.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Export CSV", csv, f"reports_{datetime.now().strftime('%Y%m%d')}.csv",
                               use_container_width=True)

            st.markdown("---")

            # Display reports as cards
            for _, row in filtered_df.head(20).iterrows():
                alert_class = "alert" if row['alert_triggered'] else ""
                alert_badge = '<span class="alert-badge">🚨 ALERT</span>' if row['alert_triggered'] else ''

                st.markdown(f"""
                <div class="report-card {alert_class}">
                    <div class="report-header">
                        <div class="report-clinic">🏥 {row['clinic_name']}</div>
                        <div class="report-date">📅 {row['date']}</div>
                    </div>
                    <div class="report-stats">
                        <div class="report-stat"><strong>🦟</strong> {row['malaria_cases']}</div>
                        <div class="report-stat"><strong>💊</strong> {row['tb_cases']}</div>
                        <div class="report-stat"><strong>🤰</strong> {row['maternal_visits']}</div>
                        <div class="report-stat"><strong>💉</strong> {row['under5_vaccinations']}</div>
                    </div>
                    <div style="display: flex; gap: 0.5rem; margin-top: 0.5rem;">
                        {alert_badge}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Action buttons
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"✏️ Edit", key=f"edit_{row['id']}"):
                        st.session_state['edit_id'] = row['id']
                        st.rerun()
                with col2:
                    if st.button(f"🗑️ Delete", key=f"del_{row['id']}"):
                        success, msg = delete_report(row['id'], user['id'], user['role'])
                        if success:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

                st.markdown("---")

            # Edit modal
            if 'edit_id' in st.session_state:
                report = get_report_by_id(st.session_state['edit_id'], user['id'], user['role'])
                if report:
                    st.markdown("### ✏️ Edit Report")
                    with st.form("edit_form"):
                        col1, col2 = st.columns(2)
                        with col1:
                            edit_clinic = st.text_input("Clinic", report['clinic_name'])
                            edit_date = st.date_input("Date", datetime.strptime(report['date'], "%Y-%m-%d"))
                        with col2:
                            edit_malaria = st.number_input("Malaria", int(report['malaria_cases']))
                            edit_tb = st.number_input("TB", int(report['tb_cases']))
                            edit_maternal = st.number_input("Maternal", int(report['maternal_visits']))
                            edit_vaccinations = st.number_input("Vaccinations", int(report['under5_vaccinations']))

                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("💾 Save"):
                                updated = {
                                    'date': edit_date.strftime("%Y-%m-%d"),
                                    'clinic_name': edit_clinic.title(),
                                    'malaria_cases': edit_malaria,
                                    'tb_cases': edit_tb,
                                    'maternal_visits': edit_maternal,
                                    'under5_vaccinations': edit_vaccinations
                                }
                                success, msg = update_report(st.session_state['edit_id'], updated, user['id'],
                                                             user['role'])
                                if success:
                                    st.success(msg)
                                    del st.session_state['edit_id']
                                    st.rerun()
                                else:
                                    st.error(msg)
                        with col2:
                            if st.form_submit_button("❌ Cancel"):
                                del st.session_state['edit_id']
                                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # SETTINGS
    # ========================================================

    elif nav == "⚙️ Settings":
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">⚙️ Settings</div>', unsafe_allow_html=True)

        if user['role'] == 'admin':
            thresholds = get_alert_thresholds()

            st.markdown("### Alert Thresholds")

            col1, col2 = st.columns(2)
            with col1:
                new_malaria = st.number_input("🦟 Malaria", min_value=1, max_value=500,
                                              value=thresholds.get('malaria', 50))
                if st.button("Save Malaria", use_container_width=True):
                    conn = sqlite3.connect(DB_FILE)
                    cursor = conn.cursor()
                    cursor.execute('UPDATE alert_thresholds SET threshold = ? WHERE disease = ?',
                                   (new_malaria, 'malaria'))
                    conn.commit()
                    conn.close()
                    st.success(f"✅ Malaria threshold set to {new_malaria}")
                    st.rerun()

            with col2:
                new_tb = st.number_input("💊 TB", min_value=1, max_value=200, value=thresholds.get('tb', 20))
                if st.button("Save TB", use_container_width=True):
                    conn = sqlite3.connect(DB_FILE)
                    cursor = conn.cursor()
                    cursor.execute('UPDATE alert_thresholds SET threshold = ? WHERE disease = ?', (new_tb, 'tb'))
                    conn.commit()
                    conn.close()
                    st.success(f"✅ TB threshold set to {new_tb}")
                    st.rerun()

        st.markdown("### About")
        st.write("**Version:** 2.0 (Mobile Optimized)")
        st.write("**Data Storage:** Local SQLite Database")
        st.write("**Offline Mode:** Works without internet")

        st.markdown("---")

        if st.button("🚪 Logout", use_container_width=True):
            del st.session_state['user']
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# RUN THE APP
# ============================================================

setup_database()

st.set_page_config(
    page_title="Rural Health System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if 'user' not in st.session_state:
    show_login()
else:
    logged_in_app()