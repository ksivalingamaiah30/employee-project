from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector
import re
app = Flask(__name__)
app.secret_key = "secret"

# Database connection
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="siva@301",
        database="flaskdb"
    )

# -------- REGISTER --------
@app.route("/register", methods=["GET", "POST"])
def Register():
    if request.method == "POST":
        username= request.form["username"]
        password= request.form["password"]

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO users (username,password,role) VALUES (%s,%s,%s)",
            (username,password,"admin")
        )
        con.commit()
        con.close()
        return redirect("/view")

    return render_template("register.html")

# -------- LOGIN --------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        pwd = request.form["password"]

        con = get_db()
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                    (username, pwd))
        user = cur.fetchone()
        con.close()

        if user:
            session["admin"] = username
            return redirect("/dashboard")
        else:
            flash("Invalid username or password.", "danger")
            return redirect("/")
    return render_template("login.html")

# -------- DASHBOARD --------
@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect("/")
    return render_template("dashboard.html")

# -------- ADD EMPLOYEE --------
@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        data = (
            request.form["eid"],
            request.form["ename"],
            request.form["edept"],
            request.form["esalary"],
            request.form["ephone"]
        )

        con = get_db()
        cur = con.cursor()
        cur.execute("INSERT INTO employee VALUES (%s,%s,%s,%s,%s)", data)
        con.commit()
        con.close()
        return redirect("/view")

    return render_template("add_employee.html")

# -------- VIEW EMPLOYEES --------
@app.route("/view")
def view():
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM employee")
    employees = cur.fetchall()
    con.close()
    return render_template("view.html", employees=employees)

# -------- EDIT EMPLOYEE --------
@app.route("/edit/<eid>")
def edit(eid):
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM employee WHERE eid=%s", (eid,))
    emp= cur.fetchone()
    con.close()
    return render_template("edit.html", emp=emp)

# -------- UPDATE EMPLOYEE --------
@app.route("/update", methods=["POST"])
def update():
    data = (
        request.form["ename"],
        request.form["edept"],
        request.form["esalary"],
        request.form["ephone"],
        request.form["eid"]
    )

    con = get_db()
    cur = con.cursor()
    cur.execute(
        "UPDATE employee SET ename=%s, edept=%s, esalary=%s, ephone=%s WHERE eid=%s",
        data
    )
    con.commit()
    con.close()
    return redirect("/view")

# -------- DELETE EMPLOYEE --------
@app.route("/delete/<eid>")
def delete(eid):
    con = get_db()
    cur = con.cursor()
    cur.execute("DELETE FROM employee WHERE eid=%s", (eid,))
    con.commit()
    con.close()
    return redirect("/view")

# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
@app.route("/search", methods=["GET", "POST"])
def search():
    if request.method == "POST":
        name = request.form["name"]
        if not re.match("^[A-Za-z]+$", name):
            return "Invalid Input: Name must contain only letters."

        con = get_db()
        cur = con.cursor()
        query = "SELECT * FROM employee WHERE ename=%s"
        cur.execute(query, (name,))
        employee = cur.fetchall()
        con.close()
        return render_template("result.html", data=employee)
    else:
        return render_template("search.html")

if __name__ == "__main__":
    app.run(debug=True)