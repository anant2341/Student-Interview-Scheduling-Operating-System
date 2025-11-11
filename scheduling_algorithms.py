"""
Scheduling algorithms for student interview scheduling system.
Each algorithm determines the order in which students are interviewed.
"""

from student import Student
from typing import List, Tuple
import copy


class SchedulingAlgorithms:
    """
    Contains implementations of various scheduling algorithms
    adapted for student interview scheduling.
    """
    
    @staticmethod
    def fcfs(students: List[Student]) -> Tuple[List[Student], List[Tuple[int, int, str]]]:
        """
        First Come First Served (FCFS) Scheduling
        
        Students are interviewed in the order they arrive.
        No preemption - once an interview starts, it completes.
        
        Args:
            students: List of Student objects
            
        Returns:
            Tuple of (scheduled_students, gantt_chart_data)
            gantt_chart_data: List of (start_time, end_time, student_name)
        """
        # Sort by arrival time (if arrival times are same, maintain input order)
        sorted_students = sorted(students, key=lambda s: s.arrival_time)
        students_copy = [copy.deepcopy(s) for s in sorted_students]
        
        current_time = 0
        gantt_chart = []
        
        for student in students_copy:
            if current_time < student.arrival_time:
                current_time = student.arrival_time
            
            student.start_time = current_time
            student.completion_time = current_time + student.aptitude_score
            student.calculate_turnaround_time()
            student.calculate_waiting_time()
            
            gantt_chart.append((current_time, student.completion_time, student.name))
            current_time = student.completion_time
        
        return students_copy, gantt_chart
    
    @staticmethod
    def sjf(students: List[Student]) -> Tuple[List[Student], List[Tuple[int, int, str]]]:
        """
        Shortest Job First (SJF) Scheduling - Non-preemptive
        
        Students with shorter aptitude test scores (lower burst time)
        are interviewed first. If aptitude scores are equal, use CGPA
        as tie-breaker, then project score.
        
        Args:
            students: List of Student objects
            
        Returns:
            Tuple of (scheduled_students, gantt_chart_data)
        """
        students_copy = [copy.deepcopy(s) for s in students]
        completed = []
        ready_queue = students_copy.copy()
        current_time = 0
        gantt_chart = []
        
        while ready_queue:
            # Filter students who have arrived
            available = [s for s in ready_queue if s.arrival_time <= current_time]
            
            if not available:
                # No students available, advance time to next arrival
                current_time = min(s.arrival_time for s in ready_queue)
                continue
            
            # Sort by aptitude_score (ascending), then CGPA (descending), then project_score (descending)
            available.sort(key=lambda s: (s.aptitude_score, -s.cgpa, -s.project_score))
            
            student = available[0]
            ready_queue.remove(student)
            
            student.start_time = current_time
            student.completion_time = current_time + student.aptitude_score
            student.calculate_turnaround_time()
            student.calculate_waiting_time()
            
            gantt_chart.append((current_time, student.completion_time, student.name))
            current_time = student.completion_time
            completed.append(student)
        
        return completed, gantt_chart
    
    @staticmethod
    def priority(students: List[Student]) -> Tuple[List[Student], List[Tuple[int, int, str]]]:
        """
        Priority Scheduling - Non-preemptive
        
        Students with higher CGPA get higher priority.
        If CGPA is same, use project score as tie-breaker.
        If both are same, use aptitude score (lower is better).
        
        Args:
            students: List of Student objects
            
        Returns:
            Tuple of (scheduled_students, gantt_chart_data)
        """
        students_copy = [copy.deepcopy(s) for s in students]
        completed = []
        ready_queue = students_copy.copy()
        current_time = 0
        gantt_chart = []
        
        while ready_queue:
            # Filter students who have arrived
            available = [s for s in ready_queue if s.arrival_time <= current_time]
            
            if not available:
                # No students available, advance time to next arrival
                current_time = min(s.arrival_time for s in ready_queue)
                continue
            
            # Sort by CGPA (descending), then project_score (descending), then aptitude_score (ascending)
            available.sort(key=lambda s: (-s.cgpa, -s.project_score, s.aptitude_score))
            
            student = available[0]
            ready_queue.remove(student)
            
            student.start_time = current_time
            student.completion_time = current_time + student.aptitude_score
            student.calculate_turnaround_time()
            student.calculate_waiting_time()
            
            gantt_chart.append((current_time, student.completion_time, student.name))
            current_time = student.completion_time
            completed.append(student)
        
        return completed, gantt_chart
    
    @staticmethod
    def round_robin(students: List[Student], time_quantum: int = 2) -> Tuple[List[Student], List[Tuple[int, int, str]]]:
        """
        Round Robin Scheduling
        
        Each student gets interviewed for a fixed time quantum.
        If interview is not complete, student goes to back of queue.
        This continues until all interviews are complete.
        
        Args:
            students: List of Student objects
            time_quantum: Time slice for each interview session (default: 2)
            
        Returns:
            Tuple of (scheduled_students, gantt_chart_data)
        """
        students_copy = [copy.deepcopy(s) for s in students]
        # Track remaining aptitude_score (burst time)
        remaining_time = {s.student_id: s.aptitude_score for s in students_copy}
        
        queue = []
        completed = []
        current_time = 0
        gantt_chart = []
        
        # Sort by arrival time initially
        sorted_students = sorted(students_copy, key=lambda s: s.arrival_time)
        
        # Initialize start times
        for student in students_copy:
            student.start_time = -1
        
        i = 0
        while i < len(sorted_students) or queue:
            # Add students who have arrived to queue
            while i < len(sorted_students) and sorted_students[i].arrival_time <= current_time:
                queue.append(sorted_students[i].student_id)
                i += 1
            
            if not queue:
                if i < len(sorted_students):
                    current_time = sorted_students[i].arrival_time
                continue
            
            # Get next student from queue
            student_id = queue.pop(0)
            student = next(s for s in students_copy if s.student_id == student_id)
            
            # Mark start time if this is first execution
            if student.start_time == -1:
                student.start_time = current_time
            
            # Execute for time quantum or remaining time, whichever is less
            execution_time = min(time_quantum, remaining_time[student_id])
            gantt_chart.append((current_time, current_time + execution_time, student.name))
            
            remaining_time[student_id] -= execution_time
            current_time += execution_time
            
            # Add arrived students to queue
            while i < len(sorted_students) and sorted_students[i].arrival_time <= current_time:
                queue.append(sorted_students[i].student_id)
                i += 1
            
            # If student still has remaining time, add back to queue
            if remaining_time[student_id] > 0:
                queue.append(student_id)
            else:
                # Student interview completed
                student.completion_time = current_time
                student.calculate_turnaround_time()
                student.calculate_waiting_time()
                completed.append(student)
        
        return completed, gantt_chart



