from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "student-record-management-secret"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


# ================= DATABASE =================

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            department TEXT,
            year TEXT,
            gender TEXT
        )
    """)

    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(students)").fetchall()
    ]

    required_columns = {
        "email": "TEXT",
        "phone": "TEXT",
        "department": "TEXT",
        "year": "TEXT",
        "gender": "TEXT"
    }

    for column, datatype in required_columns.items():
        if column not in columns:
            conn.execute(
                f"ALTER TABLE students ADD COLUMN {column} {datatype}"
            )

    conn.commit()
    conn.close()


# ================= DASHBOARD =================

@app.route("/")
def dashboard():

    conn = get_db()

    students = conn.execute("""
        SELECT * FROM students
        ORDER BY id DESC
        LIMIT 5
    """).fetchall()

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    cse_students = conn.execute(
        "SELECT COUNT(*) FROM students WHERE department='CSE'"
    ).fetchone()[0]

    it_students = conn.execute(
        "SELECT COUNT(*) FROM students WHERE department='IT'"
    ).fetchone()[0]

    ece_students = conn.execute(
        "SELECT COUNT(*) FROM students WHERE department='ECE'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        students=students,
        total_students=total_students,
        cse_students=cse_students,
        it_students=it_students,
        ece_students=ece_students
    )


# ================= STUDENTS =================

@app.route("/students")
def students():

    search = request.args.get("search", "").strip()

    conn = get_db()

    if search:

        students = conn.execute("""
            SELECT * FROM students
            WHERE roll_no LIKE ?
               OR name LIKE ?
               OR department LIKE ?
               OR email LIKE ?
            ORDER BY id DESC
        """, (
            f"%{search}%",
            f"%{search}%",
            f"%{search}%",
            f"%{search}%"
        )).fetchall()

    else:

        students = conn.execute("""
            SELECT * FROM students
            ORDER BY id DESC
        """).fetchall()

    conn.close()

    return render_template(
        "students.html",
        students=students,
        search=search
    )


# ================= ADD STUDENT =================

@app.route("/add", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        roll_no = request.form.get("roll_no", "").strip()
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        department = request.form.get("department", "").strip()
        year = request.form.get("year", "").strip()
        gender = request.form.get("gender", "").strip()

        # Old database has a required address column
        address = request.form.get("address", "").strip()

        if not roll_no or not name:
            flash("Roll Number and Full Name are required.", "error")
            return render_template(
                "add_student.html",
                form=request.form
            )

        conn = get_db()

        # Check duplicate roll number
        existing = conn.execute(
            "SELECT id FROM students WHERE roll_no = ?",
            (roll_no,)
        ).fetchone()

        if existing:
            conn.close()

            flash(
                "Roll Number already exists. Please enter a different Roll Number.",
                "error"
            )

            return render_template(
                "add_student.html",
                form=request.form
            )

        # Add student
        conn.execute("""
            INSERT INTO students
            (roll_no, name, email, phone, department, year, gender, address)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            roll_no,
            name,
            email,
            phone,
            department,
            year,
            gender,
            address
        ))

        conn.commit()
        conn.close()

        flash("Student added successfully!", "success")

        return redirect(url_for("students"))

    return render_template("add_student.html")

# ================= VIEW STUDENT =================

@app.route("/view/<int:student_id>")
def view_student(student_id):

    conn = get_db()

    student = conn.execute("""
        SELECT * FROM students
        WHERE id = ?
    """, (student_id,)).fetchone()

    conn.close()

    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("students"))

    return render_template(
        "view_student.html",
        student=student
    )


# ================= EDIT STUDENT =================

@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):

    conn = get_db()

    student = conn.execute("""
        SELECT * FROM students
        WHERE id = ?
    """, (student_id,)).fetchone()

    if student is None:
        conn.close()
        flash("Student not found.", "error")
        return redirect(url_for("students"))

    if request.method == "POST":

        roll_no = request.form.get("roll_no", "").strip()
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        department = request.form.get("department", "").strip()
        year = request.form.get("year", "").strip()
        gender = request.form.get("gender", "").strip()

        if not roll_no or not name:
            flash("Roll Number and Full Name are required.", "error")
            conn.close()

            return render_template(
                "edit_student.html",
                student=student
            )

        # Check if another student has the same roll number
        existing = conn.execute("""
            SELECT id FROM students
            WHERE roll_no = ? AND id != ?
        """, (roll_no, student_id)).fetchone()

        if existing:
            conn.close()

            flash(
                "Another student already uses this Roll Number.",
                "error"
            )

            return render_template(
                "edit_student.html",
                student=student
            )

        conn.execute("""
            UPDATE students
            SET roll_no = ?,
                name = ?,
                email = ?,
                phone = ?,
                department = ?,
                year = ?,
                gender = ?
            WHERE id = ?
        """, (
            roll_no,
            name,
            email,
            phone,
            department,
            year,
            gender,
            student_id
        ))

        conn.commit()
        conn.close()

        flash("Student details updated successfully!", "success")

        return redirect(
            url_for("view_student", student_id=student_id)
        )

    conn.close()

    return render_template(
        "edit_student.html",
        student=student
    )


# ================= DELETE STUDENT =================

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):

    conn = get_db()

    conn.execute("""
        DELETE FROM students
        WHERE id = ?
    """, (student_id,))

    conn.commit()
    conn.close()

    flash("Student deleted successfully.", "success")

    return redirect(url_for("students"))


# ================= RUN =================

if __name__ == "__main__":
    init_db()
    app.run(debug=True)