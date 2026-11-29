from flask import Flask, jsonify, render_template, request, redirect, url_for, session

from db_config import get_database_connection

app = Flask(__name__)
app.secret_key = "Student@TaskManager"  # Set a secret key for session management


# Route for the login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        connection = get_database_connection()
        cursor = connection.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE username = %s AND password = %s",
            (username, password),
        )
        user = cursor.fetchone()
        cursor.close()
        connection.close()

        # Check if the username and password are correct
        if user:
            session["user_id"] = user[0]
            session["username"] = user[1]
            session["full_name"] = user[3]  # Store the full name in the session
            return redirect(url_for("home"))
        else:
            error_message = "Invalid username or password. Please try again."
            return render_template("login.html", error=error_message)
    return render_template("login.html")


@app.route("/logout")
def logout():

    # Clear the session data to log out the user
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))

    # create a connection to the database
    connection = get_database_connection()

    # create a cursor to execute SQL queries
    cursor = connection.cursor()

    # SQL query to count the number of students in the database
    query = """select count(*) from students"""

    # execute the query and fetch the result
    cursor.execute(query)

    # fetch the count of students from the result
    total_students = cursor.fetchone()[0]

    # fetch the count of courses
    cursor.execute("SELECT COUNT(*) FROM student_tasks")
    total_assigned_tasks = cursor.fetchone()[0]

    # fetch the count of tasks
    cursor.execute("SELECT COUNT(*) FROM tasks")
    total_tasks = cursor.fetchone()[0]

    # fetch the count of attendance records
    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance_records = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        total_students=total_students,
        total_assigned_tasks=total_assigned_tasks,
        total_tasks=total_tasks,
        total_attendance_records=total_attendance_records,
    )


@app.route("/add_student/", methods=["GET", "POST"])
def add_student():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        # Get the form data
        fname = request.form["fname"]
        lname = request.form["lname"]
        gender = request.form["gender"]
        mobile = request.form["mobile"]
        course = request.form["course"]
        email = request.form["email"]

        # SQL query to insert a new student into the database
        query = """INSERT INTO students (first_name, last_name, gender, mobile_no, cource_name, email, admission_date) VALUES (%s, %s, %s, %s, %s, %s, CURDATE())"""

        cursor.execute(query, (fname, lname, gender, mobile, course, email))
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("students"))

    return render_template("add_student.html")


@app.route("/update_student/<int:student_id>", methods=["GET", "POST"])
def update_student(student_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    # create a connection to the database
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":

        # Get the form data
        fname = request.form["fname"]
        lname = request.form["lname"]
        gender = request.form["gender"]
        mobile = request.form["mobile"]
        course = request.form["course"]
        email = request.form["email"]

        # SQL query to update the student record in the database
        query = """UPDATE students SET first_name=%s, last_name=%s, gender=%s, mobile_no=%s, cource_name=%s, email=%s WHERE student_id=%s"""

        cursor.execute(query, (fname, lname, gender, mobile, course, email, student_id))
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("students"))

    # Fetch the existing student data
    cursor.execute("SELECT * FROM students WHERE student_id = %s", (student_id,))
    student = cursor.fetchone()
    cursor.close()
    connection.close()

    return render_template("update_student.html", student=student)


# delete student
@app.route("/delete_student/<int:student_id>", methods=["GET", "POST"])
def delete_student(student_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    # connection to the database
    connection = get_database_connection()
    cursor = connection.cursor()

    # delete the student record from the databaset
    cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))

    # save the changes to the database
    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("students"))


@app.route("/students")
def students():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY student_id DESC
    """)

    studentlist = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("student.html", student=studentlist)


# attendance
@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        student_id = request.form["student_id"]
        attendance_status = request.form["attendance_status"]
        attendance_date = request.form["attendance_date"]
        remark = request.form["remarks"]

        # SQL query to insert attendance record into the database
        query = """INSERT INTO attendance (student_id, attendance_status, attendance_date, remark) VALUES (%s, %s, %s, %s)"""

        cursor.execute(query, (student_id, attendance_status, attendance_date, remark))
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("attendance"))

    # Fetch the list of students for the dropdown
    cursor.execute(
        "SELECT student_id, first_name, last_name FROM students ORDER BY first_name ASC"
    )
    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("attendance.html", students=students)


# attendance report
@app.route("/attendance_report")
def attendance_report():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # SQL query to fetch attendance records along with student details
    query = """SELECT a.attendance_id, a.student_id, s.first_name, s.last_name, s.cource_name, a.attendance_date, a.attendance_status, a.remark FROM attendance a JOIN students s ON a.student_id = s.student_id ORDER BY a.attendance_id DESC """

    cursor.execute(query)
    attendances = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("attendance_report.html", attendances=attendances)


@app.route("/add_task", methods=["GET", "POST"])
def add_task():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        # Get the form data
        task_name = request.form["task_name"]
        task_description = request.form["task_description"]
        due_date = request.form["due_date"]
        maximum_marks = request.form["maximum_marks"]

        # SQL query to insert a new task into the database
        query = """INSERT INTO tasks (task_name, task_description, due_date, maximum_marks) VALUES (%s, %s, %s, %s)"""

        cursor.execute(query, (task_name, task_description, due_date, maximum_marks))
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("tasks"))

    return render_template("add_task.html")


@app.route("/tasks")
def tasks():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""SELECT *FROM tasks ORDER BY task_id DESC """)

    tasklist = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("task.html", tasks=tasklist)


@app.route("/assign_task", methods=["GET", "POST"])
def assign_task():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        # Get the form data
        student_id = request.form["student_id"]
        task_id = request.form["task_id"]
        submission_status = request.form["submission_status"]
        marks_obtained = request.form["marks_obtained"]
        remarks = request.form["remarks"]

        # SQL query to insert an assignment record into the database
        query = """INSERT INTO student_tasks (student_id, task_id, submission_status, marks_obtained, remarks, submission_date) VALUES (%s, %s, %s, %s, %s, CURDATE())"""

        cursor.execute(
            query, (student_id, task_id, submission_status, marks_obtained, remarks)
        )
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("student_tasks"))

    # Fetch the list of students and tasks for the dropdowns
    cursor.execute(
        "SELECT student_id, first_name, last_name FROM students ORDER BY first_name ASC"
    )
    students = cursor.fetchall()

    cursor.execute("SELECT task_id, task_name FROM tasks ORDER BY task_name ASC")
    tasks = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("assign_task.html", students=students, tasks=tasks)


@app.route("/student_tasks")
def student_tasks():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # SQL query to fetch assignment records along with student and task details
    query = """SELECT s.first_name, s.last_name,a.student_task_id, a.student_id, a.submission_date, a.task_id,  a.submission_status, a.marks_obtained, a.remarks , t.task_name,t.maximum_marks FROM student_tasks a JOIN students s ON a.student_id = s.student_id JOIN tasks t ON a.task_id = t.task_id ORDER BY a.student_task_id DESC """

    cursor.execute(query)
    assignments = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template("student_task.html", tasks=assignments)


@app.route("/attendance_summary")
def attendance_summary():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # SQL query to fetch attendance summary records
    query = """SELECT attendance_date,count(attendance_id) as total_records,sum(CASE WHEN attendance_status = 'Present' THEN 1 ELSE 0 END) as present_count,sum(CASE WHEN attendance_status = 'Absent' THEN 1 ELSE 0 END) as absent_count,sum(CASE WHEN attendance_status = 'Leave' THEN 1 ELSE 0 END) as leave_count FROM attendance GROUP BY attendance_date ORDER BY attendance_date DESC """

    cursor.execute(query)
    attendance_summary = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template(
        "attendance_summary.html", attendance_summary=attendance_summary
    )


@app.route("/student_performance_report")
def student_performance():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # SQL query to fetch student performance records
    query = """SELECT s.student_id, s.first_name, s.last_name, s.cource_name, COUNT(st.student_task_id) AS total_tasks, SUM(st.marks_obtained) AS total_marks, AVG(st.marks_obtained) AS average_marks, SUM(CASE WHEN st.submission_status = 'Submitted' THEN 1 ELSE 0 END) AS submitted_tasks FROM students s LEFT JOIN student_tasks st ON s.student_id = st.student_id GROUP BY s.student_id, s.first_name, s.last_name, s.cource_name ORDER BY total_marks DESC"""

    cursor.execute(query)
    students = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template("student_performance.html", students=students)


if __name__ == "__main__":
    app.run(debug=True)
