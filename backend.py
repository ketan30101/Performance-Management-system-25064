import psycopg2
import pandas as pd
from datetime import datetime

# --- Database Connection ---
def get_db_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="Performance Management System ",
            user="postgres",
            password="123456"
        )
        return conn
    except psycopg2.Error as e:
        return f"Error connecting to database: {e}"

# --- Data Seeding Function ---
def seed_database():
    conn = get_db_connection()
    if isinstance(conn, str):
        return conn
    try:
        with conn.cursor() as cur:
            # Clear existing data to prevent duplicates
            cur.execute("TRUNCATE TABLE feedback, tasks, goals, employees RESTART IDENTITY;")
            
            # Insert Employees
            cur.execute("INSERT INTO employees (name, email, role) VALUES ('Alice Manager', 'alice.m@company.com', 'Manager') RETURNING employee_id;")
            manager_id = cur.fetchone()[0]
            cur.execute("INSERT INTO employees (name, email, role) VALUES ('Bob Employee', 'bob.e@company.com', 'Employee') RETURNING employee_id;")
            employee_id = cur.fetchone()[0]
            
            # Insert Goals
            cur.execute("INSERT INTO goals (employee_id, manager_id, description, due_date, status) VALUES (%s, %s, %s, %s, %s) RETURNING goal_id;",
                        (employee_id, manager_id, 'Complete Q3 Sales Report', datetime(2025, 9, 30), 'In Progress'))
            goal1_id = cur.fetchone()[0]
            cur.execute("INSERT INTO goals (employee_id, manager_id, description, due_date, status) VALUES (%s, %s, %s, %s, %s) RETURNING goal_id;",
                        (employee_id, manager_id, 'Plan Q4 Marketing Campaign', datetime(2025, 12, 15), 'Draft'))
            goal2_id = cur.fetchone()[0]
            
            # Insert Tasks
            cur.execute("INSERT INTO tasks (goal_id, employee_id, description, is_approved) VALUES (%s, %s, %s, TRUE);",
                        (goal1_id, employee_id, 'Gather sales data from all regions'))
            cur.execute("INSERT INTO tasks (goal_id, employee_id, description) VALUES (%s, %s, %s);",
                        (goal1_id, employee_id, 'Analyze key performance indicators'))
            
            # Insert Feedback
            cur.execute("INSERT INTO feedback (goal_id, manager_id, feedback_text) VALUES (%s, %s, %s);",
                        (goal1_id, manager_id, 'Good progress on data collection, keep it up!'))
            
            conn.commit()
        return "Database seeded successfully with sample data."
    except psycopg2.Error as e:
        conn.rollback()
        return f"Error seeding database: {e}"
    finally:
        if conn:
            conn.close()

# --- CRUD Operations for Employees ---
def create_employee(name, email, role):
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO employees (name, email, role) VALUES (%s, %s, %s);",
                (name, email, role)
            )
            conn.commit()
        return "Employee created successfully."
    except psycopg2.Error as e:
        return f"Error creating employee: {e}"
    finally:
        if conn: conn.close()

def get_employees():
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT employee_id, name, email, role FROM employees;")
            employees = cur.fetchall()
            return employees
    except psycopg2.Error as e:
        return f"Error fetching employees: {e}"
    finally:
        if conn: conn.close()

# --- CRUD Operations for Goals ---
def create_goal(employee_id, manager_id, description, due_date):
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO goals (employee_id, manager_id, description, due_date) VALUES (%s, %s, %s, %s);",
                (employee_id, manager_id, description, due_date)
            )
            conn.commit()
        return "Goal created successfully."
    except psycopg2.Error as e:
        return f"Error creating goal: {e}"
    finally:
        if conn: conn.close()

def get_goals_by_employee(employee_id):
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT goal_id, description, due_date, status, manager_id FROM goals WHERE employee_id = %s;",
                (employee_id,)
            )
            goals = cur.fetchall()
            return goals
    except psycopg2.Error as e:
        return f"Error fetching goals: {e}"
    finally:
        if conn: conn.close()

def update_goal_status(goal_id, status):
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE goals SET status = %s WHERE goal_id = %s;",
                (status, goal_id)
            )
            conn.commit()
        return "Goal status updated successfully."
    except psycopg2.Error as e:
        return f"Error updating goal status: {e}"
    finally:
        if conn: conn.close()

# --- CRUD Operations for Tasks ---
def create_task(goal_id, employee_id, description):
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (goal_id, employee_id, description) VALUES (%s, %s, %s);",
                (goal_id, employee_id, description)
            )
            conn.commit()
        return "Task created successfully."
    except psycopg2.Error as e:
        return f"Error creating task: {e}"
    finally:
        if conn: conn.close()

def get_tasks_by_goal(goal_id):
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT task_id, description, is_approved FROM tasks WHERE goal_id = %s;", (goal_id,))
            tasks = cur.fetchall()
            return tasks
    except psycopg2.Error as e:
        return f"Error fetching tasks: {e}"
    finally:
        if conn: conn.close()

def approve_task(task_id):
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE tasks SET is_approved = TRUE WHERE task_id = %s;", (task_id,))
            conn.commit()
        return "Task approved successfully."
    except psycopg2.Error as e:
        return f"Error approving task: {e}"
    finally:
        if conn: conn.close()

# --- CRUD Operations for Feedback ---
def create_feedback(goal_id, manager_id, feedback_text):
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO feedback (goal_id, manager_id, feedback_text) VALUES (%s, %s, %s);",
                (goal_id, manager_id, feedback_text)
            )
            conn.commit()
        return "Feedback created successfully."
    except psycopg2.Error as e:
        return f"Error creating feedback: {e}"
    finally:
        if conn: conn.close()

def get_feedback_by_goal(goal_id):
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT feedback_id, feedback_text, feedback_date, manager_id FROM feedback WHERE goal_id = %s;",
                (goal_id,)
            )
            feedback = cur.fetchall()
            return feedback
    except psycopg2.Error as e:
        return f"Error fetching feedback: {e}"
    finally:
        if conn: conn.close()

# --- Business Insights ---
def get_business_insights():
    conn = get_db_connection()
    if isinstance(conn, str): return conn
    try:
        with conn.cursor() as cur:
            # Total employees
            cur.execute("SELECT COUNT(*) FROM employees;")
            total_employees = cur.fetchone()[0]

            # Total goals
            cur.execute("SELECT COUNT(*) FROM goals;")
            total_goals = cur.fetchone()[0]

            # Goal status distribution
            cur.execute("SELECT status, COUNT(*) FROM goals GROUP BY status;")
            goal_status_counts = cur.fetchall()
            goal_status_df = pd.DataFrame(goal_status_counts, columns=['Status', 'Count'])

            # Average tasks per goal
            cur.execute("SELECT AVG(task_count) FROM (SELECT COUNT(*) AS task_count FROM tasks GROUP BY goal_id) AS subquery;")
            avg_tasks_per_goal = cur.fetchone()[0]

            # Employee with most goals
            cur.execute("SELECT E.name, COUNT(G.goal_id) AS goal_count FROM employees E JOIN goals G ON E.employee_id = G.employee_id GROUP BY E.name ORDER BY goal_count DESC LIMIT 1;")
            employee_with_most_goals = cur.fetchone()

            # Employee with least goals
            cur.execute("SELECT E.name, COUNT(G.goal_id) AS goal_count FROM employees E JOIN goals G ON E.employee_id = G.employee_id GROUP BY E.name ORDER BY goal_count ASC LIMIT 1;")
            employee_with_least_goals = cur.fetchone()

        return {
            "total_employees": total_employees,
            "total_goals": total_goals,
            "goal_status_df": goal_status_df,
            "avg_tasks_per_goal": avg_tasks_per_goal,
            "employee_with_most_goals": employee_with_most_goals,
            "employee_with_least_goals": employee_with_least_goals
        }
    except psycopg2.Error as e:
        return f"Error fetching insights: {e}"
    finally:
        if conn: conn.close()