import sqlite3
import os
import secrets
import bcrypt
from flask import Flask, render_template, request, jsonify, session, redirect, url_for

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

DATABASE = "database.db"

# ----------------------------
# Database Initialization
# ----------------------------
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

# ----------------------------
# CSRF Token Generator
# ----------------------------
def generate_csrf_token():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(16)
    return session["_csrf_token"]

app.jinja_env.globals["csrf_token"] = generate_csrf_token

# ----------------------------
# Routes
# ----------------------------
@app.route("/")
def index():
    if "user_id" in session:
        return render_template("admin.html")
    return redirect(url_for("login"))

@app.route("/login", methods=["GET"])
def login():
    return render_template("login.html")

@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.json

    username = data.get("username", "").strip()
    password = data.get("password", "")
    csrf_token = data.get("csrf_token")

    # CSRF validation
    if not csrf_token or csrf_token != session.get("_csrf_token"):
        return jsonify({"success": False, "message": "Invalid request"}), 400

    # Basic validation
    if not username or not password:
        return jsonify({"success": False, "message": "Invalid credentials"}), 400

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # PARAMETRIZED QUERY
    cursor.execute("SELECT id, password_hash FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()

    conn.close()

    if user:
        user_id, stored_hash = user
        if bcrypt.checkpw(password.encode(), stored_hash):
            session["user_id"] = user_id
            session["username"] = username
            return jsonify({"success": True})

    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    init_db()
    app.run(debug=False)
