"""
Script to update all student names in the database to Indian names.
"""

from database import Database

def update_names_to_indian():
    """Update all student names to Indian names."""
    db = Database("scheduling.db")
    
    # Mapping of old names to Indian names
    name_mapping = {
        'Alice': 'Priya',
        'Bob': 'Rahul',
        'Charlie': 'Arjun',
        'Diana': 'Kavya',
        'Eve': 'Sneha'
    }
    
    try:
        cursor = db.conn.cursor()
        
        # Get all students
        cursor.execute("SELECT student_id, name FROM students")
        students = cursor.fetchall()
        
        updated_count = 0
        
        print("Updating student names to Indian names...")
        print("=" * 60)
        
        for student in students:
            student_id = student['student_id']
            old_name = student['name']
            
            # Check if name needs to be updated
            if old_name in name_mapping:
                new_name = name_mapping[old_name]
                cursor.execute(
                    "UPDATE students SET name = ? WHERE student_id = ?",
                    (new_name, student_id)
                )
                print(f"Updated ID {student_id}: {old_name} -> {new_name}")
                updated_count += 1
        
        # Also update names in gantt_charts table
        print("\nUpdating names in Gantt charts...")
        gantt_updated = 0
        for old_name, new_name in name_mapping.items():
            cursor.execute(
                "UPDATE gantt_charts SET student_name = ? WHERE student_name = ?",
                (new_name, old_name)
            )
            gantt_count = cursor.rowcount
            if gantt_count > 0:
                print(f"Updated {gantt_count} Gantt chart entries: {old_name} -> {new_name}")
                gantt_updated += gantt_count
        
        db.conn.commit()
        
        print("=" * 60)
        print(f"Successfully updated {updated_count} student names!")
        print(f"Successfully updated {gantt_updated} Gantt chart entries!")
        
        # Verify the update
        print("\nVerifying updates...")
        cursor.execute("SELECT DISTINCT name FROM students ORDER BY name")
        unique_names = cursor.fetchall()
        
        print("\nUnique student names in database:")
        for name_row in unique_names:
            cursor.execute("SELECT COUNT(*) FROM students WHERE name = ?", (name_row['name'],))
            count = cursor.fetchone()[0]
            print(f"  {name_row['name']}: {count} students")
        
        db.close()
        print("\n[OK] Database update completed!")
        
    except Exception as e:
        print(f"Error updating names: {str(e)}")
        db.conn.rollback()
        db.close()

if __name__ == "__main__":
    update_names_to_indian()

