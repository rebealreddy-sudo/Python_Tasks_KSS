
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Temporary storage using Python list
students = []

# Student model
class Student(BaseModel):
    name: str
    age: int
    course: str
    marks: float


# 1. Home API
@app.get("/")
def home():
    return {"message": "Student Management System is Running"}


# 2. Add Student
@app.post("/students")
def add_student(student: Student):
    student_id = len(students) + 1

    new_student = {
        "id": student_id,
        "name": student.name,
        "age": student.age,
        "course": student.course,
        "marks": student.marks
    }

    students.append(new_student)

    return {
        "message": "Student added successfully",
        "student": new_student
    }


# 3. Get All Students
@app.get("/students")
def get_all_students():
    return students


# 4. Get Student By ID
@app.get("/students/{id}")
def get_student(id: int):
    for student in students:
        if student["id"] == id:
            return student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# 5. Update Student
@app.put("/students/{id}")
def update_student(id: int, student: Student):
    for existing_student in students:
        if existing_student["id"] == id:

            existing_student["name"] = student.name
            existing_student["age"] = student.age
            existing_student["course"] = student.course
            existing_student["marks"] = student.marks

            return {
                "message": "Student updated successfully",
                "student": existing_student
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# 6. Delete Student
@app.delete("/students/{id}")
def delete_student(id: int):
    for student in students:
        if student["id"] == id:
            students.remove(student)

            return {
                "message": "Student deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )
