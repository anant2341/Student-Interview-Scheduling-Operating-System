"""
Main file to run and test the scheduling algorithms.
"""

from student import Student
from scheduling_algorithms import SchedulingAlgorithms
from database import Database

def print_results(algorithm_name, students, gantt_chart):
    """Print the results of a scheduling algorithm."""
    print(f"\n{'='*60}")
    print(f"{algorithm_name} Scheduling Results")
    print(f"{'='*60}")
    
    print(f"\n{'Student Name':<15} {'Start':<8} {'Completion':<12} {'Turnaround':<12} {'Waiting':<10}")
    print("-" * 60)
    
    total_turnaround = 0
    total_waiting = 0
    
    for student in students:
        print(f"{student.name:<15} {student.start_time:<8} {student.completion_time:<12} "
              f"{student.turnaround_time:<12} {student.waiting_time:<10}")
        total_turnaround += student.turnaround_time
        total_waiting += student.waiting_time
    
    avg_turnaround = total_turnaround / len(students) if students else 0
    avg_waiting = total_waiting / len(students) if students else 0
    
    print("-" * 60)
    print(f"Average Turnaround Time: {avg_turnaround:.2f}")
    print(f"Average Waiting Time: {avg_waiting:.2f}")
    
    print(f"\nGantt Chart:")
    for start, end, name in gantt_chart:
        print(f"  [{start}-{end}] {name}")

def main():
    """Main function to demonstrate scheduling algorithms."""
    
    # Initialize database
    db = Database("scheduling.db")
    
    # Option 1: Create new students and save to database
    # Option 2: Load existing students from database (uncomment to use)
    # students = db.get_all_students()
    # if not students:
    #     print("No students found in database. Creating sample students...")
    
    # Create sample students
    students = [
        Student("Priya", 8.5, 5, 85.0, arrival_time=0),
        Student("Rahul", 7.8, 3, 80.0, arrival_time=1),
        Student("Arjun", 9.0, 4, 90.0, arrival_time=2),
        Student("Kavya", 8.2, 6, 88.0, arrival_time=3),
        Student("Sneha", 7.5, 2, 75.0, arrival_time=4),
    ]
    
    # Save students to database and get their IDs
    print("Saving students to database...")
    student_ids = db.add_students(students)
    for student, student_id in zip(students, student_ids):
        student.student_id = student_id
    print(f"Saved {len(students)} students to database.\n")
    
    print("Student Interview Scheduling System")
    print("=" * 60)
    print("\nInitial Students:")
    for student in students:
        print(f"  {student.name}: CGPA={student.cgpa}, Aptitude={student.aptitude_score}, "
              f"Project={student.project_score}, Arrival={student.arrival_time}")
    
    # Test FCFS
    fcfs_students, fcfs_gantt = SchedulingAlgorithms.fcfs(students)
    print_results("FCFS (First Come First Served)", fcfs_students, fcfs_gantt)
    db.save_scheduling_result("FCFS", fcfs_students, fcfs_gantt)
    print("\n[OK] Results saved to database")
    
    # Test SJF
    sjf_students, sjf_gantt = SchedulingAlgorithms.sjf(students)
    print_results("SJF (Shortest Job First)", sjf_students, sjf_gantt)
    db.save_scheduling_result("SJF", sjf_students, sjf_gantt)
    print("\n[OK] Results saved to database")
    
    # Test Priority
    priority_students, priority_gantt = SchedulingAlgorithms.priority(students)
    print_results("Priority", priority_students, priority_gantt)
    db.save_scheduling_result("Priority", priority_students, priority_gantt)
    print("\n[OK] Results saved to database")
    
    # Test Round Robin
    rr_students, rr_gantt = SchedulingAlgorithms.round_robin(students, time_quantum=2)
    print_results("Round Robin (Time Quantum=2)", rr_students, rr_gantt)
    db.save_scheduling_result("Round Robin", rr_students, rr_gantt, time_quantum=2)
    print("\n[OK] Results saved to database")
    
    # Display recent runs from database
    print("\n" + "=" * 60)
    print("Recent Algorithm Runs (from database):")
    print("=" * 60)
    recent_runs = db.get_recent_runs(limit=10)
    if recent_runs:
        print(f"\n{'Run ID':<8} {'Algorithm':<15} {'Time Quantum':<15} {'Avg Turnaround':<15} {'Avg Waiting':<15} {'Created At':<20}")
        print("-" * 100)
        for run in recent_runs:
            tq = str(run['time_quantum']) if run['time_quantum'] else "N/A"
            print(f"{run['run_id']:<8} {run['algorithm_name']:<15} {tq:<15} "
                  f"{run['avg_turnaround_time']:<15.2f} {run['avg_waiting_time']:<15.2f} "
                  f"{run['created_at']:<20}")
    else:
        print("No runs found in database.")
    
    # Close database connection
    db.close()
    print("\n[OK] Database connection closed")

if __name__ == "__main__":
    main()

