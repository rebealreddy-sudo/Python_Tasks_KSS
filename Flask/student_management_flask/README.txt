STUDENT MANAGEMENT SYSTEM - FLASK

Project structure:
student_management_flask/
    app.py
    requirements.txt
    templates/
        base.html
        index.html
        add_student.html
        edit_student.html
    static/
        style.css

Run in Windows CMD from this folder:
    python -m venv venv
    venv\Scripts\activate
    python -m pip install -r requirements.txt
    python app.py

Open:
    http://127.0.0.1:5000

Features:
- Add student
- View all students
- Edit student
- Delete student

Fields: id, name, age, course, marks.
Storage: Python list (temporary; data clears when the server restarts).
