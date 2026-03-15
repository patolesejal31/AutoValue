from flask import Flask, render_template, request, redirect, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "autovalue_secret"


# ---------- USER DATABASE ----------

def get_user_db():
    conn = sqlite3.connect("autovalue.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------- CITY DATABASE MAP ----------

city_databases = {
    "mumbai": ("autovalue_mumbai.db", "cars_mumbai"),
    "pune": ("autovalue_pune.db", "cars_pune"),
    "newdelhi": ("autovalue_newdelhi.db", "cars_newdelhi"),
    "delhincr": ("autovalue_delhincr.db", "cars_delhincr"),
    "bangalore": ("autovalue_bangalore.db", "cars_bangalore")
}


# ---------------- FORGOT PASSWORD ----------------

@app.route("/forgot", methods=["GET","POST"])
def forgot():

    if request.method == "POST":

        username = request.form["username"]

        conn = get_user_db()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cursor.fetchone()

        if not user:
            flash("User not found.", "error")
            return redirect("/forgot")

        session["reset_user"] = username
        return redirect("/reset")

    return render_template("forgot.html")


# ---------------- RESET PASSWORD ----------------

@app.route("/reset", methods=["GET","POST"])
def reset():

    if request.method == "POST":

        password = request.form["password"]
        confirm = request.form["confirm"]

        if password != confirm:
            flash("Passwords do not match.", "error")
            return redirect("/reset")

        conn = get_user_db()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE users SET password=? WHERE username=?",
            (password, session["reset_user"])
        )

        conn.commit()
        conn.close()

        flash("Password updated successfully.", "success")
        return redirect("/")

    return render_template("reset.html")


# ---------------- LOGIN ----------------

@app.route("/", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_user_db()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cursor.fetchone()

        if not user:
            flash("User not found. Please sign up first.", "error")
            return redirect("/")

        if user["password"] != password:
            flash("Incorrect password.", "error")
            return redirect("/")

        session["user"] = username
        flash("Login successful!", "success")

        return redirect("/dashboard")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        flash("Please login first.", "error")
        return redirect("/")

    city = request.args.get("city", "all")
    cars = []

    # -------- SINGLE CITY --------

    if city != "all":

        db, table = city_databases[city]

        conn = sqlite3.connect(db)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(f"SELECT * FROM {table}")
        cars = cursor.fetchall()

        conn.close()

    # -------- ALL CITIES --------

    else:

        for db, table in city_databases.values():

            conn = sqlite3.connect(db)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute(f"SELECT * FROM {table}")
            data = cursor.fetchall()

            cars.extend(data)

            conn.close()

    return render_template(
        "dashboard.html",
        cars=cars,
        username=session["user"]
    )


# ---------------- SIGNUP ----------------

@app.route("/signup", methods=["GET","POST"])
def signup():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        confirm = request.form["confirm"]
        age = request.form["age"]
        gender = request.form["gender"]
        location = request.form["location"]

        if password != confirm:
            flash("Passwords do not match.", "error")
            return redirect("/signup")

        conn = get_user_db()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        existing = cursor.fetchone()

        if existing:
            flash("Username already exists.", "error")
            return redirect("/signup")

        cursor.execute("""
        INSERT INTO users(username,email,password,age,gender,location)
        VALUES(?,?,?,?,?,?)
        """,(username,email,password,age,gender,location))

        conn.commit()
        conn.close()

        flash("Account created successfully. Please login.", "success")
        return redirect("/")

    return render_template("signup.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.pop("user", None)
    flash("Logged out successfully.", "success")

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)