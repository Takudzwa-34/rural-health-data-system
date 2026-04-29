# update_database.py
# Run this once to add user and sync tables to your database

import sqlite3

DB_FILE = "health_data.db"


def update_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Create users table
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

    # Create offline_sync table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS offline_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_data TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            synced BOOLEAN DEFAULT 0,
            sync_attempts INTEGER DEFAULT 0
        )
    ''')

    # Add user_id column to clinic_reports (if not exists)
    try:
        cursor.execute('ALTER TABLE clinic_reports ADD COLUMN user_id INTEGER')
    except sqlite3.OperationalError:
        pass  # Column already exists

    # Add synced column to clinic_reports
    try:
        cursor.execute('ALTER TABLE clinic_reports ADD COLUMN synced BOOLEAN DEFAULT 1')
    except sqlite3.OperationalError:
        pass

    # Create default admin user (password: admin123)
    import hashlib
    default_password = hashlib.sha256("admin123".encode()).hexdigest()

    try:
        cursor.execute('''
            INSERT INTO users (username, password_hash, clinic_name, role)
            VALUES (?, ?, ?, ?)
        ''', ('admin', default_password, 'District Office', 'admin'))
        print("✓ Default admin user created (username: admin, password: admin123)")
    except sqlite3.IntegrityError:
        print("✓ Admin user already exists")

    conn.commit()
    conn.close()
    print("✅ Database updated successfully!")


if __name__ == "__main__":
    update_database()