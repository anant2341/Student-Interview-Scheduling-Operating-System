# Student Interview Scheduling System - GUI Application

## 🎨 Beautiful Desktop GUI Application

A modern, user-friendly desktop application for managing student interview scheduling with multiple scheduling algorithms.

## ✨ Features

### 📝 Student Entry Tab
- **Add Students**: Enter student details including:
  - Name
  - CGPA (0-10)
  - Aptitude Score
  - Project Score
  - Arrival Time
- **Student List**: View all added students in a table
- **Delete Students**: Remove students from the list
- **Load from Database**: Import students from SQLite database

### ⚙️ Scheduling Algorithms Tab
- **Algorithm Selection**: Choose from 4 scheduling algorithms:
  - FCFS (First Come First Served)
  - SJF (Shortest Job First)
  - Priority Scheduling
  - Round Robin (with configurable time quantum)
- **Quick Preview**: See results immediately after execution
- **Execute Button**: Run the selected algorithm with one click

### 📊 Results & Analysis Tab
- **Results Table**: Detailed scheduling results for each student
  - Start Time
  - Completion Time
  - Turnaround Time
  - Waiting Time
- **Statistics**: Average turnaround time, average waiting time, and total completion time
- **Gantt Chart**: Visual representation of the scheduling timeline
  - Visual chart (if matplotlib is installed)
  - Text-based chart (fallback if matplotlib is not available)

### 💾 Database Tab
- **Save Students**: Save current student list to database
- **Load Students**: Load students from database
- **Database Statistics**: View database information including:
  - Total students
  - Total algorithm runs
  - Recent runs history

## 🚀 How to Run

### Basic Usage (without matplotlib)
```bash
python gui_app.py
```

### With Visual Gantt Charts (recommended)
```bash
# Install matplotlib first
pip install matplotlib numpy

# Then run
python gui_app.py
```

## 🎨 Color Scheme

The application uses a beautiful, modern color palette:
- **Primary**: Dark blue (#2c3e50)
- **Secondary**: Blue (#3498db)
- **Success**: Green (#27ae60)
- **Warning**: Orange (#f39c12)
- **Danger**: Red (#e74c3c)
- **Accent**: Purple (#9b59b6)

## 📋 Usage Instructions

1. **Add Students**:
   - Go to "Student Entry" tab
   - Fill in student details
   - Click "Add Student"
   - Repeat for all students

2. **Run Scheduling Algorithm**:
   - Go to "Scheduling Algorithms" tab
   - Select an algorithm (FCFS, SJF, Priority, or Round Robin)
   - For Round Robin, set the time quantum
   - Click "Execute Algorithm"
   - View results in the preview area

3. **View Detailed Results**:
   - Go to "Results & Analysis" tab
   - See detailed table with all metrics
   - View statistics and Gantt chart

4. **Save to Database**:
   - Go to "Database" tab
   - Click "Save Current Students to Database"
   - Or load existing students from database

## 🔧 Requirements

- Python 3.7+
- tkinter (usually comes with Python)
- matplotlib (optional, for visual Gantt charts)
- numpy (required if using matplotlib)

## 📦 Installation

```bash
# Install optional dependencies for visual charts
pip install -r requirements.txt
```

## 🎯 Key Features

- ✅ Beautiful, modern UI design
- ✅ Real-time results display
- ✅ Multiple scheduling algorithms
- ✅ Database integration
- ✅ Gantt chart visualization
- ✅ Input validation
- ✅ Error handling
- ✅ Tabbed interface for easy navigation

## 💡 Tips

- Use Indian names (Priya, Rahul, Arjun, Kavya, Sneha) as per your preference
- All data is automatically saved to SQLite database
- Results are displayed immediately after algorithm execution
- You can compare different algorithms by running them sequentially

## 🐛 Troubleshooting

If you encounter issues:
1. Make sure Python 3.7+ is installed
2. Check if tkinter is available: `python -m tkinter`
3. For visual Gantt charts, install matplotlib: `pip install matplotlib`
4. The application works without matplotlib (text-based charts)

Enjoy using the Student Interview Scheduling System! 🎓

