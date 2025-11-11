"""
Script to update database to have only 30 students with distinct Indian names.
"""

from database import Database

def update_to_distinct_names():
    """Update database to have 30 distinct Indian names."""
    db = Database("scheduling.db")
    
    # List of 30 distinct Indian names
    distinct_indian_names = [
        'Priya', 'Rahul', 'Arjun', 'Kavya', 'Sneha',
        'Ananya', 'Vikram', 'Meera', 'Rohan', 'Isha',
        'Aditya', 'Pooja', 'Karan', 'Divya', 'Aman',
        'Neha', 'Siddharth', 'Shreya', 'Raj', 'Anjali',
        'Kiran', 'Riya', 'Aryan', 'Sanya', 'Varun',
        'Tara', 'Nikhil', 'Maya', 'Ravi', 'Zara'
    ]
    
    try:
        cursor = db.conn.cursor()
        
        # Get all students
        cursor.execute("SELECT student_id FROM students ORDER BY student_id")
        all_students = cursor.fetchall()
        
        print("Updating database to have 30 distinct students...")
        print("=" * 60)
        
        # Update first 30 students with distinct names
        updated_count = 0
        for i, student in enumerate(all_students[:30]):
            student_id = student['student_id']
            new_name = distinct_indian_names[i]
            
            cursor.execute(
                "UPDATE students SET name = ? WHERE student_id = ?",
                (new_name, student_id)
            )
            print(f"Updated ID {student_id}: -> {new_name}")
            updated_count += 1
        
        # Delete students beyond the first 30
        if len(all_students) > 30:
            student_ids_to_delete = [s['student_id'] for s in all_students[30:]]
            placeholders = ','.join(['?'] * len(student_ids_to_delete))
            
            # Delete from gantt_charts first (foreign key constraint)
            cursor.execute(f"""
                DELETE FROM gantt_charts 
                WHERE result_id IN (
                    SELECT result_id FROM scheduling_results 
                    WHERE student_id IN ({placeholders})
                )
            """, student_ids_to_delete)
            
            # Delete from scheduling_results
            cursor.execute(f"""
                DELETE FROM scheduling_results 
                WHERE student_id IN ({placeholders})
            """, student_ids_to_delete)
            
            # Delete students
            cursor.execute(f"""
                DELETE FROM students 
                WHERE student_id IN ({placeholders})
            """, student_ids_to_delete)
            
            deleted_count = len(student_ids_to_delete)
            print(f"\nDeleted {deleted_count} duplicate students (IDs {student_ids_to_delete[0]} to {student_ids_to_delete[-1]})")
        
        # Update Gantt chart names to match the new distinct names
        print("\nUpdating Gantt chart names...")
        gantt_updated = 0
        
        # Get current student names and their IDs
        cursor.execute("SELECT student_id, name FROM students ORDER BY student_id")
        students = cursor.fetchall()
        name_mapping = {row['student_id']: row['name'] for row in students}
        
        # Update gantt charts based on student_id relationships
        cursor.execute("""
            SELECT DISTINCT gc.gantt_id, gc.student_name, sr.student_id
            FROM gantt_charts gc
            JOIN scheduling_results sr ON gc.result_id = sr.result_id
        """)
        gantt_entries = cursor.fetchall()
        
        for entry in gantt_entries:
            student_id = entry['student_id']
            if student_id in name_mapping:
                correct_name = name_mapping[student_id]
                if entry['student_name'] != correct_name:
                    cursor.execute(
                        "UPDATE gantt_charts SET student_name = ? WHERE gantt_id = ?",
                        (correct_name, entry['gantt_id'])
                    )
                    gantt_updated += 1
        
        db.conn.commit()
        
        print("=" * 60)
        print(f"Successfully updated {updated_count} students with distinct names!")
        print(f"Updated {gantt_updated} Gantt chart entries!")
        
        # Verify the update
        print("\nVerifying updates...")
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        print(f"\nTotal students in database: {total_students}")
        
        cursor.execute("SELECT DISTINCT name FROM students ORDER BY name")
        unique_names = cursor.fetchall()
        
        print(f"\nUnique student names ({len(unique_names)} distinct names):")
        for name_row in unique_names:
            cursor.execute("SELECT COUNT(*) FROM students WHERE name = ?", (name_row['name'],))
            count = cursor.fetchone()[0]
            print(f"  {name_row['name']}: {count} student(s)")
        
        # Show all students
        print("\nAll students in database:")
        cursor.execute("SELECT student_id, name, cgpa, aptitude_score FROM students ORDER BY student_id")
        all_students = cursor.fetchall()
        print(f"{'ID':<5} {'Name':<15} {'CGPA':<8} {'Aptitude':<10}")
        print("-" * 40)
        for student in all_students:
            print(f"{student['student_id']:<5} {student['name']:<15} {student['cgpa']:<8} {student['aptitude_score']:<10}")
        
        db.close()
        print("\n[OK] Database update completed!")
        
    except Exception as e:
        print(f"Error updating names: {str(e)}")
        import traceback
        traceback.print_exc()
        db.conn.rollback()
        db.close()

if __name__ == "__main__":
    update_to_distinct_names()

