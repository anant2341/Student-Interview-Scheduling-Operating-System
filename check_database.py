"""
Script to check if the SQLite database is connected and accessible.
"""

import sqlite3
import os
from database import Database

def check_database_connection():
    """Check database connection status."""
    db_file = "scheduling.db"
    
    print("=" * 60)
    print("Database Connection Check")
    print("=" * 60)
    
    # Check if database file exists
    print(f"\n1. Database File Check:")
    print(f"   File: {db_file}")
    if os.path.exists(db_file):
        file_size = os.path.getsize(db_file)
        print(f"   Status: EXISTS")
        print(f"   Size: {file_size} bytes")
    else:
        print(f"   Status: NOT FOUND")
        print(f"   The database file will be created on first connection.")
    
    # Try to connect to database
    print(f"\n2. Connection Test:")
    try:
        db = Database(db_file)
        print(f"   Status: CONNECTED")
        print(f"   Connection: Active")
        
        # Test query to verify connection works
        cursor = db.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print(f"\n3. Database Tables:")
        if tables:
            print(f"   Found {len(tables)} table(s):")
            for table in tables:
                print(f"     - {table[0]}")
        else:
            print(f"   No tables found (database is empty)")
        
        # Check table contents
        print(f"\n4. Table Contents:")
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count = cursor.fetchone()[0]
        print(f"   Students: {student_count}")
        
        cursor.execute("SELECT COUNT(*) FROM algorithm_runs")
        runs_count = cursor.fetchone()[0]
        print(f"   Algorithm Runs: {runs_count}")
        
        cursor.execute("SELECT COUNT(*) FROM scheduling_results")
        results_count = cursor.fetchone()[0]
        print(f"   Scheduling Results: {results_count}")
        
        cursor.execute("SELECT COUNT(*) FROM gantt_charts")
        gantt_count = cursor.fetchone()[0]
        print(f"   Gantt Chart Entries: {gantt_count}")
        
        # Test a simple query
        print(f"\n5. Query Test:")
        try:
            cursor.execute("SELECT * FROM students LIMIT 1")
            result = cursor.fetchone()
            if result:
                print(f"   Status: SUCCESS")
                print(f"   Sample query executed successfully")
            else:
                print(f"   Status: SUCCESS (no data)")
        except Exception as e:
            print(f"   Status: ERROR - {e}")
        
        # Close connection
        db.close()
        print(f"\n6. Connection Close:")
        print(f"   Status: CLOSED")
        print(f"   Connection terminated successfully")
        
        print(f"\n" + "=" * 60)
        print("OVERALL STATUS: DATABASE IS CONNECTED AND WORKING")
        print("=" * 60)
        return True
        
    except sqlite3.Error as e:
        print(f"   Status: CONNECTION FAILED")
        print(f"   Error: {e}")
        print(f"\n" + "=" * 60)
        print("OVERALL STATUS: DATABASE CONNECTION FAILED")
        print("=" * 60)
        return False
    except Exception as e:
        print(f"   Status: ERROR")
        print(f"   Error: {e}")
        print(f"\n" + "=" * 60)
        print("OVERALL STATUS: UNEXPECTED ERROR")
        print("=" * 60)
        return False

if __name__ == "__main__":
    check_database_connection()

