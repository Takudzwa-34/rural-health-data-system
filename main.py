# rural_health_data_system.py
# Layers 1 & 2: CSV Storage + SQLite Database
# Author: [Your Name]
# Date: April 2026

import csv
import os
import sqlite3
from datetime import datetime

# ============================================================
# DATABASE SETUP (Layer 2)
# ============================================================

DB_FILE = "health_data.db"


def setup_database():
    """Create SQLite database and table if they don't exist"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clinic_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            clinic_name TEXT NOT NULL,
            malaria_cases INTEGER NOT NULL,
            tb_cases INTEGER NOT NULL,
            maternal_visits INTEGER NOT NULL,
            under5_vaccinations INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    print("✓ Database ready: health_data.db")


# ============================================================
# CSV SETUP (Layer 1)
# ============================================================

CSV_FILE = "clinic_reports.csv"


def setup_csv():
    """Create CSV file with headers if it doesn't exist"""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Date', 'Clinic Name', 'Malaria Cases', 'TB Cases',
                             'Maternal Visits', 'Under-5 Vaccinations'])
        print("✓ CSV file ready: clinic_reports.csv")
    else:
        print("✓ CSV file found: clinic_reports.csv")


# ============================================================
# VALIDATION FUNCTIONS (Layer 1)
# ============================================================

def validate_positive(value, field_name):
    """Ensure a number is not negative"""
    if value < 0:
        raise ValueError(f"❌ {field_name} cannot be negative. You entered: {value}")
    return True


def validate_reasonable_range(value, field_name, max_reasonable):
    """Warn if number seems unusually high"""
    if value > max_reasonable:
        response = input(f"⚠️ WARNING: {field_name} is {value}. This is very high. Still save? (y/n): ")
        if response.lower() != 'y':
            raise ValueError(f"❌ {field_name} cancelled by user")
    return True


def validate_clinic_name(name):
    """Ensure clinic name is provided"""
    if not name or name.strip() == "":
        raise ValueError("❌ Clinic name cannot be empty")
    return name.strip().title()


# ============================================================
# SAVE FUNCTIONS (CSV + Database together)
# ============================================================

def save_to_csv(date, clinic, malaria, tb, maternal, vaccinations):
    """Save report to CSV file"""
    with open(CSV_FILE, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([date, clinic, malaria, tb, maternal, vaccinations])
    print("   ✓ Saved to CSV")


def save_to_database(date, clinic, malaria, tb, maternal, vaccinations):
    """Save report to SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO clinic_reports (date, clinic_name, malaria_cases, tb_cases, 
                                   maternal_visits, under5_vaccinations)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (date, clinic, malaria, tb, maternal, vaccinations))

    conn.commit()
    conn.close()
    print("   ✓ Saved to Database")


def add_report():
    """Collect, validate, and save a clinic report to BOTH CSV and Database"""
    print("\n" + "=" * 50)
    print("📋 NEW CLINIC REPORT")
    print("=" * 50)

    # Get clinic name
    while True:
        try:
            clinic = input("Clinic name: ")
            clinic = validate_clinic_name(clinic)
            break
        except ValueError as e:
            print(e)

    # Get malaria cases
    while True:
        try:
            malaria = int(input("Malaria cases: "))
            validate_positive(malaria, "Malaria cases")
            validate_reasonable_range(malaria, "Malaria cases", 200)
            break
        except ValueError as e:
            print(e)
        except KeyboardInterrupt:
            print("\n❌ Operation cancelled")
            return

    # Get TB cases
    while True:
        try:
            tb = int(input("TB cases: "))
            validate_positive(tb, "TB cases")
            validate_reasonable_range(tb, "TB cases", 50)
            break
        except ValueError as e:
            print(e)

    # Get maternal visits
    while True:
        try:
            maternal = int(input("Maternal visits (pregnant women): "))
            validate_positive(maternal, "Maternal visits")
            validate_reasonable_range(maternal, "Maternal visits", 100)
            break
        except ValueError as e:
            print(e)

    # Get under-5 vaccinations
    while True:
        try:
            vaccinations = int(input("Under-5 vaccinations: "))
            validate_positive(vaccinations, "Under-5 vaccinations")
            validate_reasonable_range(vaccinations, "Under-5 vaccinations", 150)
            break
        except ValueError as e:
            print(e)

    # Get current date
    today = datetime.now().strftime("%Y-%m-%d")

    # Save to BOTH storage systems
    print("\n📀 Saving report...")
    save_to_csv(today, clinic, malaria, tb, maternal, vaccinations)
    save_to_database(today, clinic, malaria, tb, maternal, vaccinations)

    print("\n" + "=" * 50)
    print("✅ REPORT SAVED SUCCESSFULLY!")
    print(f"   Clinic: {clinic}")
    print(f"   Date: {today}")
    print(f"   Malaria: {malaria} cases")
    print(f"   TB: {tb} cases")
    print(f"   Maternal visits: {maternal}")
    print(f"   Under-5 vaccinations: {vaccinations}")
    print("=" * 50)


# ============================================================
# VIEW FUNCTIONS (Using Database - Layer 2)
# ============================================================

def view_summary():
    """Show summary statistics from DATABASE (faster & better)"""
    print("\n" + "=" * 50)
    print("📊 SUMMARY REPORT (from Database)")
    print("=" * 50)

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Check if any data exists
    cursor.execute("SELECT COUNT(*) FROM clinic_reports")
    count = cursor.fetchone()[0]

    if count == 0:
        print("📭 No reports yet. Use option 1 to add a report.")
        conn.close()
        return

    # Get totals
    cursor.execute('''
        SELECT 
            SUM(malaria_cases) as total_malaria,
            SUM(tb_cases) as total_tb,
            SUM(maternal_visits) as total_maternal,
            SUM(under5_vaccinations) as total_vaccinations,
            COUNT(*) as total_reports,
            COUNT(DISTINCT clinic_name) as total_clinics,
            AVG(malaria_cases) as avg_malaria
        FROM clinic_reports
    ''')

    stats = cursor.fetchone()

    # Get clinic with most malaria cases
    cursor.execute('''
        SELECT clinic_name, SUM(malaria_cases) as total
        FROM clinic_reports
        GROUP BY clinic_name
        ORDER BY total DESC
        LIMIT 1
    ''')
    top_clinic = cursor.fetchone()

    # Get monthly trend (last 30 days)
    cursor.execute('''
        SELECT date, SUM(malaria_cases) as malaria
        FROM clinic_reports
        WHERE date >= date('now', '-30 days')
        GROUP BY date
        ORDER BY date DESC
        LIMIT 7
    ''')
    recent_trend = cursor.fetchall()

    print(f"📅 Total reports submitted: {stats[4]}")
    print(f"🏥 Clinics reporting: {stats[5]}")
    print("-" * 50)
    print(f"🦟 Total malaria cases: {stats[0]}")
    print(f"💊 Total TB cases: {stats[1]}")
    print(f"🤰 Total maternal visits: {stats[2]}")
    print(f"💉 Total under-5 vaccinations: {stats[3]}")
    print("-" * 50)
    print(f"📈 Average malaria per report: {stats[6]:.1f}")

    if top_clinic:
        print(f"⚠️  Highest malaria: {top_clinic[1]} cases at {top_clinic[0]}")

    # Show recent trend
    if recent_trend:
        print("\n📊 Recent Malaria Trend (last 7 days):")
        for row in recent_trend[:5]:
            print(f"   {row[0]}: {row[1]} cases")

    conn.close()
    print("=" * 50)


def show_recent_reports():
    """Display the 10 most recent reports from DATABASE"""
    print("\n" + "=" * 65)
    print("📋 RECENT REPORTS (Last 10 - from Database)")
    print("=" * 65)

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT date, clinic_name, malaria_cases, tb_cases, maternal_visits, under5_vaccinations
        FROM clinic_reports
        ORDER BY date DESC, id DESC
        LIMIT 10
    ''')

    rows = cursor.fetchall()

    if not rows:
        print("📭 No reports yet.")
        conn.close()
        return

    # Print header
    print(f"{'Date':<12} {'Clinic':<22} {'Mal':<6} {'TB':<6} {'Mat':<6} {'Vacc':<6}")
    print("-" * 65)

    # Print rows
    for row in rows:
        print(f"{row[0]:<12} {row[1]:<22} {row[2]:<6} {row[3]:<6} {row[4]:<6} {row[5]:<6}")

    conn.close()
    print("=" * 65)


def search_by_clinic():
    """NEW: Search for reports from a specific clinic"""
    print("\n" + "=" * 50)
    print("🔍 SEARCH REPORTS BY CLINIC")
    print("=" * 50)

    clinic_name = input("Enter clinic name to search: ").strip().title()

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT date, malaria_cases, tb_cases, maternal_visits, under5_vaccinations
        FROM clinic_reports
        WHERE clinic_name LIKE ?
        ORDER BY date DESC
    ''', (f'%{clinic_name}%',))

    rows = cursor.fetchall()

    if not rows:
        print(f"❌ No reports found for clinic containing '{clinic_name}'")
    else:
        print(f"\n📋 Found {len(rows)} report(s) for {clinic_name}:")
        print("-" * 55)
        print(f"{'Date':<12} {'Malaria':<8} {'TB':<8} {'Maternal':<10} {'Vaccinations':<12}")
        print("-" * 55)

        total_malaria = 0
        for row in rows:
            print(f"{row[0]:<12} {row[1]:<8} {row[2]:<8} {row[3]:<10} {row[4]:<12}")
            total_malaria += row[1]

        print("-" * 55)
        print(f"Total malaria cases for {clinic_name}: {total_malaria}")

    conn.close()
    print("=" * 50)


def export_to_csv_from_database():
    """NEW: Export database data to CSV (backup/export feature)"""
    print("\n" + "=" * 50)
    print("📤 EXPORT DATABASE TO CSV")
    print("=" * 50)

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT date, clinic_name, malaria_cases, tb_cases, maternal_visits, under5_vaccinations
        FROM clinic_reports
        ORDER BY date DESC
    ''')

    rows = cursor.fetchall()

    if not rows:
        print("❌ No data in database to export.")
        conn.close()
        return

    export_file = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    with open(export_file, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Date', 'Clinic Name', 'Malaria Cases', 'TB Cases',
                         'Maternal Visits', 'Under-5 Vaccinations'])
        writer.writerows(rows)

    print(f"✅ Exported {len(rows)} records to: {export_file}")
    conn.close()


# ============================================================
# CSV VIEW FUNCTION (Layer 1 - backup)
# ============================================================

def view_csv_direct():
    """Direct view of CSV file (as backup)"""
    print("\n" + "=" * 50)
    print("📄 RAW CSV DATA (Direct file view)")
    print("=" * 50)

    if not os.path.exists(CSV_FILE):
        print("❌ CSV file not found.")
        return

    with open(CSV_FILE, 'r') as file:
        reader = csv.reader(file)
        rows = list(reader)

    if len(rows) <= 1:
        print("📭 No data in CSV file.")
        return

    for row in rows[:11]:  # Show first 11 rows (including header)
        print(" | ".join(row))

    if len(rows) > 11:
        print(f"... and {len(rows) - 11} more rows")
    print("=" * 50)


# ============================================================
# MAIN MENU
# ============================================================

def main():
    """Main program loop with combined features"""
    # Setup both storage systems
    setup_database()
    setup_csv()

    while True:
        print("\n" + "=" * 50)
        print("🏥 RURAL HEALTH DATA SYSTEM 🇿🇼")
        print("   (CSV + SQLite Database)")
        print("=" * 50)
        print("1. 📝 Add New Clinic Report")
        print("2. 📊 View Summary Statistics (Database)")
        print("3. 📋 View Recent Reports (Database)")
        print("4. 🔍 Search Reports by Clinic")
        print("5. 📄 View Raw CSV Data")
        print("6. 📤 Export Database to CSV")
        print("7. 🚪 Exit")
        print("-" * 50)

        choice = input("Enter your choice (1-7): ")

        if choice == '1':
            add_report()
        elif choice == '2':
            view_summary()
        elif choice == '3':
            show_recent_reports()
        elif choice == '4':
            search_by_clinic()
        elif choice == '5':
            view_csv_direct()
        elif choice == '6':
            export_to_csv_from_database()
        elif choice == '7':
            print("\n👋 Goodbye! Thank you for improving rural health data.")
            print("   Remember: Good data saves lives.")
            print(f"\n📁 Your data is stored in:")
            print(f"   - CSV file: {CSV_FILE}")
            print(f"   - Database: {DB_FILE}")
            break
        else:
            print("❌ Invalid choice. Please enter 1-7.")


# ============================================================
# RUN THE PROGRAM
# ============================================================

if __name__ == "__main__":
    main()