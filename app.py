from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta
import sqlite3

app = Flask(__name__)
app.secret_key = "THIS_IS_A_FIXED_SECRET_KEY_DO_NOT_CHANGE_123456"
app.permanent_session_lifetime = timedelta(days=7)

DB_NAME = "auth.db"


# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect(DB_NAME, timeout=10)


def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ---------- ROUTES ----------
@app.route("/")
def home():
    return redirect(url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            conn.commit()
            conn.close()
        except sqlite3.IntegrityError:
            return "Username already exists"

        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        remember = request.form.get("remember")

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT password FROM users WHERE username = ?",
            (username,)
        )
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[0], password):
            session.clear()
            session["user"] = username
            session.permanent = True if remember else False
            return redirect(url_for("portfolio"))

        return "Invalid credentials"

    return render_template("login.html")


@app.route("/portfolio")
def portfolio():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("portfolio.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    app.run(debug=False)
