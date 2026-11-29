from flask import Blueprint, render_template, request, flash
from app.auth_utils import login_required
from app.services.ai_service import generate_ai_reply, MODES
from app.extensions import limiter

tools_bp = Blueprint("tools", __name__)

TOOL_INFO = {
    "tutor": ("AI Tutor", "Belajar konsep, memahami materi, dan membahas soal."),
    "writer": ("AI Writer", "Membuat artikel, paragraf, caption, dan tulisan."),
    "summarizer": ("AI Summarizer", "Meringkas teks menjadi inti yang mudah dipelajari."),
    "translator": ("AI Translator", "Menerjemahkan teks dengan menjaga konteks."),
    "coder": ("AI Coding", "Membuat, menjelaskan, dan memperbaiki kode."),
    "planner": ("AI Planner", "Menyusun jadwal, prioritas, dan target."),
    "email": ("AI Email", "Menyusun email formal maupun santai."),
    "ideas": ("AI Brainstorm", "Mengembangkan ide kreatif dan solusi."),
    "explain": ("AI Explainer", "Menjelaskan topik rumit dengan sederhana."),
    "career": ("AI Career Coach", "Membantu CV, portofolio, dan persiapan karier."),
    "social": ("AI Social Media", "Membuat ide konten dan caption media sosial."),
}

@tools_bp.get("/")
@login_required
def index():
    return render_template("tools.html", active="tools", tools=TOOL_INFO)

@tools_bp.route("/<mode>", methods=["GET", "POST"])
@login_required
@limiter.limit("15 per hour", methods=["POST"])
def tool_page(mode):
    if mode not in TOOL_INFO or mode not in MODES:
        return render_template("errors/404.html"), 404
    result = None
    prompt = ""
    if request.method == "POST":
        prompt = request.form.get("prompt", "").strip()
        if not prompt:
            flash("Isi instruksi terlebih dahulu.", "warning")
        elif len(prompt) > 10000:
            flash("Teks terlalu panjang (maksimal 10.000 karakter).", "warning")
        else:
            try:
                result = generate_ai_reply([{"role": "user", "content": prompt}], mode)
            except Exception as exc:
                flash(str(exc), "danger")
    title, description = TOOL_INFO[mode]
    return render_template("tool_detail.html", active="tools", mode=mode, title=title,
                           description=description, prompt=prompt, result=result)
