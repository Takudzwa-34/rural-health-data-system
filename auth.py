# auth.py
# User authentication module for Rural Health Data System

import sqlite3
import hashlib
import streamlit as st
from datetime import datetime

DB_FILE = "health_data.db"


def hash_password(password):
    """Hash a password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, password_hash):
    """Verify a password against its hash"""
    return hash_password(password) == password_hash


def create_user(username, password, clinic_name, role='staff'):
    """Create a new user in the database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    try:
        password_hash = hash_password(password)
        cursor.execute('''
            INSERT INTO users (username, password_hash, clinic_name, role)
            VALUES (?, ?, ?, ?)
        ''', (username.lower(), password_hash, clinic_name, role))
        conn.commit()
        return True, "User created successfully!"
    except sqlite3.IntegrityError:
        return False, "Username already exists!"
    finally:
        conn.close()


def authenticate_user(username, password):
    """Check if username and password are correct"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT id, username, password_hash, clinic_name, role
        FROM users
        WHERE username = ?
    ''', (username.lower(),))

    user = cursor.fetchone()
    conn.close()

    if user and verify_password(password, user[2]):
        return {
            'id': user[0],
            'username': user[1],
            'clinic_name': user[3],
            'role': user[4],
            'authenticated': True
        }
    return {'authenticated': False}


def get_user_by_username(username):
    """Get user details by username"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT id, username, clinic_name, role
        FROM users
        WHERE username = ?
    ''', (username.lower(),))

    user = cursor.fetchone()
    conn.close()

    if user:
        return {
            'id': user[0],
            'username': user[1],
            'clinic_name': user[2],
            'role': user[3]
        }
    return None


def get_all_users():
    """Get all users (admin only)"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('SELECT id, username, clinic_name, role, created_at FROM users')
    users = cursor.fetchall()
    conn.close()

    return users


def login_ui():
    """Display login form in Streamlit"""
    st.title("🔐 Login to Rural Health Data System")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

        if submitted:
            user = authenticate_user(username, password)
            if user['authenticated']:
                st.session_state['user'] = user
                st.success(f"✅ Welcome, {user['username']}!")
                st.rerun()
            else:
                st.error("❌ Invalid username or password")

    # Registration option
    st.markdown("---")
    with st.expander("📝 Register New Account"):
        with st.form("register_form"):
            new_username = st.text_input("Choose Username")
            new_password = st.text_input("Choose Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            clinic = st.text_input("Your Clinic Name")
            role = st.selectbox("Role", ["staff", "manager"])

            if st.form_submit_button("Register"):
                if new_password != confirm_password:
                    st.error("❌ Passwords don't match!")
                elif not new_username or not new_password or not clinic:
                    st.error("❌ All fields are required!")
                else:
                    success, message = create_user(new_username, new_password, clinic, role)
                    if success:
                        st.success(message)
                        st.info("Please login with your new credentials")
                    else:
                        st.error(message)


def logout():
    """Log out the current user"""
    if 'user' in st.session_state:
        del st.session_state['user']
    st.rerun()


def require_auth():
    """Decorator-like function to check authentication"""
    if 'user' not in st.session_state:
        login_ui()
        st.stop()
    return st.session_state['user']