from flask import Blueprint, render_template, session, redirect, url_for
from app.auth_utils import login_required
from app.database import fetch_all, fetch_one

main_bp = Blueprint("main", __name__)

@main_bp.get("/")
def landing():
    if session.get("user_id"):
        return redirect(url_for("main.dashboard"))
    return render_template("landing.html")

@main_bp.get("/dashboard")
@login_required
def dashboard():
    uid = session["user_id"]
    stats = {
        "chats": fetch_one("SELECT COUNT(*) AS n FROM chats WHERE user_id=?", (uid,))["n"],
        "messages": fetch_one("""SELECT COUNT(*) AS n FROM messages m
            JOIN chats c ON c.id=m.chat_id WHERE c.user_id=? AND m.role='user'""", (uid,))["n"],
    }
    recent = fetch_all("SELECT id,title,mode,updated_at FROM chats WHERE user_id=? ORDER BY updated_at DESC LIMIT 5", (uid,))
    return render_template("dashboard.html", active="dashboard", stats=stats, recent=recent)

@main_bp.get("/profile")
@login_required
def profile():
    user = fetch_one("SELECT username,email,created_at FROM users WHERE id=?", (session["user_id"],))
    return render_template("profile.html", active="profile", user=user)

@main_bp.get("/health")
def health():
    return {"status": "ok", "service": "Z AI"}

@main_bp.get("/chat")
@login_required
def chat_page():
    return render_template("chat.html", active="chat")

