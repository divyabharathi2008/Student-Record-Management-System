from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Create database and table
conn = sqlite3.connect('student.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    name TEXT,
    department TEXT,
    year TEXT,
    phone TEXT
)
''')

conn.commit()
conn.close()

# Home page
@app.route('/')
def home():
    return render_template('index.html')

# Add student
@app.route('/add', methods=['POST'])
def add_student():

    student_id = request.form['student_id']
    name = request.form['name']
    department = request.form['department']
    year = request.form['year']
    phone = request.form['phone']

    conn = sqlite3.connect('student.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO students(student_id,name,department,year,phone) VALUES(?,?,?,?,?)",
        (student_id, name, department, year, phone)
    )

    conn.commit()
    conn.close()

    return redirect('/')

# View students
@app.route('/view')
def view_students():

    conn = sqlite3.connect('student.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()

    return render_template('view.html', students=students)

# Delete student
@app.route('/delete/<int:id>')
def delete_student(id):

    conn = sqlite3.connect('student.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect('/view')

if __name__ == '__main__':
    app.run(debug=True)