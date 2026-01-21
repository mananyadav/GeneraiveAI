from dataclasses import dataclass
import difflib
import sqlite3
import os
from datetime import datetime , date
from tarfile import data_filter
from typing import Optional
from mcp.server.fastmcp import FastMCP

DB_FILE = os.path.join(os.path.dirname(__file__), "leave_manager.db")

# Create MCP Server
mcp = FastMCP("Leave Manager Server")

@dataclass
class Employee:
    employee_id: int
    name: str
    department: str
    manager:str
    annual_leave_balance: int
    sick_leave_balance: int

@dataclass
class LeaveRequest:
    request_id: int
    employee_id: int
    employee_name: str
    start_date: date
    end_date: date
    leave_type: str
    status: str
    reason: str
    days_requested: int
    submission_date: date
    approved_by: Optional[str] = None

def get_db_connection():
    return sqlite3.connect(DB_FILE)

def init_database():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        department TEXT NOT NULL,
        manager TEXT NOT NULL,
        annual_leave_balance INTEGER NOT NULL,
        sick_leave_balance INTEGER NOT NULL
    )
    """)

    #create leave requests table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS leave_requests (
        request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER NOT NULL,
        employee_name TEXT NOT NULL,
        start_date DATE NOT NULL,
        end_date DATE NOT NULL,
        leave_type TEXT NOT NULL,
        status TEXT NOT NULL,
        reason TEXT NOT NULL,
        days_requested INTEGER NOT NULL,
        submission_date DATE NOT NULL,
        approved_by TEXT,
        FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
    )
    """)

    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM employees")
    if cursor.fetchone()[0] == 0:
        # Add default employees
        default_employees = [
            Employee(employee_id=1, name="John Doe", department="IT", manager="Jane Smith", annual_leave_balance=20, sick_leave_balance=10),
            Employee(employee_id=2, name="Jane Smith", department="HR", manager="John Doe", annual_leave_balance=20, sick_leave_balance=10),
        ]
        for employee in default_employees:
            cursor.execute("INSERT INTO employees (name, department, manager, annual_leave_balance, sick_leave_balance) VALUES (?, ?, ?, ?, ?)", (employee.name, employee.department, employee.manager, employee.annual_leave_balance, employee.sick_leave_balance))

        # insert sample leave requests
        sample_requests = [
            LeaveRequest(request_id=1, employee_id=1, employee_name="John Doe", start_date=date(2024, 1, 1), end_date=date(2024, 1, 5), leave_type="Annual Leave", status="Pending", reason="Vacation", days_requested=5, submission_date=date(2024, 1, 1)),
            LeaveRequest(request_id=2, employee_id=2, employee_name="Jane Smith", start_date=date(2024, 1, 1), end_date=date(2024, 1, 5), leave_type="Sick Leave", status="Approved", reason="Flu", days_requested=2, submission_date=date(2024, 1, 1)),
            LeaveRequest(request_id=3, employee_id=1, employee_name="John Doe", start_date=date(2024, 1, 10), end_date=date(2024, 1, 15), leave_type="Annual Leave", status="Rejected", reason="Personal", days_requested=5, submission_date=date(2024, 1, 10)),
            LeaveRequest(request_id=4, employee_id=2, employee_name="Jane Smith", start_date=date(2024, 1, 10), end_date=date(2024, 1, 15), leave_type="Sick Leave", status="Pending", reason="Flu", days_requested=2, submission_date=date(2024, 1, 10)),
            LeaveRequest(request_id=5, employee_id=1, employee_name="John Doe", start_date=date(2024, 1, 10), end_date=date(2024, 1, 15), leave_type="Annual Leave", status="Pending", reason="Vacation", days_requested=5, submission_date=date(2024, 1, 10)),
            LeaveRequest(request_id=6, employee_id=2, employee_name="Jane Smith", start_date=date(2024, 1, 10), end_date=date(2024, 1, 15), leave_type="Sick Leave", status="Pending", reason="Flu", days_requested=2, submission_date=date(2024, 1, 10)),
            LeaveRequest(request_id=7, employee_id=1, employee_name="John Doe", start_date=date(2024, 1, 10), end_date=date(2024, 1, 15), leave_type="Annual Leave", status="Pending", reason="Vacation", days_requested=5, submission_date=date(2024, 1, 10)),
            LeaveRequest(request_id=8, employee_id=2, employee_name="Jane Smith", start_date=date(2024, 1, 10), end_date=date(2024, 1, 15), leave_type="Sick Leave", status="Pending", reason="Flu", days_requested=2, submission_date=date(2024, 1, 10)),
            LeaveRequest(request_id=9, employee_id=1, employee_name="John Doe", start_date=date(2024, 1, 10), end_date=date(2024, 1, 15), leave_type="Annual Leave", status="Pending", reason="Vacation", days_requested=5, submission_date=date(2024, 1, 10)),

        ]
        for request in sample_requests:
            cursor.execute("INSERT INTO leave_requests (employee_id, employee_name, start_date, end_date, leave_type, status, reason, days_requested, submission_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (request.employee_id, request.employee_name, request.start_date, request.end_date, request.leave_type, request.status, request.reason, request.days_requested, request.submission_date))
    conn.commit()
    conn.close()


def load_employees():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees")
    rows = cursor.fetchall()
    conn.close()
    return [Employee(**row) for row in rows]


def load_leave_requests():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leave_requests")
    rows = cursor.fetchall()
    conn.close()
    return [LeaveRequest(**row) for row in rows]

def get_employee_by_id(employee_id: int) -> Optional[Employee]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
    row = cursor.fetchone()
    conn.close()
    return Employee(**row) if row else None

def find_similar_employees(name:str, threshold:float = 0.6) -> List[Employee]:
    employees = load_employees()
    similar_employees = []
    for employee in employees:
        similarity = difflib.SequenceMatcher(None, name.lower(), employee.name.lower()).ratio()
        if similarity >= threshold:
            similar_employees.append((employee,similarity))
    similar_employees.sort(key=lambda x: x[1], reverse=True)
    return [employee for employee, similarity in similar_employees]

def get_employee_by_name(name:str) -> Optional[Employee]:
    employees = load_employees()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE LOWER(name) = LOWER(?)", (name,))
    row = cursor.fetchone()
    conn.close()
    return Employee(**row) if row else None

# Resources for reading data
@mcp.resource('employees://all')
def get_all_employees() -> str:
    #get all employees and their leave balances
    employees = load_employees()
    result = "Employee Directory:\n\n"
    for employee in employees:
        result += f"Employee ID: {employee.employee_id}\n"
        result += f"Name: {employee.name}\n"
        result += f"Department: {employee.department}\n"
        result += f"Manager: {employee.manager}\n"
        result += f"Annual Leave Balance: {employee.annual_leave_balance}\n"
        result += f"Sick Leave Balance: {employee.sick_leave_balance}\n"
        result += "\n"
    return result

@mcp.resource('employees://{employee_id}')
def get_employee_by_id(employee_id: int) -> str:
    employee = get_employee_by_id(employee_id)
    if not employee:
        return f"Employee with ID {employee_id} not found."
    return f"""Employee Information:
    Employee ID: {employee.employee_id}
    Name: {employee.name}
    Department: {employee.department}
    Manager: {employee.manager}
    Annual Leave Balance: {employee.annual_leave_balance}
    Sick Leave Balance: {employee.sick_leave_balance}
    """

@mcp.resource('leave-requests://all')
def get_all_leave_requests() -> str:
    #get all leave requests
    leave_requests = load_leave_requests()
    result = "Leave Requests:\n\n"
    for request in leave_requests:
        result += f"Request ID: {request.request_id}\n"
        result += f"Employee: {request.employee_name}\n"
        result += f"Start Date: {request.start_date}\n"
        result += f"End Date: {request.end_date}\n"
        result += f"Leave Type: {request.leave_type}\n"
        result += f"Status: {request.status}\n"
        result += f"Reason: {request.reason}\n"
        result += f"Days Requested: {request.days_requested}\n"
        result += f"Submission Date: {request.submission_date}\n"
        if request.approved_by:
            result += f"Approved By: {request.approved_by}\n"
        result += "\n"

@mcp.resource(f'leave-requests://employee/{employee_id}')
def get_employee_leave_requests(employee_id: str) -> str:
    """Get all leave requests for a specific employee"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leave_requests WHERE employee_id = ?", (employee_id,))
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        return f"No leave requests found for employee {employee_id}."
    result = f"Leave Requests for Employee {employee_id}:\n\n"
    for row in rows:
        request = LeaveRequest(**row)
        result += f"Request ID: {request.request_id}\n"
        result += f"Employee: {request.employee_name}\n"
        result += f"Start Date: {request.start_date}\n"
        result += f"End Date: {request.end_date}\n"
        result += f"Leave Type: {request.leave_type}\n"
        result += f"Status: {request.status}\n"
        result += f"Reason: {request.reason}\n"
        result += f"Days Requested: {request.days_requested}\n"
        result += f"Submission Date: {request.submission_date}\n"
        if request.approved_by:
            result += f"Approved By: {request.approved_by}\n"
        result += "\n"
    return result

@mcp.resource("leave-requests://status/{status}")
def get_leave_requests_by_status(status: str) -> str:
    """Get all leave requests with a specific status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leave_requests WHERE LOWER(status) = LOWER(?)", (status,))
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        return f"No leave requests found with status {status}."
    result = f"Leave Requests with Status {status}:\n\n"
    for row in rows:
        request = LeaveRequest(**row)
        result += f"Request ID: {request.request_id}\n"
        result += f"Employee: {request.employee_name}\n"
        result += f"Start Date: {request.start_date}\n"
        result += f"End Date: {request.end_date}\n"
        result += f"Leave Type: {request.leave_type}\n"
        result += f"Status: {request.status}\n"
        result += f"Reason: {request.reason}\n"
        result += f"Days Requested: {request.days_requested}\n"
        result += f"Submission Date: {request.submission_date}\n"
        if request.approved_by:
            result += f"Approved By: {request.approved_by}\n"
        result += "\n"
    return result

# Tools for modifying data 
@mcp.tool()
def submit_leave_request(employee_id: int, start_date: date, end_date: date, leave_type: str, reason: str,days_requested: int) -> str:
    """Submit a new leave request"""
    employee = get_employee_by_id(employee_id)
    if not employee:
        return f"Employee with ID {employee_id} not found."
    valid_types = ["annual", "sick","personal", "emergency", "other"]
    if leave_type.lower() not in valid_types:
        return f"Invalid leave type. Please choose {', '.join(valid_types)}."
    if start_date > end_date:
        return "Start date cannot be after end date."
    if days_requested <= 0:
        return "Days requested must be greater than 0."
    conn = get_db_connection()
    cursor = conn.cursor()

    #Generate new request ID by taking max of existing request IDs and incrementing by 1 
    cursor.execute("SELECT MAX(request_id) FROM leave_requests")
    max_id = cursor.fetchone()[0]
    new_id = max_id + 1 if max_id else 1    
    cursor.execute("INSERT INTO leave_requests (request_id, employee_id, start_date, end_date, leave_type, reason, days_requested) VALUES (?, ?, ?, ?, ?, ?, ?)", (new_id, employee_id, start_date, end_date, leave_type, reason, days_requested))
    conn.commit()
    conn.close()
    return f"Leave request submitted successfully. Request ID: {new_id}"

@mcp.tool()
def approve_leave_request(request_id: int, approved_by: str) -> str:
    """Approve a leave request"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leave_requests WHERE request_id = ?", (request_id,))
    row = cursor.fetchone()
    if not row:
        return f"Leave request with ID {request_id} not found."
    request = LeaveRequest(**row)
    if request.status != "Pending":
        return f"Leave request with ID {request_id} is not pending approval."
    if request.days_requested > employee.annual_leave_balance:
        return f"Employee {request.employee_name} does not have enough annual leave balance to cover the requested days."
    cursor.execute("UPDATE leave_requests SET status = 'Approved', approved_by = ? WHERE request_id = ?", (approved_by, request_id))
    conn.commit()
    conn.close()
    return f"Leave request with ID {request_id} approved by {approved_by}."

@mcp.tool()
def check_leave_balance(employee_id: str) -> str:
    """Check leave balance for an employee"""
    employee = get_employee_by_id(employee_id)
    if not employee:
        return f"Error: Employee {employee_id} not found"

    return (
        f"Leave Balance for {employee.name} ({employee_id}):\n"
        f"Annual Leave: {employee.annual_leave_balance} days remaining\n"
        f"Sick Leave: {employee.sick_leave_balance} days remaining"
    )

@mcp.tool()
def get_pending_approvals() -> str:
    """Get all pending leave requests that need approval"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leave_requests WHERE status = 'pending'")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return "No pending leave requests requiring approval"

    result = f"Pending Leave Requests ({len(rows)}):\n\n"
    for row in rows:
        req = LeaveRequest(*row)
        result += f"Request ID: {req.request_id}\n"
        result += f"Employee: {req.employee_name} ({req.employee_id})\n"
        result += f"Dates: {req.start_date} to {req.end_date}\n"
        result += f"Type: {req.leave_type.title()}\n"
        result += f"Days: {req.days_requested}\n"
        result += f"Reason: {req.reason}\n"
        result += f"Submitted: {req.submitted_date}\n"
        result += "_" * 40 + "\n"
    return result


@mcp.tool()
def get_database_stats() -> str:
    """Get database statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM employees")
    employee_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM leave_requests")
    total_requests = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM leave_requests WHERE status = 'pending'")
    pending_requests = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM leave_requests WHERE status = 'approved'")
    approved_requests = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM leave_requests WHERE status = 'denied'")
    denied_requests = cursor.fetchone()[0]

    conn.close()

    return (
        f"Database Statistics:\n"
        f"Employees: {employee_count}\n"
        f"Total Leave Requests: {total_requests}\n"
        f"Pending Requests: {pending_requests}\n"
        f"Approved Requests: {approved_requests}\n"
        f"Denied Requests: {denied_requests}\n"
    )  


@mcp.tool()
def add_employee(
    name: str,
    department: str,
    manager: str,
    annual_leave_balance: int = 25,
    sick_leave_balance: int = 10,
    force_create: bool = False
) -> str:
    """Add a new employee to the system with duplicate checking"""

    # Check for exact name match first
    existing_employee = get_employee_by_name(name)
    if existing_employee and not force_create:
        return (
            f"Employee with exact name '{name}' already exists:\n"
            f"ID: {existing_employee.employee_id}\n"
            f"Department: {existing_employee.department}\n"
            f"Manager: {existing_employee.manager}\n"
            "If you want to create a new employee anyway, call this function again with force_create=True"
        )

    # Check for similar names
    if not force_create:
        similar_employees = find_similar_employees(name, threshold=0.7)
        if similar_employees:
            result = f"Found employees with similar names to '{name}':\n"
            for emp in similar_employees[:3]:  # Show top 3 matches
                result += f"ID: {emp.employee_id} | Name: {emp.name} | Dept: {emp.department}\n"
            result += "\nDo you want to:\n"
            result += "#1. Use an existing employee above, or\n"
            result += "#2. Create new employee anyway by calling add_employee with force_create=True\n"
            result += "#3. Cancel and choose a different name"
            return result

    # Generate new employee ID
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT employee_id FROM employees WHERE employee_id LIKE 'EMP%' ORDER BY employee_id DESC LIMIT 1")
    last_id = cursor.fetchone()
    if last_id:
        next_num = int(last_id[0][3:]) + 1
    else:
        next_num = 1
    employee_id = f"EMP{next_num:03d}"

    # Insert new employee
    try:
        cursor.execute(
            '''
            INSERT INTO employees (employee_id, name, department, manager, annual_leave_balance, sick_leave_balance)
            VALUES (?, ?, ?, ?, ?, ?)
            ''',
            (employee_id, name, department, manager, annual_leave_balance, sick_leave_balance)
        )
        conn.commit()
        conn.close()
        return (
            f"New employee created successfully:\n"
            f"ID: {employee_id}\n"
            f"Name: {name}\n"
            f"Department: {department}\n"
            f"Manager: {manager}\n"
            f"Annual Leave Balance: {annual_leave_balance} days\n"
            f"Sick Leave Balance: {sick_leave_balance} days"
        )
    except Exception as e:
        conn.close()
        return f"Error creating employee: {str(e)}"


# Run the server
if __name__ == "__main__":
    # Initialize database when server starts
    init_database()
    mcp.run()

