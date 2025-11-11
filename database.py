"""
Database module for storing student data and scheduling results using SQLite.
"""

import sqlite3
import json
from typing import List, Optional
from student import Student
from datetime import datetime


class Database:
    """Handles all database operations for the scheduling system."""
    
    def __init__(self, db_name: str = "scheduling.db"):
        """
        Initialize database connection.
        
        Args:
            db_name: Name of the SQLite database file
        """
        self.db_name = db_name
        self.conn = None
        self._connect()
        self._create_tables()
    
    def _connect(self):
        """Create database connection."""
        self.conn = sqlite3.connect(self.db_name)
        self.conn.row_factory = sqlite3.Row  # Access columns by name
    
    def _create_tables(self):
        """Create necessary tables if they don't exist."""
        cursor = self.conn.cursor()
        
        # Students table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                cgpa REAL NOT NULL,
                aptitude_score INTEGER NOT NULL,
                project_score REAL NOT NULL,
                arrival_time INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Scheduling results table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scheduling_results (
                result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                algorithm_name TEXT NOT NULL,
                student_id INTEGER NOT NULL,
                start_time INTEGER NOT NULL,
                completion_time INTEGER NOT NULL,
                turnaround_time INTEGER NOT NULL,
                waiting_time INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        """)
        
        # Gantt chart data table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS gantt_charts (
                gantt_id INTEGER PRIMARY KEY AUTOINCREMENT,
                result_id INTEGER NOT NULL,
                start_time INTEGER NOT NULL,
                end_time INTEGER NOT NULL,
                student_name TEXT NOT NULL,
                FOREIGN KEY (result_id) REFERENCES scheduling_results (result_id)
            )
        """)
        
        # Algorithm runs table (to track each complete algorithm execution)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS algorithm_runs (
                run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                algorithm_name TEXT NOT NULL,
                time_quantum INTEGER,
                avg_turnaround_time REAL,
                avg_waiting_time REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        self.conn.commit()
    
    def add_student(self, student: Student) -> int:
        """
        Add a student to the database.
        
        Args:
            student: Student object to add
            
        Returns:
            The student_id assigned by the database
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO students (name, cgpa, aptitude_score, project_score, arrival_time)
            VALUES (?, ?, ?, ?, ?)
        """, (student.name, student.cgpa, student.aptitude_score, 
              student.project_score, student.arrival_time))
        self.conn.commit()
        return cursor.lastrowid
    
    def add_students(self, students: List[Student]) -> List[int]:
        """
        Add multiple students to the database.
        
        Args:
            students: List of Student objects
            
        Returns:
            List of student_ids assigned by the database
        """
        student_ids = []
        for student in students:
            student_id = self.add_student(student)
            student_ids.append(student_id)
        return student_ids
    
    def get_student(self, student_id: int) -> Optional[Student]:
        """
        Get a student by ID.
        
        Args:
            student_id: The student ID
            
        Returns:
            Student object or None if not found
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
        row = cursor.fetchone()
        
        if row:
            return Student(
                name=row['name'],
                cgpa=row['cgpa'],
                aptitude_score=row['aptitude_score'],
                project_score=row['project_score'],
                arrival_time=row['arrival_time'],
                student_id=row['student_id']
            )
        return None
    
    def get_all_students(self) -> List[Student]:
        """
        Get all students from the database.
        
        Returns:
            List of Student objects
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM students ORDER BY student_id")
        rows = cursor.fetchall()
        
        students = []
        for row in rows:
            students.append(Student(
                name=row['name'],
                cgpa=row['cgpa'],
                aptitude_score=row['aptitude_score'],
                project_score=row['project_score'],
                arrival_time=row['arrival_time'],
                student_id=row['student_id']
            ))
        return students
    
    def save_scheduling_result(self, algorithm_name: str, students: List[Student], 
                               gantt_chart: List[tuple], time_quantum: Optional[int] = None) -> int:
        """
        Save scheduling results to the database.
        
        Args:
            algorithm_name: Name of the algorithm used
            students: List of scheduled Student objects with calculated times
            gantt_chart: List of (start_time, end_time, student_name) tuples
            time_quantum: Time quantum used (for Round Robin)
            
        Returns:
            The run_id of this algorithm execution
        """
        cursor = self.conn.cursor()
        
        # Calculate averages
        if students:
            avg_turnaround = sum(s.turnaround_time for s in students) / len(students)
            avg_waiting = sum(s.waiting_time for s in students) / len(students)
        else:
            avg_turnaround = 0
            avg_waiting = 0
        
        # Insert algorithm run
        cursor.execute("""
            INSERT INTO algorithm_runs (algorithm_name, time_quantum, avg_turnaround_time, avg_waiting_time)
            VALUES (?, ?, ?, ?)
        """, (algorithm_name, time_quantum, avg_turnaround, avg_waiting))
        run_id = cursor.lastrowid
        
        # Insert scheduling results for each student
        for student in students:
            cursor.execute("""
                INSERT INTO scheduling_results 
                (algorithm_name, student_id, start_time, completion_time, turnaround_time, waiting_time)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (algorithm_name, student.student_id, student.start_time, 
                  student.completion_time, student.turnaround_time, student.waiting_time))
            result_id = cursor.lastrowid
            
            # Insert gantt chart entries for this student
            for start, end, name in gantt_chart:
                if name == student.name:
                    cursor.execute("""
                        INSERT INTO gantt_charts (result_id, start_time, end_time, student_name)
                        VALUES (?, ?, ?, ?)
                    """, (result_id, start, end, name))
        
        self.conn.commit()
        return run_id
    
    def get_recent_runs(self, algorithm_name: Optional[str] = None, limit: int = 10):
        """
        Get recent algorithm runs.
        
        Args:
            algorithm_name: Filter by algorithm name (optional)
            limit: Maximum number of results to return
            
        Returns:
            List of run records
        """
        cursor = self.conn.cursor()
        if algorithm_name:
            cursor.execute("""
                SELECT * FROM algorithm_runs 
                WHERE algorithm_name = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (algorithm_name, limit))
        else:
            cursor.execute("""
                SELECT * FROM algorithm_runs 
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))
        return cursor.fetchall()
    
    def get_results_by_run(self, run_id: int):
        """
        Get all scheduling results for a specific run.
        
        Args:
            run_id: The algorithm run ID
            
        Returns:
            List of result records
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT sr.*, s.name, s.cgpa, s.aptitude_score, s.project_score
            FROM scheduling_results sr
            JOIN students s ON sr.student_id = s.student_id
            WHERE sr.result_id IN (
                SELECT result_id FROM scheduling_results 
                WHERE algorithm_name = (
                    SELECT algorithm_name FROM algorithm_runs WHERE run_id = ?
                )
            )
            ORDER BY sr.start_time
        """, (run_id,))
        return cursor.fetchall()
    
    def delete_student(self, student_id: int):
        """Delete a student and all associated results."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
        self.conn.commit()
    
    def clear_all_data(self):
        """Clear all data from the database (use with caution!)."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM gantt_charts")
        cursor.execute("DELETE FROM scheduling_results")
        cursor.execute("DELETE FROM algorithm_runs")
        cursor.execute("DELETE FROM students")
        self.conn.commit()
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

