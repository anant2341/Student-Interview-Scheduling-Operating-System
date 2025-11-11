"""
Example script showing how to query data from the SQLite database.
"""

from database import Database

def main():
    """Demonstrate database querying."""
    db = Database("scheduling.db")
    
    print("=" * 60)
    print("Database Query Examples")
    print("=" * 60)
    
    # Get all students
    print("\n1. All Students in Database:")
    print("-" * 60)
    students = db.get_all_students()
    if students:
        print(f"{'ID':<5} {'Name':<15} {'CGPA':<8} {'Aptitude':<10} {'Project':<10} {'Arrival':<10}")
        print("-" * 60)
        for student in students:
            print(f"{student.student_id:<5} {student.name:<15} {student.cgpa:<8} "
                  f"{student.aptitude_score:<10} {student.project_score:<10} {student.arrival_time:<10}")
    else:
        print("No students found.")
    
    # Get recent runs
    print("\n2. Recent Algorithm Runs:")
    print("-" * 60)
    runs = db.get_recent_runs(limit=5)
    if runs:
        print(f"{'Run ID':<8} {'Algorithm':<15} {'Avg Turnaround':<15} {'Avg Waiting':<15}")
        print("-" * 60)
        for run in runs:
            print(f"{run['run_id']:<8} {run['algorithm_name']:<15} "
                  f"{run['avg_turnaround_time']:<15.2f} {run['avg_waiting_time']:<15.2f}")
    else:
        print("No runs found.")
    
    # Get results for a specific algorithm
    print("\n3. FCFS Algorithm Results (Most Recent):")
    print("-" * 60)
    fcfs_runs = db.get_recent_runs(algorithm_name="FCFS", limit=1)
    if fcfs_runs:
        run_id = fcfs_runs[0]['run_id']
        results = db.get_results_by_run(run_id)
        if results:
            print(f"{'Student':<15} {'Start':<8} {'Completion':<12} {'Turnaround':<12} {'Waiting':<10}")
            print("-" * 60)
            for result in results:
                print(f"{result['name']:<15} {result['start_time']:<8} "
                      f"{result['completion_time']:<12} {result['turnaround_time']:<12} "
                      f"{result['waiting_time']:<10}")
    
    db.close()
    print("\n[OK] Database query completed")

if __name__ == "__main__":
    main()

