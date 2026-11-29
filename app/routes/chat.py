from flask import Blueprint, request, jsonify, session
from app.auth_utils import login_required
from app.database import fetch_all, fetch_one, execute
from app.services.ai_service import generate_ai_reply, MODES
from app.extensions import limiter

chat_bp = Blueprint("chat_api", __name__)

@chat_bp.get("/chats")
@login_required
def list_chats():
    return jsonify(fetch_all("SELECT id,title,mode,updated_at FROM chats WHERE user_id=? ORDER BY updated_at DESC", (session["user_id"],)))

@chat_bp.get("/chats/<int:chat_id>")
@login_required
def get_chat(chat_id):
    chat = fetch_one("SELECT id,title,mode FROM chats WHERE id=? AND user_id=?", (chat_id, session["user_id"]))
    if not chat:
        return jsonify({"error": "Percakapan tidak ditemukan."}), 404
    chat["messages"] = fetch_all("SELECT role,content,created_at FROM messages WHERE chat_id=? ORDER BY id", (chat_id,))
    return jsonify(chat)

@chat_bp.delete("/chats/<int:chat_id>")
@login_required
def remove_chat(chat_id):
    execute("DELETE FROM chats WHERE id=? AND user_id=?", (chat_id, session["user_id"]))
    return jsonify({"ok": True})

@chat_bp.post("/chat")
@login_required
@limiter.limit("20 per hour")
def send_chat():
    data = request.get_json(silent=True) or {}
    prompt = (data.get("message") or "").strip()
    mode = data.get("mode", "assistant")
    chat_id = data.get("chat_id")
    if not prompt:
        return jsonify({"error": "Pesan tidak boleh kosong."}), 400
    if len(prompt) > 10000:
        return jsonify({"error": "Pesan maksimal 10.000 karakter."}), 400
    if mode not in MODES:
        return jsonify({"error": "Mode AI tidak dikenal."}), 400

    uid = session["user_id"]
    if chat_id:
        chat = fetch_one("SELECT id FROM chats WHERE id=? AND user_id=?", (chat_id, uid))
        if not chat:
            return jsonify({"error": "Percakapan tidak ditemukan."}), 404
    else:
        title = prompt[:52] + ("…" if len(prompt) > 52 else "")
        chat_id = execute("INSERT INTO chats(user_id,title,mode) VALUES(?,?,?)", (uid, title, mode))

    execute("INSERT INTO messages(chat_id,role,content) VALUES(?,?,?)", (chat_id, "user", prompt))
    history = fetch_all("SELECT role,content FROM messages WHERE chat_id=? ORDER BY id DESC LIMIT 16", (chat_id,))
    history.reverse()
    try:
        answer = generate_ai_reply(history, mode)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502

    execute("INSERT INTO messages(chat_id,role,content) VALUES(?,?,?)", (chat_id, "assistant", answer))
    execute("UPDATE chats SET updated_at=CURRENT_TIMESTAMP, mode=? WHERE id=?", (mode, chat_id))
    return jsonify({"answer": answer, "chat_id": chat_id})

@chat_bp.get("/modes")
def modes():
    return jsonify([{"id": key, "name": key.replace("_", " ").title()} for key in MODES])
