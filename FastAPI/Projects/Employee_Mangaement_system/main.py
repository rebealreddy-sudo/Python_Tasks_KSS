from datetime import date
from decimal import Decimal
from typing import Optional, Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

# ---------------- MySQL connection URL ----------------
# Format: mysql+pymysql://<user>:<password>@<host>:<port>/<database>
# If your password has special characters (@, #, /), URL-encode them (@ -> %40).
DATABASE_URL = "mysql+pymysql://root:root@localhost:3306/employee"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
app = FastAPI(title="Employee Management System")


# ---------------- Request models ----------------
class EmployeeIn(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    designation: Optional[str] = None
    salary: Decimal = Field(gt=0)
    department_id: Optional[int] = None


class AttendanceIn(BaseModel):
    status: Literal["PRESENT", "ABSENT", "LEAVE"] = "PRESENT"


def rows(result):
    return [dict(r) for r in result.mappings().all()]


def employee_exists(conn, emp_id: int):
    found = conn.execute(
        text("SELECT 1 FROM employees WHERE employee_id = :id"), {"id": emp_id}
    ).first()
    if not found:
        raise HTTPException(404, "Employee not found")


# ---------------- 1) POST /employees ----------------
@app.post("/employees", status_code=201)
def add_employee(emp: EmployeeIn):
    try:
        with engine.begin() as conn:
            res = conn.execute(
                text(
                    """INSERT INTO employees
                       (name, email, phone, designation, salary, department_id)
                       VALUES (:name, :email, :phone, :designation, :salary, :department_id)"""
                ),
                emp.model_dump(),
            )
            return {"message": "Employee added", "employee_id": res.lastrowid}
    except IntegrityError:
        raise HTTPException(400, "Duplicate email or invalid department_id")


# ---------------- 2) GET /employees ----------------
@app.get("/employees")
def get_all_employees():
    with engine.connect() as conn:
        return rows(conn.execute(text(
            """SELECT e.employee_id, e.name, e.email, e.phone, e.designation,
                      e.salary, e.hire_date, d.name AS department
               FROM employees e
               LEFT JOIN departments d ON e.department_id = d.department_id"""
        )))


# ---------------- 6) GET /employees/department/{name} ----------------
@app.get("/employees/department/{name}")
def get_employees_by_department(name: str):
    with engine.connect() as conn:
        return rows(conn.execute(text(
            """SELECT e.employee_id, e.name, e.email, e.designation, e.salary,
                      d.name AS department
               FROM employees e
               JOIN departments d ON e.department_id = d.department_id
               WHERE d.name = :name"""
        ), {"name": name}))


# ---------------- 3) GET /employees/{id} ----------------
@app.get("/employees/{id}")
def get_employee(id: int):
    with engine.connect() as conn:
        data = rows(conn.execute(text(
            """SELECT e.*, d.name AS department
               FROM employees e
               LEFT JOIN departments d ON e.department_id = d.department_id
               WHERE e.employee_id = :id"""
        ), {"id": id}))
    if not data:
        raise HTTPException(404, "Employee not found")
    return data[0]


# ---------------- 4) PUT /employees/{id} ----------------
@app.put("/employees/{id}")
def update_employee(id: int, emp: EmployeeIn):
    try:
        with engine.begin() as conn:
            employee_exists(conn, id)
            conn.execute(text(
                """UPDATE employees
                   SET name=:name, email=:email, phone=:phone, designation=:designation,
                       salary=:salary, department_id=:department_id
                   WHERE employee_id=:id"""
            ), {**emp.model_dump(), "id": id})
        return {"message": "Employee updated"}
    except IntegrityError:
        raise HTTPException(400, "Duplicate email or invalid department_id")


# ---------------- 5) DELETE /employees/{id} ----------------
@app.delete("/employees/{id}")
def delete_employee(id: int):
    with engine.begin() as conn:
        employee_exists(conn, id)
        conn.execute(text("DELETE FROM employees WHERE employee_id = :id"), {"id": id})
    return {"message": "Employee deleted"}


# ---------------- 7) POST /attendance/{id} ----------------
@app.post("/attendance/{id}")
def mark_attendance(id: int, body: AttendanceIn):
    with engine.begin() as conn:
        employee_exists(conn, id)
        conn.execute(text(
            """INSERT INTO attendance (employee_id, attendance_date, status)
               VALUES (:id, CURDATE(), :status)
               ON DUPLICATE KEY UPDATE status = VALUES(status)"""
        ), {"id": id, "status": body.status})
    return {"message": f"Attendance marked as {body.status}", "date": str(date.today())}


# ---------------- 8) GET /attendance ----------------
@app.get("/attendance")
def get_attendance():
    with engine.connect() as conn:
        return rows(conn.execute(text(
            """SELECT a.attendance_id, e.employee_id, e.name, a.attendance_date, a.status
               FROM attendance a
               JOIN employees e ON a.employee_id = e.employee_id
               ORDER BY a.attendance_date DESC, e.name"""
        )))


# ---------------- 9) GET /high-salary-employees ----------------
@app.get("/high-salary-employees")
def high_salary_employees(min_salary: float = 50000):
    with engine.connect() as conn:
        return rows(conn.execute(text(
            """SELECT employee_id, name, designation, salary
               FROM employees WHERE salary > :min ORDER BY salary DESC"""
        ), {"min": min_salary}))


# ---------------- 10) GET /search-employee/{name} ----------------
@app.get("/search-employee/{name}")
def search_employee(name: str):
    with engine.connect() as conn:
        return rows(conn.execute(text(
            """SELECT employee_id, name, email, designation, salary
               FROM employees WHERE name LIKE CONCAT('%', :name, '%')"""
        ), {"name": name}))
