"""
Beautiful Desktop GUI Application for Student Interview Scheduling System
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from student import Student
from scheduling_algorithms import SchedulingAlgorithms
from database import Database

# Try to import matplotlib for Gantt chart visualization
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    import numpy as np
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Note: matplotlib not available. Gantt chart visualization will be text-based.")

class SchedulingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Interview Scheduling System")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f0f0f0')
        
        # Color scheme
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#3498db',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'light': '#ecf0f1',
            'dark': '#34495e',
            'accent': '#9b59b6'
        }
        
        # Database connection
        self.db = Database("scheduling.db")
        
        # Student list
        self.students = []
        
        # Setup UI
        self.setup_ui()
    
    def format_arrival_time(self, arrival_minutes):
        """Convert arrival time in minutes to HH:MM AM/PM format starting from 10:00 AM."""
        # Start from 10:00 AM (600 minutes from midnight)
        total_minutes = 600 + arrival_minutes
        hours = (total_minutes // 60) % 24
        minutes = total_minutes % 60
        
        # Convert to 12-hour format
        period = "AM" if hours < 12 else "PM"
        if hours == 0:
            hours = 12
        elif hours > 12:
            hours = hours - 12
        
        return f"{hours}:{minutes:02d} {period}"
        
    def setup_ui(self):
        """Setup the user interface."""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors['light'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_frame = tk.Frame(main_frame, bg=self.colors['primary'], height=80)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="🎓 Student Interview Scheduling System",
            font=('Arial', 24, 'bold'),
            bg=self.colors['primary'],
            fg='white',
            pady=20
        )
        title_label.pack()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Tab 1: Student Entry
        self.student_tab = tk.Frame(notebook, bg=self.colors['light'])
        notebook.add(self.student_tab, text='📝 Student Entry')
        self.setup_student_entry()
        
        # Tab 2: Scheduling
        self.scheduling_tab = tk.Frame(notebook, bg=self.colors['light'])
        notebook.add(self.scheduling_tab, text='⚙️ Scheduling Algorithms')
        self.setup_scheduling_tab()
        
        # Tab 3: Results
        self.results_tab = tk.Frame(notebook, bg=self.colors['light'])
        notebook.add(self.results_tab, text='📊 Results & Analysis')
        self.setup_results_tab()
        
        # Tab 4: Database
        self.database_tab = tk.Frame(notebook, bg=self.colors['light'])
        notebook.add(self.database_tab, text='💾 Database')
        self.setup_database_tab()
        
    def setup_student_entry(self):
        """Setup student entry form."""
        # Left side - Entry form
        left_frame = tk.Frame(self.student_tab, bg=self.colors['light'])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        form_frame = tk.LabelFrame(
            left_frame,
            text="Add New Student",
            font=('Arial', 14, 'bold'),
            bg=self.colors['light'],
            fg=self.colors['primary'],
            padx=20,
            pady=20
        )
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Name field
        tk.Label(form_frame, text="Name:", font=('Arial', 12), bg=self.colors['light']).grid(row=0, column=0, sticky=tk.W, pady=10)
        self.name_entry = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.name_entry.grid(row=0, column=1, pady=10, padx=10)
        
        # CGPA field
        tk.Label(form_frame, text="CGPA:", font=('Arial', 12), bg=self.colors['light']).grid(row=1, column=0, sticky=tk.W, pady=10)
        self.cgpa_entry = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.cgpa_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # Aptitude Score field
        tk.Label(form_frame, text="Aptitude Score:", font=('Arial', 12), bg=self.colors['light']).grid(row=2, column=0, sticky=tk.W, pady=10)
        self.aptitude_entry = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.aptitude_entry.grid(row=2, column=1, pady=10, padx=10)
        
        # Project Score field
        tk.Label(form_frame, text="Project Score:", font=('Arial', 12), bg=self.colors['light']).grid(row=3, column=0, sticky=tk.W, pady=10)
        self.project_entry = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.project_entry.grid(row=3, column=1, pady=10, padx=10)
        
        # Arrival Time field
        tk.Label(form_frame, text="Arrival Time:", font=('Arial', 12), bg=self.colors['light']).grid(row=4, column=0, sticky=tk.W, pady=10)
        self.arrival_entry = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.arrival_entry.insert(0, "0")
        self.arrival_entry.grid(row=4, column=1, pady=10, padx=10)
        
        # Buttons
        button_frame = tk.Frame(form_frame, bg=self.colors['light'])
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        add_btn = tk.Button(
            button_frame,
            text="➕ Add Student",
            font=('Arial', 12, 'bold'),
            bg=self.colors['success'],
            fg='white',
            padx=20,
            pady=10,
            command=self.add_student,
            cursor='hand2'
        )
        add_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = tk.Button(
            button_frame,
            text="🗑️ Clear Form",
            font=('Arial', 12, 'bold'),
            bg=self.colors['warning'],
            fg='white',
            padx=20,
            pady=10,
            command=self.clear_form,
            cursor='hand2'
        )
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        load_db_btn = tk.Button(
            button_frame,
            text="📥 Load from Database",
            font=('Arial', 12, 'bold'),
            bg=self.colors['secondary'],
            fg='white',
            padx=20,
            pady=10,
            command=self.load_from_database,
            cursor='hand2'
        )
        load_db_btn.pack(side=tk.LEFT, padx=5)
        
        # Right side - Student list
        right_frame = tk.Frame(self.student_tab, bg=self.colors['light'])
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        list_frame = tk.LabelFrame(
            right_frame,
            text="Student List",
            font=('Arial', 14, 'bold'),
            bg=self.colors['light'],
            fg=self.colors['primary'],
            padx=10,
            pady=10
        )
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview for student list
        columns = ('ID', 'Name', 'CGPA', 'Aptitude', 'Project', 'Arrival Time')
        self.student_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=100, anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=scrollbar.set)
        
        self.student_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Delete button
        delete_btn = tk.Button(
            list_frame,
            text="🗑️ Delete Selected",
            font=('Arial', 11, 'bold'),
            bg=self.colors['danger'],
            fg='white',
            padx=15,
            pady=8,
            command=self.delete_student,
            cursor='hand2'
        )
        delete_btn.pack(pady=10)
        
    def setup_scheduling_tab(self):
        """Setup scheduling algorithms tab."""
        main_frame = tk.Frame(self.scheduling_tab, bg=self.colors['light'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Algorithm selection
        algo_frame = tk.LabelFrame(
            main_frame,
            text="Select Algorithm",
            font=('Arial', 14, 'bold'),
            bg=self.colors['light'],
            fg=self.colors['primary'],
            padx=20,
            pady=20
        )
        algo_frame.pack(fill=tk.X, pady=10)
        
        self.algorithm_var = tk.StringVar(value="FCFS")
        
        algorithms = [
            ("FCFS (First Come First Served)", "FCFS"),
            ("SJF (Shortest Job First)", "SJF"),
            ("Priority Scheduling", "Priority"),
            ("Round Robin", "Round Robin")
        ]
        
        for i, (text, value) in enumerate(algorithms):
            rb = tk.Radiobutton(
                algo_frame,
                text=text,
                variable=self.algorithm_var,
                value=value,
                font=('Arial', 11),
                bg=self.colors['light'],
                activebackground=self.colors['light'],
                cursor='hand2'
            )
            rb.grid(row=i//2, column=i%2, sticky=tk.W, padx=20, pady=10)
        
        # Time quantum for Round Robin
        quantum_frame = tk.Frame(algo_frame, bg=self.colors['light'])
        quantum_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        tk.Label(quantum_frame, text="Time Quantum:", font=('Arial', 11), bg=self.colors['light']).pack(side=tk.LEFT, padx=5)
        self.quantum_entry = tk.Entry(quantum_frame, font=('Arial', 11), width=10)
        self.quantum_entry.insert(0, "2")
        self.quantum_entry.pack(side=tk.LEFT, padx=5)
        
        # Execute button
        execute_btn = tk.Button(
            algo_frame,
            text="🚀 Execute Algorithm",
            font=('Arial', 14, 'bold'),
            bg=self.colors['accent'],
            fg='white',
            padx=30,
            pady=15,
            command=self.execute_algorithm,
            cursor='hand2'
        )
        execute_btn.grid(row=3, column=0, columnspan=2, pady=20)
        
        # Results preview
        preview_frame = tk.LabelFrame(
            main_frame,
            text="Quick Preview",
            font=('Arial', 14, 'bold'),
            bg=self.colors['light'],
            fg=self.colors['primary'],
            padx=10,
            pady=10
        )
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.preview_text = scrolledtext.ScrolledText(
            preview_frame,
            font=('Courier', 10),
            wrap=tk.WORD,
            height=15
        )
        self.preview_text.pack(fill=tk.BOTH, expand=True)
        
    def setup_results_tab(self):
        """Setup results display tab."""
        main_frame = tk.Frame(self.results_tab, bg=self.colors['light'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Results table
        table_frame = tk.LabelFrame(
            main_frame,
            text="Scheduling Results",
            font=('Arial', 14, 'bold'),
            bg=self.colors['light'],
            fg=self.colors['primary'],
            padx=10,
            pady=10
        )
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ('Name', 'Start', 'Completion', 'Turnaround', 'Waiting')
        self.results_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=150, anchor=tk.CENTER)
        
        scrollbar_results = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar_results.set)
        
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_results.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Statistics frame
        stats_frame = tk.LabelFrame(
            main_frame,
            text="Statistics",
            font=('Arial', 14, 'bold'),
            bg=self.colors['light'],
            fg=self.colors['primary'],
            padx=20,
            pady=20
        )
        stats_frame.pack(fill=tk.X, pady=10)
        
        self.stats_label = tk.Label(
            stats_frame,
            text="No results yet. Execute an algorithm to see statistics.",
            font=('Arial', 12),
            bg=self.colors['light'],
            justify=tk.LEFT
        )
        self.stats_label.pack(anchor=tk.W)
        
        # Button to open Gantt chart in separate window
        gantt_button_frame = tk.Frame(main_frame, bg=self.colors['light'])
        gantt_button_frame.pack(fill=tk.X, pady=10)
        
        open_gantt_btn = tk.Button(
            gantt_button_frame,
            text="📊 Open Gantt Chart in Large Window",
            font=('Arial', 12, 'bold'),
            bg=self.colors['accent'],
            fg='white',
            padx=30,
            pady=12,
            command=self.open_gantt_chart_window,
            cursor='hand2'
        )
        open_gantt_btn.pack()
        
        # Store current gantt chart data
        self.current_gantt_chart = None
        
    def setup_database_tab(self):
        """Setup database management tab."""
        main_frame = tk.Frame(self.database_tab, bg=self.colors['light'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg=self.colors['light'])
        button_frame.pack(fill=tk.X, pady=10)
        
        save_btn = tk.Button(
            button_frame,
            text="💾 Save Current Students to Database",
            font=('Arial', 12, 'bold'),
            bg=self.colors['success'],
            fg='white',
            padx=20,
            pady=10,
            command=self.save_to_database,
            cursor='hand2'
        )
        save_btn.pack(side=tk.LEFT, padx=5)
        
        load_btn = tk.Button(
            button_frame,
            text="📥 Load Students from Database",
            font=('Arial', 12, 'bold'),
            bg=self.colors['secondary'],
            fg='white',
            padx=20,
            pady=10,
            command=self.load_from_database,
            cursor='hand2'
        )
        load_btn.pack(side=tk.LEFT, padx=5)
        
        # Database info
        info_frame = tk.LabelFrame(
            main_frame,
            text="Database Information",
            font=('Arial', 14, 'bold'),
            bg=self.colors['light'],
            fg=self.colors['primary'],
            padx=20,
            pady=20
        )
        info_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.db_info_text = scrolledtext.ScrolledText(
            info_frame,
            font=('Courier', 10),
            wrap=tk.WORD,
            height=20
        )
        self.db_info_text.pack(fill=tk.BOTH, expand=True)
        
        self.update_database_info()
        
    def add_student(self):
        """Add a student to the list."""
        try:
            name = self.name_entry.get().strip()
            cgpa = float(self.cgpa_entry.get())
            aptitude = int(self.aptitude_entry.get())
            project = float(self.project_entry.get())
            arrival = int(self.arrival_entry.get() or 0)
            
            if not name:
                messagebox.showerror("Error", "Please enter a student name!")
                return
            
            if cgpa < 0 or cgpa > 10:
                messagebox.showerror("Error", "CGPA must be between 0 and 10!")
                return
            
            student = Student(name, cgpa, aptitude, project, arrival, len(self.students) + 1)
            self.students.append(student)
            
            # Add to treeview
            self.student_tree.insert('', tk.END, values=(
                student.student_id,
                student.name,
                student.cgpa,
                student.aptitude_score,
                student.project_score,
                self.format_arrival_time(student.arrival_time)
            ))
            
            self.clear_form()
            messagebox.showinfo("Success", f"Student {name} added successfully!")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values!")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def clear_form(self):
        """Clear the entry form."""
        self.name_entry.delete(0, tk.END)
        self.cgpa_entry.delete(0, tk.END)
        self.aptitude_entry.delete(0, tk.END)
        self.project_entry.delete(0, tk.END)
        self.arrival_entry.delete(0, tk.END)
        self.arrival_entry.insert(0, "0")
    
    def delete_student(self):
        """Delete selected student."""
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student to delete!")
            return
        
        for item in selected:
            values = self.student_tree.item(item, 'values')
            student_id = int(values[0])
            self.students = [s for s in self.students if s.student_id != student_id]
            self.student_tree.delete(item)
        
        messagebox.showinfo("Success", "Student deleted successfully!")
    
    def load_from_database(self):
        """Load students from database."""
        try:
            db_students = self.db.get_all_students()
            if not db_students:
                messagebox.showinfo("Info", "No students found in database!")
                return
            
            # Clear current list
            for item in self.student_tree.get_children():
                self.student_tree.delete(item)
            self.students = []
            
            # Load students
            for student in db_students:
                self.students.append(student)
                self.student_tree.insert('', tk.END, values=(
                    student.student_id,
                    student.name,
                    student.cgpa,
                    student.aptitude_score,
                    student.project_score,
                    self.format_arrival_time(student.arrival_time)
                ))
            
            messagebox.showinfo("Success", f"Loaded {len(db_students)} students from database!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error loading from database: {str(e)}")
    
    def execute_algorithm(self):
        """Execute the selected scheduling algorithm."""
        if not self.students:
            messagebox.showwarning("Warning", "Please add at least one student!")
            return
        
        try:
            algorithm = self.algorithm_var.get()
            
            if algorithm == "FCFS":
                result_students, gantt_chart = SchedulingAlgorithms.fcfs(self.students)
            elif algorithm == "SJF":
                result_students, gantt_chart = SchedulingAlgorithms.sjf(self.students)
            elif algorithm == "Priority":
                result_students, gantt_chart = SchedulingAlgorithms.priority(self.students)
            elif algorithm == "Round Robin":
                time_quantum = int(self.quantum_entry.get() or 2)
                result_students, gantt_chart = SchedulingAlgorithms.round_robin(self.students, time_quantum)
            else:
                messagebox.showerror("Error", "Invalid algorithm selected!")
                return
            
            # Display results
            self.display_results(result_students, gantt_chart, algorithm)
            
            # Save to database
            time_quantum = int(self.quantum_entry.get()) if algorithm == "Round Robin" else None
            self.db.save_scheduling_result(algorithm, result_students, gantt_chart, time_quantum)
            
            messagebox.showinfo("Success", f"{algorithm} algorithm executed successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error executing algorithm: {str(e)}")
    
    def display_results(self, students, gantt_chart, algorithm):
        """Display results in the results tab."""
        # Clear previous results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Add results to table
        total_turnaround = 0
        total_waiting = 0
        
        for student in students:
            self.results_tree.insert('', tk.END, values=(
                student.name,
                student.start_time,
                student.completion_time,
                student.turnaround_time,
                student.waiting_time
            ))
            total_turnaround += student.turnaround_time
            total_waiting += student.waiting_time
        
        # Update statistics
        avg_turnaround = total_turnaround / len(students) if students else 0
        avg_waiting = total_waiting / len(students) if students else 0
        
        stats_text = f"Algorithm: {algorithm}\n"
        stats_text += f"Total Students: {len(students)}\n"
        stats_text += f"Average Turnaround Time: {avg_turnaround:.2f}\n"
        stats_text += f"Average Waiting Time: {avg_waiting:.2f}\n"
        stats_text += f"Total Completion Time: {max(s.completion_time for s in students) if students else 0}"
        
        self.stats_label.config(text=stats_text)
        
        # Update preview
        preview_text = f"{algorithm} Scheduling Results\n"
        preview_text += "=" * 60 + "\n\n"
        preview_text += f"{'Name':<15} {'Start':<8} {'Completion':<12} {'Turnaround':<12} {'Waiting':<10}\n"
        preview_text += "-" * 60 + "\n"
        for student in students:
            preview_text += f"{student.name:<15} {student.start_time:<8} {student.completion_time:<12} "
            preview_text += f"{student.turnaround_time:<12} {student.waiting_time:<10}\n"
        preview_text += "\n" + "=" * 60 + "\n"
        preview_text += f"Average Turnaround Time: {avg_turnaround:.2f}\n"
        preview_text += f"Average Waiting Time: {avg_waiting:.2f}\n"
        
        # Update preview in scheduling tab
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(1.0, preview_text)
        
        # Store gantt chart data for separate window
        self.current_gantt_chart = gantt_chart
        
        # Draw Gantt chart in separate window if it exists
        if hasattr(self, 'gantt_window') and self.gantt_window.winfo_exists():
            self.draw_gantt_chart_in_window(gantt_chart)
    
    def draw_gantt_chart(self, gantt_chart):
        """Draw Gantt chart visualization with proper layout showing all data."""
        if not gantt_chart:
            if MATPLOTLIB_AVAILABLE:
                self.gantt_figure.clear()
                ax = self.gantt_figure.add_subplot(111)
                ax.text(0.5, 0.5, 'No data to display', ha='center', va='center', 
                       transform=ax.transAxes, fontsize=14, color='gray')
                ax.axis('off')
                self.gantt_canvas.draw()
                if hasattr(self, 'gantt_canvas_widget'):
                    self.gantt_canvas_widget.update_idletasks()
                    bbox = self.gantt_canvas_widget.bbox(tk.ALL)
                    if bbox:
                        self.gantt_canvas_widget.configure(scrollregion=bbox)
            else:
                if hasattr(self, 'gantt_text'):
                    self.gantt_text.delete(1.0, tk.END)
                    self.gantt_text.insert(1.0, "No data to display")
            return
        
        # Process all Gantt chart data
        # Group intervals by student to handle multiple intervals (e.g., Round Robin)
        student_intervals = {}
        student_order = []
        
        for start, end, name in gantt_chart:
            if name not in student_intervals:
                student_intervals[name] = []
                student_order.append(name)
            student_intervals[name].append((start, end))
        
        # Calculate dimensions from actual data
        max_time = max(end for _, end, _ in gantt_chart)
        unique_students = len(student_order)
        total_intervals = len(gantt_chart)
        
        if MATPLOTLIB_AVAILABLE:
            # Visual Gantt chart with all data displayed
            self.gantt_figure.clear()
            
            # Dynamic sizing based on actual data
            fig_width = max(12, min(25, max_time / 2.5))  # Scale with time
            fig_height = max(6, min(15, unique_students * 0.8 + 1))  # Scale with students
            
            self.gantt_figure.set_size_inches(fig_width, fig_height)
            ax = self.gantt_figure.add_subplot(111)
            
            # Use distinct colors for each student
            colors_map = plt.cm.tab20(np.linspace(0, 1, len(student_order)))
            color_dict = {name: colors_map[i] for i, name in enumerate(student_order)}
            
            # Y positions for students
            y_pos = {name: i for i, name in enumerate(student_order)}
            
            # Draw all intervals for each student
            for name in student_order:
                intervals = sorted(student_intervals[name])
                y_position = y_pos[name]
                
                # Draw each interval for this student
                for idx, (start, end) in enumerate(intervals):
                    duration = end - start
                    
                    # Slight vertical offset for multiple intervals on same row (visual separation)
                    y_offset = (idx % 3 - 1) * 0.15 if len(intervals) > 1 else 0
                    bar_height = 0.5 if len(intervals) > 1 else 0.6
                    
                    bar = ax.barh(y_position + y_offset, duration, left=start, 
                                 height=bar_height, 
                                 color=color_dict[name], 
                                 edgecolor='black', linewidth=1.2, alpha=0.85)
                    
                    # Add labels on bars
                    if duration >= 0.5:
                        mid = (start + end) / 2
                        text_color = 'white' if sum(color_dict[name][:3]) < 1.5 else 'black'
                        
                        # Show time range for larger bars
                        if duration >= 2:
                            label = f"[{start}-{end}]"
                            ax.text(mid, y_position + y_offset, label, 
                                   ha='center', va='center', fontsize=7, 
                                   fontweight='bold', color=text_color)
                        elif duration >= 1:
                            # Just show start time for medium bars
                            ax.text(mid, y_position + y_offset, str(start), 
                                   ha='center', va='center', fontsize=6, 
                                   fontweight='bold', color=text_color)
            
            # Formatting
            ax.set_yticks(list(y_pos.values()))
            ax.set_yticklabels(list(y_pos.keys()), fontsize=9)
            ax.set_xlabel('Time Units', fontsize=11, fontweight='bold', labelpad=10)
            ax.set_ylabel('Students', fontsize=11, fontweight='bold', labelpad=10)
            
            # Title with data summary
            title = f'Gantt Chart - {total_intervals} intervals, {unique_students} students'
            ax.set_title(title, fontsize=12, fontweight='bold', pad=15)
            
            # Grid
            ax.grid(axis='x', alpha=0.3, linestyle='--', linewidth=0.8)
            ax.grid(axis='y', alpha=0.2, linestyle='--', linewidth=0.5)
            
            # Set limits
            ax.set_xlim(-0.5, max_time + 1)
            ax.set_ylim(-0.5, len(student_order) - 0.5)
            
            # Time markers - show more markers for better readability
            if max_time > 0:
                if max_time <= 20:
                    step = 1
                elif max_time <= 50:
                    step = 2
                elif max_time <= 100:
                    step = 5
                else:
                    step = max(1, max_time // 20)
                
                time_ticks = list(range(0, max_time + 1, step))
                ax.set_xticks(time_ticks)
                ax.set_xticklabels(time_ticks, fontsize=8)
            
            # Tight layout
            self.gantt_figure.tight_layout(pad=2.5)
            self.gantt_canvas.draw()
            
            # Update scroll region
            if hasattr(self, 'gantt_canvas_widget'):
                self.gantt_canvas_widget.update_idletasks()
                bbox = self.gantt_canvas_widget.bbox(tk.ALL)
                if bbox:
                    self.gantt_canvas_widget.configure(scrollregion=bbox)
        else:
            # Improved text-based Gantt chart showing all data
            if hasattr(self, 'gantt_text'):
                self.gantt_text.delete(1.0, tk.END)
                
                gantt_text = "GANTT CHART - SCHEDULING TIMELINE\n"
                gantt_text += "=" * 100 + "\n"
                gantt_text += f"Total Intervals: {total_intervals} | Students: {unique_students} | Time Range: 0 to {max_time}\n"
                gantt_text += "=" * 100 + "\n\n"
                
                # Display for each student with all intervals
                for name in student_order:
                    intervals = sorted(student_intervals[name])
                    gantt_text += f"\n{name:15} │"
                    
                    # Create timeline showing all intervals
                    timeline = [" "] * (max_time + 1)
                    for start, end in intervals:
                        for i in range(start, min(end, max_time + 1)):
                            timeline[i] = "█"
                    
                    # Display timeline
                    gantt_text += "".join(timeline) + "\n"
                    
                    # Time scale below timeline
                    gantt_text += " " * 17 + "│"
                    scale_line = ""
                    for i in range(max_time + 1):
                        if i % 5 == 0:
                            num_str = str(i)
                            scale_line += num_str
                            # Skip positions used by number
                            for _ in range(len(num_str) - 1):
                                scale_line += " "
                        else:
                            scale_line += " "
                    gantt_text += scale_line + "\n"
                    
                    # Show all interval details
                    if len(intervals) > 1:
                        gantt_text += f" " * 17 + f"Intervals ({len(intervals)}): "
                    else:
                        gantt_text += f" " * 17 + f"Interval: "
                    interval_str = ", ".join([f"[{s}-{e}]" for s, e in intervals])
                    gantt_text += interval_str + "\n"
                    
                    # Show total time for this student
                    total_time = sum(end - start for start, end in intervals)
                    gantt_text += f" " * 17 + f"Total Time: {total_time} units\n"
                
                gantt_text += "\n" + "=" * 100 + "\n"
                gantt_text += f"Summary: {total_intervals} total intervals across {unique_students} students\n"
                gantt_text += f"Time Range: 0 to {max_time} units (Total: {max_time} units)\n"
                
                self.gantt_text.insert(1.0, gantt_text)
    
    def open_gantt_chart_window(self):
        """Open Gantt chart in a separate large window."""
        if not self.current_gantt_chart:
            messagebox.showinfo("Info", "Please execute a scheduling algorithm first to view the Gantt chart!")
            return
        
        # Create new window for Gantt chart
        self.gantt_window = tk.Toplevel(self.root)
        self.gantt_window.title("Gantt Chart - Scheduling Timeline (Large View)")
        self.gantt_window.geometry("1400x800")
        self.gantt_window.configure(bg=self.colors['light'])
        
        # Title frame
        title_frame = tk.Frame(self.gantt_window, bg=self.colors['primary'], height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="📊 Gantt Chart - Scheduling Timeline",
            font=('Arial', 18, 'bold'),
            bg=self.colors['primary'],
            fg='white',
            pady=15
        )
        title_label.pack()
        
        # Main container with scrollbars
        main_container = tk.Frame(self.gantt_window, bg=self.colors['light'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        if MATPLOTLIB_AVAILABLE:
            # Create scrollable canvas for large view
            canvas_frame = tk.Frame(main_container, bg='white')
            canvas_frame.pack(fill=tk.BOTH, expand=True)
            
            self.gantt_canvas_widget_large = tk.Canvas(canvas_frame, bg='white', highlightthickness=0)
            v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.gantt_canvas_widget_large.yview)
            h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.gantt_canvas_widget_large.xview)
            
            self.gantt_canvas_widget_large.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
            
            # Inner frame for matplotlib figure
            self.gantt_inner_frame_large = tk.Frame(self.gantt_canvas_widget_large, bg='white')
            self.gantt_canvas_window_large = self.gantt_canvas_widget_large.create_window((0, 0), window=self.gantt_inner_frame_large, anchor=tk.NW)
            
            # Larger matplotlib figure for big view
            self.gantt_figure_large = Figure(figsize=(16, 10), dpi=100, facecolor='white')
            self.gantt_canvas_large = FigureCanvasTkAgg(self.gantt_figure_large, self.gantt_inner_frame_large)
            self.gantt_canvas_large.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
            # Update scroll region
            def update_scroll_region(event=None):
                self.gantt_canvas_widget_large.update_idletasks()
                bbox = self.gantt_canvas_widget_large.bbox(tk.ALL)
                if bbox:
                    self.gantt_canvas_widget_large.configure(scrollregion=bbox)
            
            def on_canvas_configure(event):
                canvas_width = event.width
                self.gantt_canvas_widget_large.itemconfig(self.gantt_canvas_window_large, width=canvas_width)
            
            self.gantt_canvas_widget_large.bind('<Configure>', on_canvas_configure)
            self.gantt_figure_large.canvas.mpl_connect('draw_event', update_scroll_region)
            
            # Pack scrollbars and canvas
            v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
            self.gantt_canvas_widget_large.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            # Mouse wheel scrolling
            def on_mousewheel(event):
                self.gantt_canvas_widget_large.yview_scroll(int(-1*(event.delta/120)), "units")
            self.gantt_canvas_widget_large.bind_all("<MouseWheel>", on_mousewheel)
        else:
            # Text-based Gantt chart with scrolling for large view
            self.gantt_text_large = scrolledtext.ScrolledText(
                main_container,
                font=('Courier', 10),
                wrap=tk.NONE,
                height=40,
                width=120
            )
            self.gantt_text_large.pack(fill=tk.BOTH, expand=True)
            
            info_label = tk.Label(
                main_container,
                text="Note: Install matplotlib (pip install matplotlib) for visual Gantt chart.",
                font=('Arial', 10, 'italic'),
                bg=self.colors['light'],
                fg=self.colors['dark']
            )
            info_label.pack(pady=5)
        
        # Draw the chart
        self.draw_gantt_chart_in_window(self.current_gantt_chart)
        
        # Close button
        close_btn = tk.Button(
            main_container,
            text="Close Window",
            font=('Arial', 11, 'bold'),
            bg=self.colors['danger'],
            fg='white',
            padx=20,
            pady=8,
            command=self.gantt_window.destroy,
            cursor='hand2'
        )
        close_btn.pack(pady=10)
    
    def draw_gantt_chart_in_window(self, gantt_chart):
        """Draw Gantt chart in the separate window."""
        if not hasattr(self, 'gantt_window') or not self.gantt_window.winfo_exists():
            return
            
        if not gantt_chart:
            if MATPLOTLIB_AVAILABLE:
                if hasattr(self, 'gantt_figure_large'):
                    self.gantt_figure_large.clear()
                    ax = self.gantt_figure_large.add_subplot(111)
                    ax.text(0.5, 0.5, 'No data to display', ha='center', va='center', 
                           transform=ax.transAxes, fontsize=16, color='gray')
                    ax.axis('off')
                    self.gantt_canvas_large.draw()
            else:
                if hasattr(self, 'gantt_text_large'):
                    self.gantt_text_large.delete(1.0, tk.END)
                    self.gantt_text_large.insert(1.0, "No data to display")
            return
        
        # Process all Gantt chart data
        student_intervals = {}
        student_order = []
        
        for start, end, name in gantt_chart:
            if name not in student_intervals:
                student_intervals[name] = []
                student_order.append(name)
            student_intervals[name].append((start, end))
        
        # Calculate dimensions from actual data
        max_time = max(end for _, end, _ in gantt_chart)
        unique_students = len(student_order)
        total_intervals = len(gantt_chart)
        
        if MATPLOTLIB_AVAILABLE:
            # Visual Gantt chart with large layout
            self.gantt_figure_large.clear()
            
            # Large sizing for big window
            fig_width = max(16, min(30, max_time / 2))  # Larger width
            fig_height = max(8, min(18, unique_students * 1.0 + 2))  # Larger height
            
            self.gantt_figure_large.set_size_inches(fig_width, fig_height)
            ax = self.gantt_figure_large.add_subplot(111)
            
            # Use distinct colors for each student
            colors_map = plt.cm.tab20(np.linspace(0, 1, len(student_order)))
            color_dict = {name: colors_map[i] for i, name in enumerate(student_order)}
            
            # Y positions for students
            y_pos = {name: i for i, name in enumerate(student_order)}
            
            # Draw all intervals for each student
            for name in student_order:
                intervals = sorted(student_intervals[name])
                y_position = y_pos[name]
                
                # Draw each interval for this student
                for idx, (start, end) in enumerate(intervals):
                    duration = end - start
                    
                    # Slight vertical offset for multiple intervals
                    y_offset = (idx % 3 - 1) * 0.15 if len(intervals) > 1 else 0
                    bar_height = 0.5 if len(intervals) > 1 else 0.7
                    
                    bar = ax.barh(y_position + y_offset, duration, left=start, 
                                 height=bar_height, 
                                 color=color_dict[name], 
                                 edgecolor='black', linewidth=1.5, alpha=0.85)
                    
                    # Add labels on bars (larger font for big view)
                    if duration >= 0.5:
                        mid = (start + end) / 2
                        text_color = 'white' if sum(color_dict[name][:3]) < 1.5 else 'black'
                        
                        if duration >= 2:
                            label = f"{name}\n[{start}-{end}]"
                            ax.text(mid, y_position + y_offset, label, 
                                   ha='center', va='center', fontsize=9, 
                                   fontweight='bold', color=text_color)
                        elif duration >= 1:
                            ax.text(mid, y_position + y_offset, f"{name}\n{start}", 
                                   ha='center', va='center', fontsize=8, 
                                   fontweight='bold', color=text_color)
            
            # Formatting with larger fonts
            ax.set_yticks(list(y_pos.values()))
            ax.set_yticklabels(list(y_pos.keys()), fontsize=11)
            ax.set_xlabel('Time Units', fontsize=13, fontweight='bold', labelpad=12)
            ax.set_ylabel('Students', fontsize=13, fontweight='bold', labelpad=12)
            
            # Title with data summary
            title = f'Gantt Chart - {total_intervals} intervals, {unique_students} students'
            ax.set_title(title, fontsize=15, fontweight='bold', pad=20)
            
            # Grid
            ax.grid(axis='x', alpha=0.3, linestyle='--', linewidth=1.0)
            ax.grid(axis='y', alpha=0.2, linestyle='--', linewidth=0.8)
            
            # Set limits
            ax.set_xlim(-0.5, max_time + 1)
            ax.set_ylim(-0.5, len(student_order) - 0.5)
            
            # Time markers
            if max_time > 0:
                if max_time <= 20:
                    step = 1
                elif max_time <= 50:
                    step = 2
                elif max_time <= 100:
                    step = 5
                else:
                    step = max(1, max_time // 20)
                
                time_ticks = list(range(0, max_time + 1, step))
                ax.set_xticks(time_ticks)
                ax.set_xticklabels(time_ticks, fontsize=9)
            
            # Tight layout
            self.gantt_figure_large.tight_layout(pad=3.0)
            self.gantt_canvas_large.draw()
            
            # Update scroll region
            if hasattr(self, 'gantt_canvas_widget_large'):
                self.gantt_canvas_widget_large.update_idletasks()
                bbox = self.gantt_canvas_widget_large.bbox(tk.ALL)
                if bbox:
                    self.gantt_canvas_widget_large.configure(scrollregion=bbox)
        else:
            # Improved text-based Gantt chart for large view
            if hasattr(self, 'gantt_text_large'):
                self.gantt_text_large.delete(1.0, tk.END)
                
                gantt_text = "GANTT CHART - SCHEDULING TIMELINE (LARGE VIEW)\n"
                gantt_text += "=" * 120 + "\n"
                gantt_text += f"Total Intervals: {total_intervals} | Students: {unique_students} | Time Range: 0 to {max_time}\n"
                gantt_text += "=" * 120 + "\n\n"
                
                # Display for each student with all intervals
                for name in student_order:
                    intervals = sorted(student_intervals[name])
                    gantt_text += f"\n{name:20} │"
                    
                    # Create timeline showing all intervals
                    timeline = [" "] * (max_time + 1)
                    for start, end in intervals:
                        for i in range(start, min(end, max_time + 1)):
                            timeline[i] = "█"
                    
                    # Display timeline
                    gantt_text += "".join(timeline) + "\n"
                    
                    # Time scale below timeline
                    gantt_text += " " * 22 + "│"
                    scale_line = ""
                    for i in range(max_time + 1):
                        if i % 5 == 0:
                            num_str = str(i)
                            scale_line += num_str
                            for _ in range(len(num_str) - 1):
                                scale_line += " "
                        else:
                            scale_line += " "
                    gantt_text += scale_line + "\n"
                    
                    # Show all interval details
                    if len(intervals) > 1:
                        gantt_text += f" " * 22 + f"Intervals ({len(intervals)}): "
                    else:
                        gantt_text += f" " * 22 + f"Interval: "
                    interval_str = ", ".join([f"[{s}-{e}]" for s, e in intervals])
                    gantt_text += interval_str + "\n"
                    
                    # Show total time for this student
                    total_time = sum(end - start for start, end in intervals)
                    gantt_text += f" " * 22 + f"Total Time: {total_time} units\n"
                
                gantt_text += "\n" + "=" * 120 + "\n"
                gantt_text += f"Summary: {total_intervals} total intervals across {unique_students} students\n"
                gantt_text += f"Time Range: 0 to {max_time} units (Total: {max_time} units)\n"
                
                self.gantt_text_large.insert(1.0, gantt_text)
    
    def save_to_database(self):
        """Save current students to database."""
        if not self.students:
            messagebox.showwarning("Warning", "No students to save!")
            return
        
        try:
            student_ids = self.db.add_students(self.students)
            for student, student_id in zip(self.students, student_ids):
                student.student_id = student_id
            
            messagebox.showinfo("Success", f"Saved {len(self.students)} students to database!")
            self.update_database_info()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error saving to database: {str(e)}")
    
    def update_database_info(self):
        """Update database information display."""
        try:
            students = self.db.get_all_students()
            runs = self.db.get_recent_runs(limit=10)
            
            info_text = "DATABASE STATISTICS\n"
            info_text += "=" * 50 + "\n\n"
            info_text += f"Total Students: {len(students)}\n"
            info_text += f"Total Algorithm Runs: {len(runs)}\n\n"
            
            if students:
                info_text += "STUDENTS IN DATABASE:\n"
                info_text += "-" * 50 + "\n"
                for student in students[:20]:  # Show first 20
                    info_text += f"ID: {student.student_id} | {student.name} | "
                    info_text += f"CGPA: {student.cgpa} | Aptitude: {student.aptitude_score}\n"
                if len(students) > 20:
                    info_text += f"... and {len(students) - 20} more\n"
            
            if runs:
                info_text += "\n\nRECENT ALGORITHM RUNS:\n"
                info_text += "-" * 50 + "\n"
                for run in runs[:10]:
                    info_text += f"Run {run['run_id']}: {run['algorithm_name']} | "
                    info_text += f"Avg Turnaround: {run['avg_turnaround_time']:.2f} | "
                    info_text += f"Avg Waiting: {run['avg_waiting_time']:.2f}\n"
            
            self.db_info_text.delete(1.0, tk.END)
            self.db_info_text.insert(1.0, info_text)
            
        except Exception as e:
            self.db_info_text.delete(1.0, tk.END)
            self.db_info_text.insert(1.0, f"Error loading database info: {str(e)}")
    
    def on_closing(self):
        """Handle window closing."""
        self.db.close()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = SchedulingGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()

