# ============================================================
# 🎓 FastAPI Student Management System - MongoDB Atlas + MongoEngine
# pip install fastapi uvicorn mongoengine pymongo certifi
# ============================================================

import certifi
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mongoengine import connect, Document, IntField, StringField, FloatField

# ------------------------------------------------------------
# 🚀 FastAPI App
# ------------------------------------------------------------
app = FastAPI(title="Student Management System")

# ------------------------------------------------------------
# 🌐 MongoDB Atlas Connection
# ------------------------------------------------------------
#
'''
mongodb+srv://username:password@clustername.xxxxx.mongodb.net/student_db?retryWrites=true&w=majority
│              │        │        │                              │
│              │        │        │                              └── Database name
│              │        │        └──────────────────────────────── Cluster URL
│              │        └───────────────────────────────────────── Password
│              └────────────────────────────────────────────────── Username
└───────────────────────────────────────────────────────────────── MongoDB protocol
'''
MONGO_URL = "mongodb+srv://rohitsaireddy678_db_user:Rohit@1234@cluster0.6r5izda.mongodb.net/student_db?retryWrites=true&w=majority"
connect(host=MONGO_URL, tlsCAFile=certifi.where())

# ------------------------------------------------------------
# 🧱 MongoDB Model (Like SQLAlchemy Model)
# ------------------------------------------------------------
class StudentDB(Document):
    id = IntField(primary_key=True)
    name = StringField(required=True)
    age = IntField(required=True)
    course = StringField(required=True)
    marks = FloatField(required=True)

    meta = {
        "collection": "students"
    }

# ------------------------------------------------------------
# 🧾 Pydantic Schema
# ------------------------------------------------------------
class Student(BaseModel):
    id: int
    name: str
    age: int
    course: str
    marks: float

# ------------------------------------------------------------
# 🏠 Home Route
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Student Management System - FastAPI + MongoDB Atlas 🚀"}

# ------------------------------------------------------------
# ✅ 1. ADD STUDENT
# ------------------------------------------------------------
@app.post("/students")
def add_student(student: Student):

    # Check duplicate ID
    existing = StudentDB.objects(id=student.id).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="ID already exists"
        )

    new_student = StudentDB(
        id=student.id,
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )

    new_student.save()

    return {
        "message": "Student added successfully",
        "data": student
    }

# ------------------------------------------------------------
# ✅ 2. GET ALL STUDENTS
# ------------------------------------------------------------
@app.get("/students")
def get_students():

    students = StudentDB.objects()

    data = []

    for student in students:
        data.append({
            "id": student.id,
            "name": student.name,
            "age": student.age,
            "course": student.course,
            "marks": student.marks
        })

    return {
        "count": len(data),
        "data": data
    }

# ------------------------------------------------------------
# ✅ 3. GET STUDENT BY ID
# ------------------------------------------------------------
@app.get("/students/{student_id}")
def get_student(student_id: int):

    student = StudentDB.objects(id=student_id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "id": student.id,
        "name": student.name,
        "age": student.age,
        "course": student.course,
        "marks": student.marks
    }

# ------------------------------------------------------------
# ✅ 4. UPDATE STUDENT
# ------------------------------------------------------------
@app.put("/students/{student_id}")
def update_student(student_id: int, updated: Student):

    student = StudentDB.objects(id=student_id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student.name = updated.name
    student.age = updated.age
    student.course = updated.course
    student.marks = updated.marks

    student.save()

    return {
        "message": "Student updated successfully"
    }

# ------------------------------------------------------------
# ✅ 5. DELETE STUDENT
# ------------------------------------------------------------
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    student = StudentDB.objects(id=student_id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student.delete()

    return {
        "message": "Student deleted successfully"
    }
