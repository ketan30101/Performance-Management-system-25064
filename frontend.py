import streamlit as st
import pandas as pd
import backend as db
import plotly.express as px

st.set_page_config(layout="wide")

# --- Helper Functions ---
def get_employee_options():
    employees = db.get_employees()
    if isinstance(employees, str):
        st.error(employees)
        return []
    return {f"{emp[1]} ({emp[2]})": emp[0] for emp in employees}

def display_goals_and_tasks(employee_id):
    goals = db.get_goals_by_employee(employee_id)
    if isinstance(goals, str):
        st.error(goals)
        return
    
    if goals:
        for goal in goals:
            goal_id, description, due_date, status, manager_id = goal
            st.subheader(f"Goal: {description}")
            st.write(f"Due Date: {due_date} | Status: {status}")
            
            # Display tasks for this goal
            tasks = db.get_tasks_by_goal(goal_id)
            if isinstance(tasks, str):
                st.error(tasks)
                return
            
            if tasks:
                st.markdown("##### Tasks:")
                tasks_df = pd.DataFrame(tasks, columns=['ID', 'Description', 'Approved'])
                st.dataframe(tasks_df)
                
                # Option to approve tasks (for managers)
                st.markdown("###### Approve Task (Manager Only)")
                task_to_approve = st.selectbox(
                    "Select a task to approve:", 
                    options=[task[0] for task in tasks]
                )
                if st.button(f"Approve Task {task_to_approve}"):
                    result = db.approve_task(task_to_approve)
                    st.success(result)
            
            # Display feedback for this goal
            feedback_list = db.get_feedback_by_goal(goal_id)
            if isinstance(feedback_list, str):
                st.error(feedback_list)
                return
            
            if feedback_list:
                st.markdown("##### Feedback:")
                for feedback in feedback_list:
                    st.info(f"Feedback from Manager {feedback[3]}: {feedback[1]} on {feedback[2]}")
    else:
        st.info("No goals found for this employee.")

# --- Streamlit UI ---
st.title("Performance Management System 📊")
st.markdown("---")

menu = st.sidebar.radio("Navigation", ["Home", "Goal & Task Setting", "Progress Tracking", "Feedback", "Reporting", "Business Insights"])

if menu == "Home":
    st.header("Welcome to the PMS Dashboard")
    st.write("Use the navigation menu on the left to get started.")
    st.subheader("Seed Database with Sample Data")
    if st.button("Populate Database"):
        result = db.seed_database()
        if "successfully" in result:
            st.success(result)
        else:
            st.error(result)
    
    st.markdown("---")
    st.subheader("Add New Employee")
    with st.form("new_employee_form"):
        name = st.text_input("Employee Name")
        email = st.text_input("Employee Email")
        role = st.selectbox("Role", ["Manager", "Employee"])
        submitted = st.form_submit_button("Add Employee")
        if submitted:
            result = db.create_employee(name, email, role)
            st.success(result)
            st.experimental_rerun()

elif menu == "Goal & Task Setting":
    st.header("🎯 Goal & Task Management")
    st.markdown("---")
    
    st.subheader("Set a New Goal")
    with st.form("new_goal_form"):
        employee_options = get_employee_options()
        employee_name = st.selectbox("Select Employee:", list(employee_options.keys()))
        manager_name = st.selectbox("Select Manager:", list(employee_options.keys()))
        
        goal_description = st.text_area("Goal Description")
        due_date = st.date_input("Due Date")
        
        submitted = st.form_submit_button("Set Goal")
        if submitted:
            employee_id = employee_options[employee_name]
            manager_id = employee_options[manager_name]
            result = db.create_goal(employee_id, manager_id, goal_description, due_date)
            st.success(result)

    st.subheader("Log a New Task")
    with st.form("new_task_form"):
        employee_options = get_employee_options()
        employee_name = st.selectbox("Select Employee for Task:", list(employee_options.keys()))
        
        if employee_name:
            employee_id = employee_options[employee_name]
            goals_for_employee = db.get_goals_by_employee(employee_id)
            
            if goals_for_employee:
                goal_options = {goal[1]: goal[0] for goal in goals_for_employee}
                goal_description_selected = st.selectbox("Select Goal:", list(goal_options.keys()))
                task_description = st.text_area("Task Description")
                
                submitted = st.form_submit_button("Log Task")
                if submitted:
                    goal_id = goal_options[goal_description_selected]
                    result = db.create_task(goal_id, employee_id, task_description)
                    st.success(result)
            else:
                st.warning("No goals found for this employee.")
            
elif menu == "Progress Tracking":
    st.header("📈 Progress Tracking")
    st.markdown("---")
    
    employee_options = get_employee_options()
    employee_name = st.selectbox("Select Employee:", list(employee_options.keys()))
    
    if employee_name:
        employee_id = employee_options[employee_name]
        goals = db.get_goals_by_employee(employee_id)
        
        if goals:
            st.subheader("Update Goal Status (Manager Only)")
            goal_options = {goal[1]: goal[0] for goal in goals}
            goal_to_update = st.selectbox("Select Goal to Update:", list(goal_options.keys()))
            new_status = st.selectbox("New Status:", ['Draft', 'In Progress', 'Completed', 'Cancelled'])
            
            if st.button("Update Status"):
                goal_id = goal_options[goal_to_update]
                result = db.update_goal_status(goal_id, new_status)
                st.success(result)
                st.experimental_rerun()
            
            st.markdown("---")
            st.subheader("Current Goals & Tasks")
            display_goals_and_tasks(employee_id)
            
        else:
            st.warning("No goals found for this employee.")
            
elif menu == "Feedback":
    st.header("📝 Provide Feedback")
    st.markdown("---")
    
    st.subheader("Add Feedback for a Goal")
    employee_options = get_employee_options()
    employee_name = st.selectbox("Select Employee:", list(employee_options.keys()))
    
    if employee_name:
        employee_id = employee_options[employee_name]
        goals_for_employee = db.get_goals_by_employee(employee_id)
        
        if goals_for_employee:
            goal_options = {goal[1]: goal[0] for goal in goals_for_employee}
            goal_selected = st.selectbox("Select Goal:", list(goal_options.keys()))
            manager_name = st.selectbox("Select Manager Giving Feedback:", list(employee_options.keys()))
            feedback_text = st.text_area("Feedback")
            
            if st.button("Submit Feedback"):
                goal_id = goal_options[goal_selected]
                manager_id = employee_options[manager_name]
                result = db.create_feedback(goal_id, manager_id, feedback_text)
                st.success(result)
        else:
            st.warning("No goals found for this employee.")
            
elif menu == "Reporting":
    st.header("📃 Performance History Report")
    st.markdown("---")
    
    employee_options = get_employee_options()
    employee_name = st.selectbox("Select Employee to View Report:", list(employee_options.keys()))
    
    if employee_name:
        employee_id = employee_options[employee_name]
        st.subheader(f"Performance History for {employee_name}")
        display_goals_and_tasks(employee_id)

elif menu == "Business Insights":
    st.header("📈 Business Insights")
    st.markdown("---")
    
    insights = db.get_business_insights()
    if isinstance(insights, str):
        st.error(insights)
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Employees", insights['total_employees'])
        col2.metric("Total Goals", insights['total_goals'])
        if insights['avg_tasks_per_goal'] is not None:
            col3.metric("Avg Tasks per Goal", f"{insights['avg_tasks_per_goal']:.2f}")

        st.subheader("Goal Status Distribution")
        fig = px.pie(insights['goal_status_df'], values='Count', names='Status', title='Distribution of Goal Status')
        st.plotly_chart(fig)

        st.markdown("---")
        st.subheader("Performance Highlights")
        if insights['employee_with_most_goals']:
            st.write(f"**Employee with the most goals:** {insights['employee_with_most_goals'][0]} (with {insights['employee_with_most_goals'][1]} goals)")
        if insights['employee_with_least_goals']:
            st.write(f"**Employee with the least goals:** {insights['employee_with_least_goals'][0]} (with {insights['employee_with_least_goals'][1]} goals)")