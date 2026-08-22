from flask import Flask, render_template, request, redirect, url_for, flash
from database import (
    init_db,
    insert_student,
    get_students,
    get_student,
    update_student,
    delete_student,
)

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

init_db()


@app.route("/")
def index():
    students = get_students()
    return render_template("index.html", students=students)


@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()
        age = request.form.get("age", "").strip()

        if not name or not email or not course or not age:
            flash("All fields are required.", "error")
            return render_template("add_student.html")

        try:
            age = int(age)
        except ValueError:
            flash("Age must be a valid number.", "error")
            return render_template("add_student.html")

        if insert_student(name, email, course, age):
            flash("Student added successfully.", "success")
            return redirect(url_for("index"))

        flash("Email already exists.", "error")

    return render_template("add_student.html")


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    student = get_student(student_id)

    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()
        age = request.form.get("age", "").strip()

        if not name or not email or not course or not age:
            flash("All fields are required.", "error")
            return render_template("edit_student.html", student=student)

        try:
            age = int(age)
        except ValueError:
            flash("Age must be a valid number.", "error")
            return render_template("edit_student.html", student=student)

        if update_student(student_id, name, email, course, age):
            flash("Student updated successfully.", "success")
            return redirect(url_for("index"))

        flash("Email already exists.", "error")

    return render_template("edit_student.html", student=student)


@app.route("/delete/<int:student_id>", methods=["POST"])
def remove_student(student_id):
    if delete_student(student_id):
        flash("Student deleted successfully.", "success")
    else:
        flash("Student not found.", "error")

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
