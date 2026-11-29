from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from app.database import fetch_one, execute
from app.extensions import limiter

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per hour", methods=["POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if len(username) < 3 or len(username) > 32 or "@" not in email or len(password) < 8:
            flash("Periksa data. Nama 3–32 karakter dan password minimal 8 karakter.", "danger")
            return render_template("register.html")
        if fetch_one("SELECT id FROM users WHERE email=?", (email,)):
            flash("Email sudah digunakan. Silakan masuk.", "warning")
            return render_template("register.html")
        execute("INSERT INTO users(username,email,password_hash) VALUES(?,?,?)",
                (username, email, generate_password_hash(password)))
        user = fetch_one("SELECT id,username FROM users WHERE email=?", (email,))
        session.clear()
        session["user_id"], session["username"] = user["id"], user["username"]
        flash("Akun berhasil dibuat. Selamat datang di Z AI!", "success")
        return redirect(url_for("main.dashboard"))
    return render_template("register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per hour", methods=["POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = fetch_one("SELECT * FROM users WHERE email=?", (email,))
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()
            session["user_id"], session["username"] = user["id"], user["username"]
            flash("Berhasil masuk. Selamat bekerja!", "success")
            return redirect(url_for("main.dashboard"))
        flash("Email atau password tidak cocok.", "danger")
    return render_template("login.html")

@auth_bp.get("/logout")
def logout():
    session.clear()
    flash("Kamu sudah keluar dari akun.", "info")
    return redirect(url_for("main.landing"))
