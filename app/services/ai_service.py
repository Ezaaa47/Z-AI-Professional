
import os
import time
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
    return genai.Client(
        api_key=key,
        http_options=types.HttpOptions(timeout=60000)
    )


def _contents(messages, limit=8):
    contents = []

    for item in messages[-limit:]:
        role = "model" if item["role"] == "assistant" else "user"

        contents.append(
            types.Content(
                role=role,
                parts=[
                    types.Part.from_text(text=item["content"])
                ]
            )
        )

    return contents


def _error_message(exc):
    message = str(exc)
    upper = message.upper()

    if "429" in message or "RESOURCE_EXHAUSTED" in upper:
        return "Kuota Gemini sedang mencapai batas. Coba lagi nanti atau periksa kuota API."

    if "401" in message or "API_KEY_INVALID" in upper:
        return "API Key Gemini tidak valid. Periksa konfigurasi GEMINI_API_KEY."

    if "404" in message or "NOT_FOUND" in upper:
        return "Model Gemini tidak tersedia untuk API Key ini. Periksa GEMINI_MODEL."

    if "503" in message or "UNAVAILABLE" in upper:
        return "Server Gemini sedang sibuk. Silakan coba beberapa saat lagi."

    return f"Layanan AI gagal merespons: {message}"


def generate_ai_reply(messages, mode="assistant"):
    key = _api_key()

    if not key:
        raise RuntimeError(
            "GEMINI_API_KEY belum diatur. Periksa file .env atau Secrets hosting."
        )

    if mode not in MODES:
        mode = "assistant"

    try:
        response = _client(key).models.generate_content(
            model=current_app.config["GEMINI_MODEL"],
            contents=_contents(messages, 16),
            config=types.GenerateContentConfig(
                system_instruction=MODES[mode],
                temperature=0.7,
                max_output_tokens=1200,
            ),
        )

        if not response.text:
            raise RuntimeError(
                "AI tidak mengembalikan jawaban. Coba tulis ulang pertanyaan."
            )

        return response.text.strip()

    except Exception as exc:
        raise RuntimeError(_error_message(exc)) from exc


def generate_ai_reply_stream(messages, mode="assistant"):
    """Mengirim jawaban Gemini secara bertahap dengan retry untuk error sementara."""

    key = _api_key()

    if not key:
        raise RuntimeError(
            "GEMINI_API_KEY belum diatur. Periksa file .env atau Secrets hosting."
        )

    if mode not in MODES:
        mode = "assistant"

    contents = _contents(messages, 8)

    for attempt in range(3):
        answer_started = False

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
                    answer_started = True
                    yield chunk.text

            return

        except Exception as exc:
            message = str(exc).upper()

            temporary_error = (
                "503" in message
                or "UNAVAILABLE" in message
            )

            if temporary_error and not answer_started and attempt < 2:
                time.sleep(2 ** (attempt + 1))
                continue

            raise RuntimeError(_error_message(exc)) from exc
