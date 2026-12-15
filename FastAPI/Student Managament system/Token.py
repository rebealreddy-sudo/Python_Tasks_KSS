# ============================================================
# FastAPI Student Management System + JWT Authentication
# ============================================================
# Install required packages:
#   pip install fastapi uvicorn python-jose
#
# Run server:
#   uvicorn main:app --reload
#
# Swagger docs:
#   http://127.0.0.1:8000/docs
# ============================================================

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import List

# Create FastAPI application
app = FastAPI()


# ============================================================
# JWT CONFIGURATION
# ============================================================

# SECRET_KEY is used to sign the token.
# If it changes, all old tokens become invalid.
SECRET_KEY = "mysecretkey"

# HS256 = most commonly used JWT algorithm
ALGORITHM = "HS256"

# How long a token stays valid
ACCESS_TOKEN_EXPIRE = timedelta(minutes=5)


# ============================================================
# Pydantic Models
# ============================================================

# Create Student model with required fields
class Student(BaseModel):
    id: int
    name: str
    age: int
    course: str
    marks: int


# Model for login request
class Login(BaseModel):
    username: str
    password: str


# Create an empty list to store student records
# Data is lost when the server restarts
students: List[Student] = []


# ============================================================
# CREATE JWT TOKEN
# ============================================================

def create_access_token(data: dict):
    # Copy incoming data
    to_encode = data.copy()

    # Create expiry time
    expire = datetime.utcnow() + ACCESS_TOKEN_EXPIRE

    # Add expiry into payload
    to_encode.update({"exp": expire})

    # Generate encoded JWT token
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


# ============================================================
# TOKEN VALIDATION
# ============================================================

# Reads the "Authorization: Bearer <token>" header automatically
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        # jwt.decode() checks the secret key, algorithm and expiry time
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # Extract username from the token
        username = payload.get("sub")

        # Check username exists
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        return username

    except JWTError:
        # Token expired, wrong secret key or invalid token
        raise HTTPException(status_code=401, detail="Token expired or invalid")


# ============================================================
# HOME API (public)
# ============================================================

# Home API - Display welcome message
@app.get("/")
def home():
    return {"message": "Welcome to Student Management System"}


# ============================================================
# LOGIN API (public)
# ============================================================

# POST API - Login and get JWT token
@app.post("/login")
def login(user: Login):
    # Dummy login: username = admin, password = admin123
    if user.username != "admin" or user.password != "admin123":
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    # Create token with username ("sub" = subject/user)
    access_token = create_access_token(data={"sub": user.username})

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": "5 minutes"
    }


# ============================================================
# PROTECTED STUDENT APIs (token required)
# ============================================================

# POST API - Add a new student
@app.post("/students")
def create_student(
    student: Student,
    user: str = Depends(verify_token)
):
    # Check duplicate ID
    for existing in students:
        if existing.id == student.id:
            raise HTTPException(status_code=400, detail="ID already exists")

    # Add student details to the list
    students.append(student)

    # Return success message and student data
    return {"message": "Student added successfully", "data": student}


# GET API - Get all students
@app.get("/students")
def get_students(user: str = Depends(verify_token)):
    # Return all student records
    return students


# GET API - Get student by ID
@app.get("/students/{student_id}")
def get_student(
    student_id: int,
    user: str = Depends(verify_token)
):
    # Search for the student using ID
    for student in students:
        if student.id == student_id:
            return student

    # Return error if student is not found
    raise HTTPException(status_code=404, detail="Student not found")


# PUT API - Update student details
@app.put("/students/{student_id}")
def update_student(
    student_id: int,
    updated_student: Student,
    user: str = Depends(verify_token)
):
    # Search for the student using ID
    for index, student in enumerate(students):
        if student.id == student_id:

            # Replace old student details with new details
            students[index] = updated_student

            # Return success message and updated data
            return {"message": "Updated successfully", "data": updated_student}

    # Return error if student is not found
    raise HTTPException(status_code=404, detail="Student not found")


# DELETE API - Delete a student
@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    user: str = Depends(verify_token)
):
    # Search for the student using ID
    for index, student in enumerate(students):
        if student.id == student_id:

            # Remove student from the list
            deleted = students.pop(index)

            # Return success message and deleted data
            return {"message": "Deleted successfully", "data": deleted}

    # Return error if student is not found
    raise HTTPException(status_code=404, detail="Student not found")
