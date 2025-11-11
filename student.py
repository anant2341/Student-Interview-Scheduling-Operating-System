"""
Student class representing a student scheduled for an interview.
Each student is analogous to a process in OS scheduling.
"""

class Student:
    """
    Represents a student with their interview-related attributes.
    
    Attributes:
        name (str): Student's name
        cgpa (float): Cumulative Grade Point Average (higher = higher priority)
        aptitude_score (int): Aptitude test score (acts as CPU burst time)
        project_score (float): Project score (tie-breaker when CGPA is same)
        arrival_time (int): When student arrives (for FCFS, default 0)
        student_id (int): Unique identifier for the student
    """
    
    def __init__(self, name, cgpa, aptitude_score, project_score, arrival_time=0, student_id=0):
        self.name = name
        self.cgpa = float(cgpa)
        self.aptitude_score = int(aptitude_score)  # Burst time equivalent
        self.project_score = float(project_score)
        self.arrival_time = int(arrival_time)
        self.student_id = student_id
        
        # Scheduling metrics (calculated during simulation)
        self.waiting_time = 0
        self.turnaround_time = 0
        self.completion_time = 0
        self.start_time = 0
        
    def __str__(self):
        return f"Student({self.name}, CGPA:{self.cgpa}, Aptitude:{self.aptitude_score}, Project:{self.project_score})"
    
    def __repr__(self):
        return self.__str__()
    
    def calculate_turnaround_time(self):
        """Calculate turnaround time = completion_time - arrival_time"""
        self.turnaround_time = self.completion_time - self.arrival_time
        return self.turnaround_time
    
    def calculate_waiting_time(self):
        """Calculate waiting time = turnaround_time - aptitude_score (burst time)"""
        self.waiting_time = self.turnaround_time - self.aptitude_score
        return self.waiting_time



