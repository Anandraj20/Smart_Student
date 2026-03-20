from flask import Flask, flash, render_template, request, redirect, url_for, session
from pymongo import MongoClient
from bson.objectid import ObjectId
from ml_model import predict_result


app = Flask(__name__)
app.secret_key = "eduacademy_secret_key"

# ---------------- MONGODB ----------------
client = MongoClient("mongodb://localhost:27017/")
db = client["eduacademy"]
users = db["users"]
print("✅ MongoDB connected")

# ---------------- WELCOME PAGE ----------------
@app.route("/")
def welcome():
    return render_template("welcome.html")

# ---------------- LOGIN PAGE ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form.get("role")
        username = request.form.get("username")
        password = request.form.get("password")
        dob = request.form.get("dob")  # may be None for admin

        # For admin login
        if role == "admin":
            user = users.find_one({
                "username": username,
                "password": password,
                "role": "admin"
            })
            if user:
                session.clear()
                session["admin"] = username
                return redirect(url_for("admin_dashboard"))
            else:
                return render_template("login.html", alert="Invalid Admin Credentials!")

        # For student login
        elif role == "student":
            if not dob:
                return render_template("login.html", alert="Please enter Date of Birth!")

            user = users.find_one({
                "username": username,
                "password": password,
                "dob": dob,
                "role": "student"
            })
            if user:
                session.clear()
                session["student"] = username
                return redirect(url_for("student_dashboard"))
            else:
                return render_template("login.html", alert="Invalid Student Credentials!")

    return render_template("login.html")

# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin-dashboard")
def admin_dashboard():
    if "admin" not in session:
        return redirect(url_for("login"))

    students = list(users.find({"role": "student"}))
    return render_template("admin_dashboard.html", students=students)

# ---------------- ADD STUDENT ----------------
@app.route("/add-student", methods=["POST"])
def add_student():
    if "admin" not in session:
        return redirect(url_for("login"))

    users.insert_one({
        "username": request.form["username"],
        "password": request.form["password"],
        "dob": request.form["dob"],
        "reg_no": request.form["reg_no"],
        "department": request.form["department"],
        "phone": request.form["phone"],
        "attendance": int(request.form.get("attendance", 0)),
        "internal_marks": int(request.form.get("internal_marks", 0)),
        "assignment_score": int(request.form.get("assignment_score", 0)),
        "role": "student"
    })

    flash("✅ Student Added Successfully")
    return redirect(url_for("admin_dashboard"))

# ---------------- EDIT STUDENT (SHOW PAGE) ----------------
@app.route("/edit-student/<id>")
def edit_student(id):
    if "admin" not in session:
        return redirect(url_for("login"))

    student = users.find_one({"_id": ObjectId(id)})
    return render_template("edit_student.html", student=student)

# ---------------- UPDATE STUDENT (SAVE DATA) ----------------
@app.route("/update-student/<id>", methods=["POST"])
def update_student(id):
    if "admin" not in session:
        return redirect("/")

    users.update_one(
        {"_id": ObjectId(id)},
        {"$set": {
            "username": request.form["username"],
            "dob": request.form["dob"],
            "password": request.form["password"],
            "reg_no": request.form["reg_no"],
            "department": request.form["department"],
            "phone": request.form["phone"],
            "attendance": int(request.form.get("attendance", 0)),
            "internal_marks": int(request.form.get("internal_marks", 0)),
            "assignment_score": int(request.form.get("assignment_score", 0)),
        }}
    )

    flash("✅ Student data has been updated successfully!")
    return redirect(url_for("edit_student", id=id))


# ---------------- DELETE STUDENT ----------------
@app.route("/delete-student/<id>")
def delete_student(id):
    if "admin" not in session:
        return redirect(url_for("login"))

    users.delete_one({"_id": ObjectId(id)})
    flash("✅ Student Deleted Successfully")
    return redirect(url_for("admin_dashboard"))


# ---------------- VIEW STUDENT ----------------
@app.route("/view-student/<id>")
def view_student(id):
    if "admin" not in session:
        flash("❌ You must be logged in as admin")
        return redirect(url_for("login"))

    student = users.find_one({"_id": ObjectId(id)})
    if not student:
        flash("❌ Student not found")
        return redirect(url_for("admin_dashboard"))

    # Build performance data for charts
    attendance = student.get("attendance", None)
    internal_marks = student.get("internal_marks", None)
    assignment_score = student.get("assignment_score", None)

    has_performance = (attendance is not None and internal_marks is not None and assignment_score is not None)

    prediction = None
    if has_performance:
        prediction = predict_result(attendance, internal_marks, assignment_score)

    return render_template(
        "view_student.html",
        student=student,
        has_performance=has_performance,
        attendance=attendance or 0,
        internal_marks=internal_marks or 0,
        assignment_score=assignment_score or 0,
        prediction=prediction
    )


# ---------------- STUDENT DASHBOARD ----------------
@app.route("/student-dashboard")
def student_dashboard():
    if "student" not in session:
        flash("❌ You must be logged in as student")
        return redirect(url_for("login"))

    student = users.find_one({"username": session["student"], "role": "student"})

    # Build performance data for charts
    attendance = student.get("attendance", None)
    internal_marks = student.get("internal_marks", None)
    assignment_score = student.get("assignment_score", None)

    has_performance = (attendance is not None and internal_marks is not None and assignment_score is not None)

    prediction = None
    if has_performance:
        prediction = predict_result(attendance, internal_marks, assignment_score)

    return render_template(
        "student_dashboard.html",
        student=student,
        has_performance=has_performance,
        attendance=attendance or 0,
        internal_marks=internal_marks or 0,
        assignment_score=assignment_score or 0,
        prediction=prediction
    )

# ---------------- FORGOT PASSWORD ----------------
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        role = request.form.get("role")
        username = request.form.get("username")
        dob = request.form.get("dob")
        new_password = request.form.get("new_password")

        if role == "admin":
            user = users.find_one({"username": username, "role": "admin"})
        else:
            user = users.find_one({"username": username, "dob": dob, "role": "student"})

        if user:
            users.update_one({"_id": user["_id"]}, {"$set": {"password": new_password}})
            flash("✅ Password Updated Successfully")
            return redirect(url_for("login"))

        flash("❌ User not found")
        return redirect(url_for("forgot_password"))

    return render_template("forgot_password.html")

# ---------------- NEW ADMIN ----------------
ADMIN_SECRET_KEY = "EDU@123"

@app.route("/new-admin", methods=["GET", "POST"])
def new_admin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        secret_key = request.form.get("secret_key")

        if secret_key != ADMIN_SECRET_KEY:
            flash("❌ Invalid Secret Key")
            return redirect(url_for("new_admin"))

        existing = users.find_one({"username": username, "role": "admin"})
        if existing:
            flash("❌ Admin already exists")
            return redirect(url_for("new_admin"))

        users.insert_one({
            "username": username,
            "password": password,
            "role": "admin"
        })
        flash("✅ New Admin Created Successfully")
        return redirect(url_for("login"))

    return render_template("new_admin.html")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
