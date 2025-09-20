-- Create the Employee table
CREATE TABLE employees (
    employee_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    role VARCHAR(50) NOT NULL
);

-- Create the Goals table
CREATE TABLE goals (
    goal_id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    manager_id INTEGER NOT NULL,
    description TEXT NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'Draft',
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id),
    FOREIGN KEY (manager_id) REFERENCES employees(employee_id)
);

-- Create the Tasks table
CREATE TABLE tasks (
    task_id SERIAL PRIMARY KEY,
    goal_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    description TEXT NOT NULL,
    is_approved BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (goal_id) REFERENCES goals(goal_id),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);

-- Create the Feedback table
CREATE TABLE feedback (
    feedback_id SERIAL PRIMARY KEY,
    goal_id INTEGER NOT NULL,
    manager_id INTEGER NOT NULL,
    feedback_text TEXT NOT NULL,
    feedback_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (goal_id) REFERENCES goals(goal_id),
    FOREIGN KEY (manager_id) REFERENCES employees(employee_id)
);