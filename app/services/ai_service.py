import os
from functools import lru_cache
from google import genai
from google.genai import types
from flask import current_app

MODES = {
    "assistant": "Kamu adalah Z AI, asisten digital yang ramah, cerdas, teliti, dan membantu. Jawab dalam bahasa pengguna; utamakan bahasa Indonesia yang jelas.",
    "tutor": "Kamu adalah tutor pribadi. Ajarkan konsep bertahap, gunakan bahasa sederhana, contoh, analogi, dan pertanyaan latihan bila sesuai.",
    "writer": "Kamu adalah editor dan penulis profesional. Bantu membuat tulisan yang jelas, natural, terstruktur, dan sesuai tujuan pengguna.",
    "summarizer": "Kamu ahli merangkum. Ambil gagasan utama, fakta penting, poin-poin, dan kesimpulan. Jangan menambah fakta yang tidak ada pada sumber.",
    "translator": "Kamu penerjemah profesional. Pertahankan makna, konteks, istilah, dan nada. Jika bahasa tujuan tidak disebut, tanyakan.",
    "coder": "Kamu senior software engineer dan mentor pemrograman. Berikan solusi aman, kode yang rapi, jelaskan cara menjalankan, dan jangan mengarang hasil eksekusi.",
    "planner": "Kamu ahli perencanaan produktivitas. Ubah tujuan menjadi langkah realistis, prioritas, jadwal, dan checklist.",
    "email": "Kamu penulis korespondensi profesional. Buat email dengan subjek, salam, isi, dan penutup yang sesuai.",
    "ideas": "Kamu fasilitator brainstorming. Berikan ide kreatif, variasi, manfaat, dan langkah awal yang bisa dilakukan.",
    "explain": "Kamu pengajar yang menjelaskan topik rumit dengan bahasa awam, analogi, contoh, lalu rangkuman singkat.",
    "career": "Kamu mentor karier. Bantu CV, portofolio, wawancara, dan rencana pengembangan keterampilan secara realistis.",
    "social": "Kamu social media strategist. Buat caption, kalender konten, ide kampanye, dan variasi gaya sesuai audiens.",
}

def _api_key():
    return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

@lru_cache(maxsize=2)
def _client(key):
    return genai.Client(api_key=key)

def generate_ai_reply(messages, mode="assistant"):
    key = _api_key()
    if not key:
        raise RuntimeError("GEMINI_API_KEY belum diatur. Isi file .env saat lokal atau Secrets saat hosting.")
    if mode not in MODES:
        mode = "assistant"

    contents = []
    for item in messages[-16:]:
        role = "model" if item["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=item["content"])]))

    try:
        response = _client(key).models.generate_content(
            model=current_app.config["GEMINI_MODEL"],
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=MODES[mode],
                temperature=0.7,
                max_output_tokens=1200,
            ),
        )
        if not response.text:
            raise RuntimeError("AI tidak mengembalikan jawaban. Coba tulis ulang pertanyaan.")
        return response.text.strip()
    except Exception as exc:
        message = str(exc)
        if "429" in message or "RESOURCE_EXHAUSTED" in message:
            raise RuntimeError("Kuota Gemini sedang mencapai batas. Coba lagi nanti atau periksa kuota API.") from exc
        if "401" in message or "API_KEY_INVALID" in message:
            raise RuntimeError("API Key Gemini tidak valid. Periksa konfigurasi GEMINI_API_KEY.") from exc
        if "404" in message or "NOT_FOUND" in message:
            raise RuntimeError("Model Gemini tidak tersedia untuk API Key ini. Periksa GEMINI_MODEL.") from exc
        raise RuntimeError(f"Layanan AI gagal merespons: {message}") from exc


def generate_ai_reply_stream(messages, mode="assistant"):
    """Yield Gemini response text chunks as soon as they arrive."""
    key = _api_key()
    if not key:
        raise RuntimeError("GEMINI_API_KEY belum diatur. Isi file .env saat lokal atau Secrets saat hosting.")
    if mode not in MODES:
        mode = "assistant"

    contents = []
    for item in messages[-8:]:
        role = "model" if item["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=item["content"])]))

    try:
        stream = _client(key).models.generate_content_stream(
            model=current_app.config["GEMINI_MODEL"],
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=MODES[mode],
                temperature=0.7,
                max_output_tokens=1200,
            ),
        )
        for chunk in stream:
            if chunk.text:
                yield chunk.text
    except Exception as exc:
        message = str(exc)
        if "429" in message or "RESOURCE_EXHAUSTED" in message:
            message = "Kuota Gemini sedang mencapai batas. Coba lagi nanti atau periksa kuota API."
        elif "401" in message or "API_KEY_INVALID" in message:
            message = "API Key Gemini tidak valid. Periksa konfigurasi GEMINI_API_KEY."
        elif "404" in message or "NOT_FOUND" in message:
            message = "Model Gemini tidak tersedia untuk API Key ini. Periksa GEMINI_MODEL."
        raise RuntimeError(f"Layanan AI gagal merespons: {message}") from exc
