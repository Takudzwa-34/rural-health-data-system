# app.py - Complete with Role-Based Access, Announcements on Alerts Page Only
# Run with: streamlit run app.py

import streamlit as st
import os
import sqlite3
import hashlib
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
import warnings

warnings.filterwarnings('ignore')

DB_FILE = "health_data.db"
BACKUP_DIR = "backups"
AUDIT_LOG_FILE = "audit_log.json"
ANNOUNCEMENTS_FILE = "announcements.json"

# ============================================================
# MODERN CSS DESIGN SYSTEM
# ============================================================

MODERN_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    * {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }

    .modern-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .modern-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 48px rgba(0, 0, 0, 0.15);
    }

    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        padding: 1.25rem;
        color: white;
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }

    .metric-card:hover {
        transform: scale(1.02);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
    }

    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        margin: 0.5rem 0;
    }

    .metric-label {
        font-size: 0.85rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .alert-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 15px;
        padding: 1rem;
        margin: 0.5rem 0;
        color: white;
        animation: pulse 2s infinite;
    }

    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.01); }
    }

    .success-card {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        border-radius: 15px;
        padding: 1rem;
        margin: 0.5rem 0;
        color: white;
    }

    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.6rem 1.2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }

    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
    }

    .stTextInput input, .stNumberInput input, .stDateInput input, .stSelectbox select {
        border-radius: 12px !important;
        border: 2px solid #e0e0e0 !important;
        padding: 0.6rem !important;
        transition: all 0.3s ease;
    }

    .stTextInput input:focus, .stNumberInput input:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
    }

    .css-1d391kg, .stSidebar {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }

    .header-banner {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        padding: 2rem;
        margin-bottom: 2rem;
        color: white;
        text-align: center;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    }

    .header-title {
        font-size: 2rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }

    .header-subtitle {
        font-size: 1rem;
        opacity: 0.9;
    }

    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    .badge-high {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
    }

    .badge-medium {
        background: linear-gradient(135deg, #f6d365 0%, #fda085 100%);
        color: white;
    }

    .badge-low {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
    }

    .footer {
        text-align: center;
        padding: 2rem;
        color: #666;
        font-size: 0.8rem;
    }

    .announcement {
        background: linear-gradient(135deg, #f6d365 0%, #fda085 100%);
        border-radius: 15px;
        padding: 1rem;
        margin: 0.5rem 0;
        color: #333;
        border-left: 5px solid #f5576c;
    }

    .heatmap-legend {
        display: flex;
        justify-content: center;
        gap: 1rem;
        margin-top: 1rem;
        flex-wrap: wrap;
    }

    .legend-color {
        width: 20px;
        height: 20px;
        border-radius: 4px;
        display: inline-block;
    }

    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }

    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }

    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .fade-in {
        animation: fadeInUp 0.6s ease-out;
    }
</style>
"""


# ============================================================
# DATABASE SETUP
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
            language TEXT DEFAULT 'english',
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
            latitude REAL DEFAULT -19.0154,
            longitude REAL DEFAULT 29.1549,
            alert_triggered BOOLEAN DEFAULT 0,
            alert_message TEXT,
            is_anomaly BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS offline_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_data TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            synced BOOLEAN DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alert_thresholds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disease TEXT UNIQUE NOT NULL,
            threshold INTEGER DEFAULT 50,
            is_active BOOLEAN DEFAULT 1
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

    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)


# ============================================================
# ANNOUNCEMENT FUNCTIONS
# ============================================================

def save_announcement(message, created_by):
    announcements = []
    if os.path.exists(ANNOUNCEMENTS_FILE):
        with open(ANNOUNCEMENTS_FILE, 'r') as f:
            try:
                announcements = json.load(f)
            except:
                announcements = []

    announcements.insert(0, {
        'message': message,
        'created_by': created_by,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M"),
        'id': len(announcements) + 1
    })

    if len(announcements) > 20:
        announcements = announcements[:20]

    with open(ANNOUNCEMENTS_FILE, 'w') as f:
        json.dump(announcements, f, indent=2)


def get_announcements():
    if not os.path.exists(ANNOUNCEMENTS_FILE):
        return []
    with open(ANNOUNCEMENTS_FILE, 'r') as f:
        try:
            return json.load(f)
        except:
            return []


def delete_announcement(announcement_id):
    announcements = get_announcements()
    announcements = [a for a in announcements if a.get('id') != announcement_id]
    with open(ANNOUNCEMENTS_FILE, 'w') as f:
        json.dump(announcements, f, indent=2)


# ============================================================
# LANGUAGE SUPPORT
# ============================================================

TRANSLATIONS = {
    'english': {
        'welcome': 'Welcome',
        'dashboard': 'Dashboard',
        'add_report': 'Add Report',
        'reports': 'Reports',
        'alerts': 'Alerts',
        'settings': 'Settings',
        'audit_log': 'Audit Log',
        'edit_delete': 'Edit/Delete',
        'analytics': 'Analytics',
        'heatmap': 'Heat Map',
        'predictive': 'Predictive Analytics',
        'anomaly': 'Anomaly Detection',
        'announcements': 'Announcements',
        'user_management': 'User Management',
        'total_reports': 'Total Reports',
        'malaria_cases': 'Malaria Cases',
        'tb_cases': 'TB Cases',
        'maternal_visits': 'Maternal Visits',
        'save': 'Save',
        'delete': 'Delete',
        'edit': 'Edit',
        'cancel': 'Cancel',
        'logout': 'Logout'
    },
    'shona': {
        'welcome': 'Mauya',
        'dashboard': 'Dhibhodhi',
        'add_report': 'Wedzera Report',
        'reports': 'Reports',
        'alerts': 'Nyangaridzo',
        'settings': 'Zvirongwa',
        'audit_log': 'Chinyorwa cheOdhiti',
        'edit_delete': 'Chinjisa/Bvisa',
        'analytics': 'Ongororo',
        'heatmap': 'Mepu Yekupisa',
        'predictive': 'Kufanotaura',
        'anomaly': 'Kuona Zvisingafaniri',
        'announcements': 'Zviziviso',
        'user_management': 'Kutonga Vashandisi',
        'total_reports': 'Reports Yese',
        'malaria_cases': 'Zviitiko zveMarariya',
        'tb_cases': 'Zviitiko zveTB',
        'maternal_visits': 'Kushanya kwaAmai',
        'save': 'Chengeta',
        'delete': 'Bvisa',
        'edit': 'Chinjisa',
        'cancel': 'Kanzura',
        'logout': 'Buditsa'
    },
    'ndebele': {
        'welcome': 'Siyakwamukela',
        'dashboard': 'Ideshibhodi',
        'add_report': 'Faka Umbiko',
        'reports': 'Imibiko',
        'alerts': 'Izexwayiso',
        'settings': 'Izilungiselelo',
        'audit_log': 'Umlando Wokuhlola',
        'edit_delete': 'Hlela/Susa',
        'analytics': 'Ukuhlaziya',
        'heatmap': 'Imephu Yokushisa',
        'predictive': 'Ukwembula',
        'anomaly': 'Ukuthola Okungajwayelekile',
        'announcements': 'Izimemezelo',
        'user_management': 'Ukuphatha Abasebenzisi',
        'total_reports': 'Imibiko Ephelele',
        'malaria_cases': 'Izehlakalo zeMalariya',
        'tb_cases': 'Izehlakalo zeTB',
        'maternal_visits': 'Ukuvakasha Kwabomama',
        'save': 'Gcina',
        'delete': 'Susa',
        'edit': 'Hlela',
        'cancel': 'Khansela',
        'logout': 'Phuma'
    }
}


def get_text(key, lang='english'):
    return TRANSLATIONS.get(lang, TRANSLATIONS['english']).get(key, key)


# ============================================================
# PREDICTIVE ANALYTICS
# ============================================================

def predict_future_trends(df):
    if df.empty or len(df) < 7:
        return None, None, None

    df_sorted = df.sort_values('date')
    df_sorted['days'] = (pd.to_datetime(df_sorted['date']) - pd.to_datetime(df_sorted['date'].min())).dt.days

    X = df_sorted['days'].values.reshape(-1, 1)
    y_malaria = df_sorted['malaria_cases'].values

    model_malaria = LinearRegression()
    model_malaria.fit(X, y_malaria)

    future_days = np.array([X.max() + i for i in range(1, 8)]).reshape(-1, 1)
    predictions = model_malaria.predict(future_days)
    predictions = np.maximum(predictions, 0)

    confidence = model_malaria.score(X, y_malaria)

    return predictions, confidence, model_malaria.coef_[0]


# ============================================================
# ANOMALY DETECTION
# ============================================================

def detect_anomalies(df):
    if df.empty or len(df) < 10:
        return df

    features = df[['malaria_cases', 'tb_cases', 'maternal_visits']].values
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features)

    iso_forest = IsolationForest(contamination=0.1, random_state=42)
    predictions = iso_forest.fit_predict(features_scaled)

    df['is_anomaly'] = (predictions == -1).astype(int)

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    for idx, row in df.iterrows():
        cursor.execute('UPDATE clinic_reports SET is_anomaly = ? WHERE id = ?',
                       (int(row['is_anomaly']), row['id']))
    conn.commit()
    conn.close()

    return df


# ============================================================
# HEAT MAP DATA
# ============================================================

CLINIC_COORDINATES = {
    'Harare Central': [-17.8252, 31.0335],
    'Bulawayo Clinic': [-20.1484, 28.5817],
    'Mutare Clinic': [-18.9757, 32.6709],
    'Gweru Clinic': [-19.4500, 29.8167],
    'Kwekwe Clinic': [-18.9200, 29.8200],
    'Masvingo Clinic': [-20.0737, 30.8298],
    'Marondera Clinic': [-17.9000, 31.5500],
    'Chinhoyi Clinic': [-17.3500, 30.2000],
    'Kadoma Clinic': [-18.3333, 29.9167],
    'Hwange Clinic': [-18.3667, 26.5000]
}


# ============================================================
# USER MANAGEMENT
# ============================================================

def get_all_users():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, clinic_name, role, created_at FROM users')
    users = cursor.fetchall()
    conn.close()
    return users


def delete_user(user_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()


def update_user_role(user_id, new_role):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET role = ? WHERE id = ?', (new_role, user_id))
    conn.commit()
    conn.close()


def update_user_language(user_id, language):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET language = ? WHERE id = ?', (language, user_id))
    conn.commit()
    conn.close()


# ============================================================
# DATABASE FUNCTIONS
# ============================================================

def log_audit(action, user_id, username, details):
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'action': action,
        'user_id': user_id,
        'username': username,
        'details': details
    }
    logs = []
    if os.path.exists(AUDIT_LOG_FILE):
        with open(AUDIT_LOG_FILE, 'r') as f:
            try:
                logs = json.load(f)
            except:
                logs = []
    logs.append(log_entry)
    if len(logs) > 500:
        logs = logs[-500:]
    with open(AUDIT_LOG_FILE, 'w') as f:
        json.dump(logs, f, indent=2)


def get_audit_logs(days=30):
    if not os.path.exists(AUDIT_LOG_FILE):
        return []
    with open(AUDIT_LOG_FILE, 'r') as f:
        logs = json.load(f)
    cutoff = datetime.now() - timedelta(days=days)
    logs = [l for l in logs if datetime.fromisoformat(l['timestamp']) > cutoff]
    return logs


def get_alert_thresholds():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT disease, threshold FROM alert_thresholds WHERE is_active = 1')
    thresholds = cursor.fetchall()
    conn.close()
    return dict(thresholds)


def update_alert_threshold(disease, threshold):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('UPDATE alert_thresholds SET threshold = ? WHERE disease = ?', (threshold, disease))
    conn.commit()
    conn.close()


def save_report(report_data, user):
    thresholds = get_alert_thresholds()
    alert_triggered = 0
    alert_message = None

    if report_data['malaria_cases'] > thresholds.get('malaria', 50):
        alert_triggered = 1
        alert_message = f"High malaria: {report_data['malaria_cases']} cases"
    elif report_data['tb_cases'] > thresholds.get('tb', 20):
        alert_triggered = 1
        alert_message = f"High TB: {report_data['tb_cases']} cases"

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    coords = CLINIC_COORDINATES.get(report_data['clinic_name'], [-19.0154, 29.1549])

    cursor.execute('''
        INSERT INTO clinic_reports (date, clinic_name, malaria_cases, tb_cases, maternal_visits, 
                                   under5_vaccinations, user_id, latitude, longitude, alert_triggered, alert_message)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (report_data['date'], report_data['clinic_name'], report_data['malaria_cases'],
          report_data['tb_cases'], report_data['maternal_visits'], report_data['under5_vaccinations'],
          report_data['user_id'], coords[0], coords[1], alert_triggered, alert_message))
    conn.commit()
    conn.close()

    if alert_triggered:
        log_audit("alert_triggered", user['id'], user['username'], alert_message)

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


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def authenticate(username, password):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, password_hash, clinic_name, role, language FROM users WHERE username = ?',
                   (username.lower(),))
    user = cursor.fetchone()
    conn.close()
    if user and user[2] == hash_password(password):
        return {'id': user[0], 'username': user[1], 'clinic_name': user[3], 'role': user[4],
                'language': user[5] if len(user) > 5 else 'english', 'authenticated': True}
    return {'authenticated': False}


def register_user(username, password, clinic_name, role='staff', language='english'):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO users (username, password_hash, clinic_name, role, language) VALUES (?, ?, ?, ?, ?)',
            (username.lower(), hash_password(password), clinic_name, role, language))
        conn.commit()
        log_audit("user_registered", 0, username, f"New user: {username}")
        return True, "User created!"
    except:
        return False, "Username exists!"
    finally:
        conn.close()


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
    if affected > 0:
        log_audit("report_deleted", user_id, "unknown", f"Report {report_id} deleted")
        return True, "Report deleted!"
    return False, "Report not found"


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
    alert_message = None

    if report_data['malaria_cases'] > thresholds.get('malaria', 50):
        alert_triggered = 1
        alert_message = f"Malaria spike: {report_data['malaria_cases']} cases"

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    if role == 'admin':
        cursor.execute('''
            UPDATE clinic_reports 
            SET date = ?, clinic_name = ?, malaria_cases = ?, tb_cases = ?, 
                maternal_visits = ?, under5_vaccinations = ?, alert_triggered = ?, alert_message = ?
            WHERE id = ?
        ''', (report_data['date'], report_data['clinic_name'], report_data['malaria_cases'],
              report_data['tb_cases'], report_data['maternal_visits'], report_data['under5_vaccinations'],
              alert_triggered, alert_message, report_id))
    else:
        cursor.execute('''
            UPDATE clinic_reports 
            SET date = ?, clinic_name = ?, malaria_cases = ?, tb_cases = ?, 
                maternal_visits = ?, under5_vaccinations = ?, alert_triggered = ?, alert_message = ?
            WHERE id = ? AND user_id = ?
        ''', (report_data['date'], report_data['clinic_name'], report_data['malaria_cases'],
              report_data['tb_cases'], report_data['maternal_visits'], report_data['under5_vaccinations'],
              alert_triggered, alert_message, report_id, user_id))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0, "Report updated!"


def backup_database():
    import shutil
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = os.path.join(BACKUP_DIR, f"health_data_backup_{timestamp}.db")
    shutil.copy2(DB_FILE, backup_file)
    backups = sorted([f for f in os.listdir(BACKUP_DIR) if f.startswith('health_data_backup_')])
    for old_backup in backups[:-20]:
        os.remove(os.path.join(BACKUP_DIR, old_backup))
    log_audit("backup_created", 0, "system", f"Backup: {backup_file}")
    return backup_file


def list_backups():
    if not os.path.exists(BACKUP_DIR):
        return []
    return [f for f in os.listdir(BACKUP_DIR) if f.startswith('health_data_backup_')]


def is_online():
    import socket
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=2)
        return True
    except:
        return False


def get_queued_count():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM offline_queue WHERE synced = 0')
    count = cursor.fetchone()[0]
    conn.close()
    return count


def sync_queued():
    if not is_online():
        return 0
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT id, report_data FROM offline_queue WHERE synced = 0')
    queued = cursor.fetchall()
    synced = 0
    for q in queued:
        report = json.loads(q[1])
        try:
            conn2 = sqlite3.connect(DB_FILE)
            cursor2 = conn2.cursor()
            cursor2.execute('''
                INSERT INTO clinic_reports (date, clinic_name, malaria_cases, tb_cases, 
                                           maternal_visits, under5_vaccinations, user_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (report['date'], report['clinic_name'], report['malaria_cases'],
                  report['tb_cases'], report['maternal_visits'], report['under5_vaccinations'],
                  report['user_id']))
            conn2.commit()
            conn2.close()
            cursor.execute('UPDATE offline_queue SET synced = 1 WHERE id = ?', (q[0],))
            synced += 1
        except:
            pass
    conn.commit()
    conn.close()
    return synced


# ============================================================
# LOGIN UI
# ============================================================

def show_login():
    st.markdown(MODERN_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="header-banner fade-in">
        <div class="header-title">🏥 Rural Health Data System</div>
        <div class="header-subtitle">Empowering Rural Healthcare with Data-Driven Insights</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown('<div class="modern-card">', unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

        with tab1:
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Login", use_container_width=True)

                if submitted:
                    user = authenticate(username, password)
                    if user['authenticated']:
                        st.session_state['user'] = user
                        log_audit("login", user['id'], user['username'], "User logged in")
                        st.success(f"✅ Welcome back, {user['username']}!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")

        with tab2:
            with st.form("register_form"):
                new_user = st.text_input("Username", placeholder="Choose a username")
                new_pass = st.text_input("Password", type="password", placeholder="Choose a password")
                confirm_pass = st.text_input("Confirm Password", type="password", placeholder="Confirm password")
                clinic = st.text_input("Clinic Name", placeholder="Your clinic name")
                language = st.selectbox("Preferred Language", ["english", "shona", "ndebele"])

                if st.form_submit_button("Register", use_container_width=True):
                    if new_pass != confirm_pass:
                        st.error("❌ Passwords don't match")
                    elif len(new_pass) < 4:
                        st.error("❌ Password must be at least 4 characters")
                    elif not new_user or not clinic:
                        st.error("❌ Username and Clinic name required")
                    else:
                        success, msg = register_user(new_user, new_pass, clinic, 'staff', language)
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
    lang = user.get('language', 'english')

    if 'selected_language' in st.session_state:
        lang = st.session_state.selected_language

    st.markdown(MODERN_CSS, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="header-banner fade-in">
        <div class="header-title">🏥 Rural Health Data System</div>
        <div class="header-subtitle">{get_text('welcome', lang)} {user['username']} | {user['clinic_name']} | {user['role'].title()}</div>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align: center; padding: 1rem;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        border-radius: 50%; width: 80px; height: 80px; margin: 0 auto 1rem auto;
                        display: flex; align-items: center; justify-content: center;">
                <span style="font-size: 2.5rem;">👤</span>
            </div>
            <h3 style="color: white; margin: 0;">{user['username']}</h3>
            <p style="color: rgba(255,255,255,0.7); margin: 0;">{user['role'].title()}</p>
            <p style="color: rgba(255,255,255,0.5); font-size: 0.8rem;">🏥 {user['clinic_name']}</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        queued = get_queued_count()
        if queued > 0:
            st.warning(f"📤 {queued} pending sync")
            if is_online() and st.button("🔄 Sync Now", use_container_width=True):
                synced = sync_queued()
                if synced > 0:
                    st.success(f"Synced {synced} reports")
                    st.rerun()
        else:
            if is_online():
                st.success("✅ Connected")
            else:
                st.warning("📡 Offline Mode")

        st.markdown("---")

        st.markdown("### 🌐 Language")
        selected_lang = st.selectbox("", ["english", "shona", "ndebele"],
                                     index=["english", "shona", "ndebele"].index(lang),
                                     label_visibility="collapsed")
        if selected_lang != lang:
            st.session_state.selected_language = selected_lang
            update_user_language(user['id'], selected_lang)
            st.rerun()

        st.markdown("---")

        st.markdown("### 📱 Menu")

        # Staff navigation (no Settings, Audit Log, User Management, Announcements create)
        staff_nav_options = [
            "📝 Add Report", "📊 Dashboard", "📋 Reports", "✏️ Edit/Delete",
            "🚨 Alerts", "📈 Analytics", "🗺️ Heat Map", "🔮 Predictive",
            "⚠️ Anomaly Detection"
        ]

        # Admin-only options
        admin_options = ["📢 Announcements", "👥 User Management", "⚙️ Settings", "📜 Audit Log"]

        if user['role'] == 'admin':
            final_nav_options = staff_nav_options + admin_options
        else:
            final_nav_options = staff_nav_options

        page = st.radio("", final_nav_options, label_visibility="collapsed")

        st.markdown("---")

        if st.button("🚪 Logout", use_container_width=True):
            log_audit("logout", user['id'], user['username'], "User logged out")
            del st.session_state['user']
            st.rerun()

    df = get_all_reports(user['id'], user['role'])
    df = detect_anomalies(df) if not df.empty else df

    alert_df = get_active_alerts(user['id'], user['role'])
    if not alert_df.empty and page != "🚨 Alerts":
        st.markdown(f"""
        <div class="alert-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <strong>🚨 {len(alert_df)} Active Alert(s)</strong><br>
            Please review the Alerts section for details.
        </div>
        """, unsafe_allow_html=True)

    # ========================================================
    # ADD REPORT PAGE
    # ========================================================

    if page == "📝 Add Report":
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("📝 New Clinic Report")

        thresholds = get_alert_thresholds()
        st.info(f"⚠️ Alert thresholds: Malaria > {thresholds.get('malaria', 50)} cases will trigger alerts")

        with st.form("report_form"):
            col1, col2 = st.columns(2)

            with col1:
                if user['clinic_name'] != "District Office":
                    clinic = st.text_input("🏥 Clinic Name", value=user['clinic_name'])
                else:
                    clinic = st.text_input("🏥 Clinic Name", placeholder="e.g., Silobela Clinic")
                date = st.date_input("📅 Report Date", datetime.now())

            with col2:
                malaria = st.number_input("🦟 Malaria Cases", min_value=0, value=0, step=1)
                tb = st.number_input("💊 TB Cases", min_value=0, value=0, step=1)
                maternal = st.number_input("🤰 Maternal Visits", min_value=0, value=0, step=1)
                vaccinations = st.number_input("💉 Under-5 Vaccinations", min_value=0, value=0, step=1)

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
                        st.success(f"✅ Report saved successfully for {clinic.title()}!")
                        st.balloons()

                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # DASHBOARD PAGE
    # ========================================================

    elif page == "📊 Dashboard":
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("📊 Dashboard")

        if not df.empty:
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">📋 Total Reports</div>
                    <div class="metric-value">{len(df)}</div>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">🦟 Malaria Cases</div>
                    <div class="metric-value">{df['malaria_cases'].sum()}</div>
                </div>
                """, unsafe_allow_html=True)
            with col3:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">💊 TB Cases</div>
                    <div class="metric-value">{df['tb_cases'].sum()}</div>
                </div>
                """, unsafe_allow_html=True)
            with col4:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">🤰 Maternal Visits</div>
                    <div class="metric-value">{df['maternal_visits'].sum()}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")

        if not df.empty:
            st.subheader("📈 Malaria Trend")
            trend_data = df.groupby('date')['malaria_cases'].sum().reset_index()
            trend_data = trend_data.sort_values('date')

            fig = px.line(trend_data, x='date', y='malaria_cases',
                          title="Daily Malaria Cases",
                          labels={'date': 'Date', 'malaria_cases': 'Cases'})
            fig.update_layout(height=400, plot_bgcolor='rgba(0,0,0,0)',
                              paper_bgcolor='rgba(0,0,0,0)')
            fig.update_traces(line=dict(color='#667eea', width=3))
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("🏆 Top Clinics by Malaria")
            top_clinics = df.groupby('clinic_name')['malaria_cases'].sum().sort_values(ascending=False).head(5)

            for clinic, cases in top_clinics.items():
                percentage = (cases / df['malaria_cases'].sum() * 100) if df['malaria_cases'].sum() > 0 else 0
                st.markdown(f"""
                <div style="margin: 10px 0;">
                    <div style="display: flex; justify-content: space-between;">
                        <strong>{clinic}</strong>
                        <span>{cases} cases ({percentage:.1f}%)</span>
                    </div>
                    <div style="background: #e0e0e0; border-radius: 10px; height: 8px; overflow: hidden;">
                        <div style="background: linear-gradient(90deg, #667eea, #764ba2); width: {percentage}%; height: 100%;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("📭 No data yet. Add your first report to see insights!")

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # REPORTS PAGE
    # ========================================================

    elif page == "📋 Reports":
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("📋 All Reports")

        if df.empty:
            st.info("No reports yet")
        else:
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Export to CSV", csv, f"reports_{datetime.now().strftime('%Y%m%d')}.csv",
                               use_container_width=True)

            st.markdown("---")

            for _, row in df.head(20).iterrows():
                alert_badge = '<span class="badge badge-high">🚨 ALERT</span>' if row[
                    'alert_triggered'] else '<span class="badge badge-low">✅ NORMAL</span>'
                anomaly_badge = '<span class="badge badge-medium">⚠️ ANOMALY</span>' if row.get('is_anomaly', 0) else ''

                st.markdown(f"""
                <div style="background: {'rgba(255,68,68,0.1)' if row['alert_triggered'] else 'white'}; 
                            border-radius: 15px; padding: 1rem; margin: 0.5rem 0;
                            border: 1px solid {'#ff4444' if row['alert_triggered'] else '#e0e0e0'};
                            transition: all 0.3s ease;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>🏥 {row['clinic_name']}</strong><br>
                            📅 {row['date']}<br>
                            🦟 Malaria: {row['malaria_cases']} | 💊 TB: {row['tb_cases']}<br>
                            🤰 Maternal: {row['maternal_visits']} | 💉 Vaccinations: {row['under5_vaccinations']}
                        </div>
                        <div>
                            {alert_badge} {anomaly_badge}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # EDIT/DELETE PAGE
    # ========================================================

    elif page == "✏️ Edit/Delete":
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("✏️ Edit or Delete Reports")

        if df.empty:
            st.info("No reports to edit or delete")
        else:
            report_options = [f"ID {row['id']} | {row['date']} | {row['clinic_name']} (Malaria: {row['malaria_cases']})"
                              for _, row in df.iterrows()]

            selected_idx = st.selectbox("Select a report to edit or delete", range(len(report_options)),
                                        format_func=lambda x: report_options[x])

            if selected_idx is not None:
                selected_report = df.iloc[selected_idx]
                report_id = selected_report['id']

                col1, col2 = st.columns(2)

                with col1:
                    if st.button("✏️ Edit This Report", use_container_width=True):
                        st.session_state['edit_id'] = report_id

                with col2:
                    if st.button("🗑️ Delete This Report", use_container_width=True):
                        success, msg = delete_report(report_id, user['id'], user['role'])
                        if success:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

                if 'edit_id' in st.session_state and st.session_state['edit_id'] == report_id:
                    st.markdown("---")
                    st.subheader(f"✏️ Editing Report #{report_id}")

                    with st.form("edit_form"):
                        col1, col2 = st.columns(2)

                        with col1:
                            edit_clinic = st.text_input("Clinic Name", value=selected_report['clinic_name'])
                            edit_date = st.date_input("Report Date",
                                                      value=datetime.strptime(selected_report['date'], "%Y-%m-%d"))

                        with col2:
                            edit_malaria = st.number_input("Malaria Cases", value=int(selected_report['malaria_cases']))
                            edit_tb = st.number_input("TB Cases", value=int(selected_report['tb_cases']))
                            edit_maternal = st.number_input("Maternal Visits",
                                                            value=int(selected_report['maternal_visits']))
                            edit_vaccinations = st.number_input("Under-5 Vaccinations",
                                                                value=int(selected_report['under5_vaccinations']))

                        col1, col2 = st.columns(2)

                        with col1:
                            if st.form_submit_button("💾 Save Changes"):
                                updated_data = {
                                    'date': edit_date.strftime("%Y-%m-%d"),
                                    'clinic_name': edit_clinic.title(),
                                    'malaria_cases': edit_malaria,
                                    'tb_cases': edit_tb,
                                    'maternal_visits': edit_maternal,
                                    'under5_vaccinations': edit_vaccinations
                                }
                                success, msg = update_report(report_id, updated_data, user['id'], user['role'])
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
    # ALERTS PAGE (with announcements)
    # ========================================================

    elif page == "🚨 Alerts":
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("🚨 Active Alerts")

        alerts = get_active_alerts(user['id'], user['role'])

        if alerts.empty:
            st.success("✅ No active alerts! All reports are within normal ranges.")
        else:
            st.warning(f"⚠️ {len(alerts)} active alert(s) requiring attention")

            for _, row in alerts.iterrows():
                st.markdown(f"""
                <div class="alert-card">
                    <strong>🚨 {row['clinic_name']} - {row['date']}</strong><br>
                    📊 {row['alert_message'] or f'Malaria: {row['malaria_cases']} cases, TB: {row['tb_cases']} cases'}
                </div>
                """, unsafe_allow_html=True)

                if user['role'] == 'admin':
                    if st.button(f"✅ Mark Resolved", key=f"resolve_{row['id']}"):
                        if resolve_alert(row['id'], user['id'], user['role']):
                            st.success("Alert marked as resolved!")
                            st.rerun()

        # Display Announcements on Alerts Page Only
        st.markdown("---")
        st.markdown("### 📢 Announcements")

        announcements = get_announcements()
        if announcements:
            for ann in announcements[:10]:
                st.markdown(f"""
                <div class="announcement">
                    <strong>📢 {ann['message']}</strong><br>
                    <small>Posted by {ann['created_by']} on {ann['timestamp']}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No announcements yet")

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # ANALYTICS PAGE
    # ========================================================

    elif page == "📈 Analytics":
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("📈 Advanced Analytics")

        if df.empty:
            st.info("Not enough data for analytics. Add more reports first.")
        else:
            col1, col2 = st.columns(2)

            with col1:
                df_copy = df.copy()
                df_copy['month'] = pd.to_datetime(df_copy['date']).dt.strftime('%Y-%m')
                monthly = df_copy.groupby('month')[['malaria_cases', 'tb_cases']].sum().reset_index()

                fig_monthly = px.bar(monthly, x='month', y=['malaria_cases', 'tb_cases'],
                                     title="Monthly Cases Comparison",
                                     barmode='group')
                fig_monthly.update_layout(height=350)
                st.plotly_chart(fig_monthly, use_container_width=True)

            with col2:
                corr_data = df[['malaria_cases', 'tb_cases', 'maternal_visits', 'under5_vaccinations']].corr()
                fig_corr = px.imshow(corr_data, text_auto=True, aspect="auto",
                                     title="Disease Correlation Matrix",
                                     color_continuous_scale='RdBu')
                fig_corr.update_layout(height=350)
                st.plotly_chart(fig_corr, use_container_width=True)

            st.subheader("📅 Weekly Pattern Analysis")
            df_copy = df.copy()
            df_copy['weekday'] = pd.to_datetime(df_copy['date']).dt.day_name()
            weekly_pattern = df_copy.groupby('weekday')['malaria_cases'].mean().reindex(
                ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])

            fig_weekly = px.bar(x=weekly_pattern.index, y=weekly_pattern.values,
                                title="Average Malaria Cases by Day of Week",
                                labels={'x': 'Day', 'y': 'Average Cases'})
            fig_weekly.update_layout(height=350)
            st.plotly_chart(fig_weekly, use_container_width=True)

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # HEAT MAP PAGE
    # ========================================================

    elif page == "🗺️ Heat Map":
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("🗺️ Geographic Disease Heat Map")

        if df.empty:
            st.info("No data available for heat map. Add reports first.")
        else:
            clinic_agg = df.groupby('clinic_name').agg({
                'malaria_cases': 'sum',
                'tb_cases': 'sum',
                'latitude': 'first',
                'longitude': 'first'
            }).reset_index()

            fig = px.scatter_mapbox(
                clinic_agg,
                lat='latitude',
                lon='longitude',
                size='malaria_cases',
                color='malaria_cases',
                hover_name='clinic_name',
                text='clinic_name',
                size_max=50,
                zoom=5,
                title="Malaria Cases by Location",
                color_continuous_scale='Reds',
                labels={'malaria_cases': 'Total Malaria Cases'}
            )

            fig.update_layout(mapbox_style="open-street-map")
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("""
            <div class="heatmap-legend">
                <div><span class="legend-color" style="background:#ffcdd2;"></span> Low (1-20 cases)</div>
                <div><span class="legend-color" style="background:#ef9a9a;"></span> Medium (21-50 cases)</div>
                <div><span class="legend-color" style="background:#e57373;"></span> High (51-100 cases)</div>
                <div><span class="legend-color" style="background:#ef5350;"></span> Critical (100+ cases)</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # PREDICTIVE ANALYTICS PAGE
    # ========================================================

    elif page == "🔮 Predictive":
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("🔮 Predictive Analytics - Disease Forecasting")

        if df.empty or len(df) < 7:
            st.info("Need at least 7 days of data for predictions. Keep adding reports!")
        else:
            predictions, confidence, trend = predict_future_trends(df)

            if predictions is not None:
                st.markdown(f"""
                <div class="success-card">
                    <strong>📊 Prediction Confidence: {confidence:.1%}</strong><br>
                    Trend direction: {'Increasing 📈' if trend > 0 else 'Decreasing 📉'}
                </div>
                """, unsafe_allow_html=True)

                future_dates = [(datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(1, 8)]

                pred_df = pd.DataFrame({
                    'date': future_dates,
                    'predicted_malaria': predictions
                })

                fig = px.line(pred_df, x='date', y='predicted_malaria',
                              title="7-Day Malaria Forecast",
                              labels={'date': 'Date', 'predicted_malaria': 'Predicted Cases'})
                fig.update_traces(line=dict(color='#f5576c', width=3))
                fig.add_hline(y=get_alert_thresholds().get('malaria', 50),
                              line_dash="dash", line_color="red",
                              annotation_text="Alert Threshold")
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)

                st.subheader("📋 Daily Predictions")
                for i, (date, pred) in enumerate(zip(future_dates, predictions)):
                    alert_icon = "🚨" if pred > get_alert_thresholds().get('malaria', 50) else "✅"
                    st.markdown(f"**{date}:** {alert_icon} {pred:.0f} predicted malaria cases")

                if predictions.max() > get_alert_thresholds().get('malaria', 50):
                    st.warning("⚠️ High malaria cases predicted in the coming days. Consider preventive measures.")
                else:
                    st.success("✅ Predictions show normal malaria levels. Continue monitoring.")
            else:
                st.error("Could not generate predictions. Need more data.")

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # ANOMALY DETECTION PAGE
    # ========================================================

    elif page == "⚠️ Anomaly Detection":
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("⚠️ Anomaly Detection - Unusual Pattern Identification")

        if df.empty or len(df) < 10:
            st.info("Need at least 10 reports for anomaly detection. Add more data!")
        else:
            anomalies = df[df['is_anomaly'] == 1]

            st.markdown(f"""
            <div class="metric-card" style="margin-bottom: 1rem;">
                <div class="metric-value">{len(anomalies)}</div>
                <div class="metric-label">Anomalies Detected</div>
            </div>
            """, unsafe_allow_html=True)

            if not anomalies.empty:
                st.subheader("🚨 Detected Anomalies")
                for _, row in anomalies.iterrows():
                    st.markdown(f"""
                    <div style="background: rgba(255,68,68,0.2); border-radius: 15px; padding: 1rem; margin: 0.5rem 0;
                                border-left: 4px solid #ff4444;">
                        <strong>⚠️ {row['clinic_name']} - {row['date']}</strong><br>
                        📊 Unusual pattern detected:<br>
                        • Malaria: {row['malaria_cases']} cases<br>
                        • TB: {row['tb_cases']} cases<br>
                        • Maternal: {row['maternal_visits']} visits
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("✅ No anomalies detected. All patterns appear normal.")

            st.subheader("📊 Anomaly Visualization")
            fig = px.scatter(df, x='date', y='malaria_cases', color='is_anomaly',
                             title="Anomaly Detection Results",
                             labels={'date': 'Date', 'malaria_cases': 'Malaria Cases', 'is_anomaly': 'Is Anomaly'},
                             color_discrete_map={0: '#4facfe', 1: '#f5576c'})
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # ANNOUNCEMENTS PAGE (Admin only)
    # ========================================================

    elif page == "📢 Announcements" and user['role'] == 'admin':
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("📢 Announcements Board")

        with st.form("announcement_form"):
            st.markdown("### Create New Announcement")
            announcement_text = st.text_area("Announcement Message",
                                             placeholder="Enter your announcement here...")
            if st.form_submit_button("📢 Post Announcement"):
                if announcement_text:
                    save_announcement(announcement_text, user['username'])
                    st.success("Announcement posted!")
                    st.rerun()
                else:
                    st.error("Please enter a message")

        st.markdown("### Recent Announcements")
        all_announcements = get_announcements()

        if not all_announcements:
            st.info("No announcements yet")
        else:
            for ann in all_announcements:
                st.markdown(f"""
                <div class="announcement">
                    <strong>📢 {ann['message']}</strong><br>
                    <small>Posted by {ann['created_by']} on {ann['timestamp']}</small>
                </div>
                """, unsafe_allow_html=True)

                if st.button(f"🗑️ Delete", key=f"del_ann_{ann['id']}"):
                    delete_announcement(ann['id'])
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # USER MANAGEMENT PAGE (Admin only)
    # ========================================================

    elif page == "👥 User Management" and user['role'] == 'admin':
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("👥 User Management")

        users = get_all_users()

        if users:
            st.markdown("### System Users")
            user_df = pd.DataFrame(users, columns=['ID', 'Username', 'Clinic', 'Role', 'Created'])
            st.dataframe(user_df, use_container_width=True)

            st.markdown("---")
            st.markdown("### Manage Users")

            for u in users:
                col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                with col1:
                    st.write(f"**{u[1]}**")
                with col2:
                    st.write(u[2])
                with col3:
                    new_role = st.selectbox("Role", ["staff", "admin", "manager"],
                                            index=["staff", "admin", "manager"].index(u[3]),
                                            key=f"role_{u[0]}")
                    if new_role != u[3]:
                        update_user_role(u[0], new_role)
                        st.success(f"Updated {u[1]}'s role")
                        st.rerun()
                with col4:
                    if u[1] != 'admin':
                        if st.button(f"🗑️", key=f"del_user_{u[0]}"):
                            delete_user(u[0])
                            st.success(f"User {u[1]} deleted")
                            st.rerun()
        else:
            st.info("No users found")

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # SETTINGS PAGE (Admin only)
    # ========================================================

    elif page == "⚙️ Settings" and user['role'] == 'admin':
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("⚙️ System Settings")

        st.markdown("### Alert Thresholds")

        thresholds = get_alert_thresholds()

        col1, col2 = st.columns(2)

        with col1:
            new_malaria = st.number_input("🦟 Malaria Alert Threshold",
                                          min_value=1, max_value=500,
                                          value=thresholds.get('malaria', 50))
            if st.button("Save Malaria Threshold", use_container_width=True):
                update_alert_threshold('malaria', new_malaria)
                st.success(f"✅ Malaria threshold set to {new_malaria}")
                st.rerun()

        with col2:
            new_tb = st.number_input("💊 TB Alert Threshold",
                                     min_value=1, max_value=200,
                                     value=thresholds.get('tb', 20))
            if st.button("Save TB Threshold", use_container_width=True):
                update_alert_threshold('tb', new_tb)
                st.success(f"✅ TB threshold set to {new_tb}")
                st.rerun()

        st.markdown("---")
        st.markdown("### System Information")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Reports", len(df))
        with col2:
            st.metric("Active Alerts", len(df[df['alert_triggered'] == 1]) if not df.empty else 0)
        with col3:
            st.metric("Available Backups", len(list_backups()))

        if st.button("📀 Create Backup", use_container_width=True):
            backup_file = backup_database()
            st.success(f"Backup created successfully!")

        st.markdown('</div>', unsafe_allow_html=True)

    # ========================================================
    # AUDIT LOG PAGE (Admin only)
    # ========================================================

    elif page == "📜 Audit Log" and user['role'] == 'admin':
        st.markdown('<div class="modern-card fade-in">', unsafe_allow_html=True)
        st.subheader("📜 Audit Log")

        days = st.slider("Days to look back", 1, 90, 30)
        logs = get_audit_logs(days)

        if logs:
            df_logs = pd.DataFrame(logs)
            st.dataframe(df_logs, use_container_width=True)

            csv = df_logs.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Download Audit Log", csv, f"audit_log_{datetime.now().strftime('%Y%m%d')}.csv")
        else:
            st.info("No audit logs found")

        st.markdown('</div>', unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div class="footer">
        <p>🏥 Rural Health Data System | Empowering Rural Healthcare</p>
        <p style="font-size: 0.7rem;">© 2026 | Multi-Language Support | Offline-First | AI-Powered Analytics</p>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# RUN THE APP
# ============================================================

setup_database()

st.set_page_config(
    page_title="Rural Health Data System",
    page_icon=r"D:\Projects\rural-health-data-system\ChatGPT Image Apr 15, 2026, 11_13_44 AM.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

if 'user' not in st.session_state:
    show_login()
else:
    logged_in_app()