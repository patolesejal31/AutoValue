from flask import Flask, render_template, request, redirect, session, flash, jsonify
import sqlite3
import re

app = Flask(__name__)
app.secret_key = "autovalue_secret_2024"

# ---------- CITY DATABASE MAPPING ----------
CITY_DB_MAP = {
    "mumbai": {"db": "autovalue_mumbai.db", "table": "cars_mumbai", "name": "Mumbai"},
    "pune": {"db": "autovalue_pune.db", "table": "cars_pune", "name": "Pune"},
    "newdelhi": {"db": "autovalue_newdelhi.db", "table": "cars_newdelhi", "name": "New Delhi"},
    "delhincr": {"db": "autovalue_delhincr.db", "table": "cars_delhincr", "name": "Delhi NCR"},
    "bangalore": {"db": "autovalue_bangalore.db", "table": "cars_bangalore", "name": "Bangalore"}
}

def get_db_connection(db_name):
    conn = sqlite3.connect(db_name)
    conn.row_factory = sqlite3.Row
    return conn

def parse_price(price_str):
    """Parses price string like '12.5 lakh' into a float/int."""
    if not price_str or price_str == "N/A":
        return 0
    match = re.search(r"(\d+\.?\d*)", price_str)
    if match:
        return float(match.group(1))
    return 0

def calculate_autovalue_price(price_str):
    """
    Mock 'AutoValue' (Predicted) Price calculation.
    In a real app, this would use the machine learning model.
    """
    price = parse_price(price_str)
    if price == 0:
        return "N/A"
    
    # Simulate a fair value calculation
    # Let's say fair value is 5-10% below the scraped listing price
    fair_value = price * 0.92
    return f"{fair_value:.2f} Lakh"

@app.route("/")
def index():
    if "user" in session:
        return redirect("/dashboard")
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def do_login():
    username = request.form.get("username")
    password = request.form.get("password")
    
    conn = get_db_connection("autovalue.db")
    user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    
    if user and user["password"] == password:
        session["user"] = username
        flash("Welcome back!", "success")
        return redirect("/dashboard")
    
    flash("Invalid credentials.", "error")
    return redirect("/")

@app.route("/signup", methods=["GET", "POST"])
def signup_page():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm = request.form.get("confirm")
        age = request.form.get("age")
        gender = request.form.get("gender")
        location = request.form.get("location")
        
        if password != confirm:
            flash("Passwords don't match.", "error")
            return redirect("/signup")
        
        conn = get_db_connection("autovalue.db")
        try:
            conn.execute("""
                INSERT INTO users (username, email, password, age, gender, location)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (username, email, password, age, gender, location))
            conn.commit()
            flash("Account created! Please login.", "success")
            return redirect("/")
        except sqlite3.IntegrityError:
            flash("Username already exists.", "error")
        finally:
            conn.close()
            
    return render_template("signup.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    
    selected_city = request.args.get("city", "all")
    all_cars = []
    
    cities_to_fetch = [selected_city] if selected_city != "all" else CITY_DB_MAP.keys()
    
    for city in cities_to_fetch:
        if city not in CITY_DB_MAP: continue
        
        config = CITY_DB_MAP[city]
        conn = get_db_connection(config['db'])
        cars = conn.execute(f"SELECT * FROM {config['table']}").fetchall()
        
        for car in cars:
            # Convert row to dict for easier manipulation
            car_dict = dict(car)
            car_dict['city_key'] = city
            car_dict['autovalue_price'] = calculate_autovalue_price(car_dict['price'])
            all_cars.append(car_dict)
        conn.close()
        
    return render_template("dashboard.html", cars=all_cars, username=session["user"], current_city=selected_city, cities=CITY_DB_MAP)

@app.route("/compare")
def compare_view():
    if "user" not in session:
        return redirect("/")
        
    ids = request.args.get("ids", "").split(",")
    cities = request.args.get("cities", "").split(",")
    
    if not ids or not cities or ids[0] == "":
        flash("Select cars to compare first.", "error")
        return redirect("/dashboard")
        
    compare_list = []
    
    for car_id, city_key in zip(ids, cities):
        if city_key not in CITY_DB_MAP: continue
        
        config = CITY_DB_MAP[city_key]
        conn = get_db_connection(config['db'])
        car = conn.execute(f"SELECT * FROM {config['table']} WHERE id = ?", (car_id,)).fetchone()
        
        if car:
            car_dict = dict(car)
            car_dict['autovalue_price'] = calculate_autovalue_price(car_dict['price'])
            car_dict['city_name'] = config['name']
            
            # Additional labels for comparison
            p_val = parse_price(car_dict['price'])
            av_val = parse_price(car_dict['autovalue_price'])
            if p_val < av_val:
                car_dict['status'] = "Underpriced"
                car_dict['status_cls'] = "underpriced"
            elif p_val > av_val * 1.05:
                car_dict['status'] = "Overpriced"
                car_dict['status_cls'] = "overpriced"
            else:
                car_dict['status'] = "Fair Price"
                car_dict['status_cls'] = "fair-price"
                
            compare_list.append(car_dict)
        conn.close()
        
    return render_template("compare.html", cars=compare_list)

@app.route("/forgot", methods=["GET","POST"])
def forgot():
    if request.method == "POST":
        username = request.form["username"]
        conn = get_db_connection("autovalue.db")
        user = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        conn.close()

        if not user:
            flash("User not found.", "error")
            return redirect("/forgot")

        session["reset_user"] = username
        return redirect("/reset")
    return render_template("forgot.html")

@app.route("/reset", methods=["GET","POST"])
def reset():
    if "reset_user" not in session:
        return redirect("/forgot")
        
    if request.method == "POST":
        password = request.form["password"]
        confirm = request.form["confirm"]

        if password != confirm:
            flash("Passwords do not match.", "error")
            return redirect("/reset")

        conn = get_db_connection("autovalue.db")
        conn.execute("UPDATE users SET password=? WHERE username=?", (password, session["reset_user"]))
        conn.commit()
        conn.close()

        session.pop("reset_user", None)
        flash("Password updated successfully.", "success")
        return redirect("/")

    return render_template("reset.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
