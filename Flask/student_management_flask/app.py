from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

# Temporary student storage
students = []
next_id = 1


# HOME PAGE + SEARCH
@app.route("/")
def home():

    search = request.args.get("search", "").strip().lower()

    if search:
        filtered_students = [
            student for student in students
            if search in student["name"].lower()
            or search in student["course"].lower()
            or search in str(student["id"])
        ]
    else:
        filtered_students = students

    return render_template(
        "index.html",
        students=filtered_students,
        search=search
    )


# ADD STUDENT
@app.route("/add", methods=["GET", "POST"])
def add_student():
    global next_id

    if request.method == "POST":

        student = {
            "id": next_id,
            "name": request.form["name"].strip(),
            "age": int(request.form["age"]),
            "course": request.form["course"].strip(),
            "marks": float(request.form["marks"])
        }

        students.append(student)
        next_id += 1

        flash("Student added successfully!")
        return redirect(url_for("home"))

    return render_template("add_student.html")


# EDIT STUDENT
@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):

    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        flash("Student not found!")
        return redirect(url_for("home"))

    if request.method == "POST":

        student["name"] = request.form["name"].strip()
        student["age"] = int(request.form["age"])
        student["course"] = request.form["course"].strip()
        student["marks"] = float(request.form["marks"])

        flash("Student updated successfully!")
        return redirect(url_for("home"))

    return render_template(
        "edit_student.html",
        student=student
    )


# DELETE STUDENT
@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):

    global students

    students = [
        s for s in students
        if s["id"] != student_id
    ]

    flash("Student deleted successfully!")
    return redirect(url_for("home"))


# RUN APPLICATION
if __name__ == "__main__":
    app.run(debug=True)