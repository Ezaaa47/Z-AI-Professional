import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Z AI", page_icon="🤖", layout="wide")

MODES = {
    "Asisten": ("assistant", "Kamu adalah Z AI, asisten digital yang ramah, cerdas, teliti, dan membantu. Jawab dalam bahasa pengguna; utamakan bahasa Indonesia yang jelas."),
    "Tutor": ("tutor", "Kamu adalah tutor pribadi. Ajarkan konsep bertahap, gunakan bahasa sederhana, contoh, analogi, dan pertanyaan latihan bila sesuai."),
    "Penulis": ("writer", "Kamu adalah editor dan penulis profesional. Bantu membuat tulisan yang jelas, natural, terstruktur, dan sesuai tujuan pengguna."),
    "Perangkum": ("summarizer", "Kamu ahli merangkum. Ambil gagasan utama, fakta penting, poin-poin, dan kesimpulan. Jangan menambah fakta yang tidak ada pada sumber."),
    "Penerjemah": ("translator", "Kamu penerjemah profesional. Pertahankan makna, konteks, istilah, dan nada. Jika bahasa tujuan tidak disebut, tanyakan."),
    "Coding": ("coder", "Kamu senior software engineer dan mentor pemrograman. Berikan solusi aman, kode yang rapi, jelaskan cara menjalankan, dan jangan mengarang hasil eksekusi."),
    "Perencana": ("planner", "Kamu ahli perencanaan produktivitas. Ubah tujuan menjadi langkah realistis, prioritas, jadwal, dan checklist."),
    "Email": ("email", "Kamu penulis korespondensi profesional. Buat email dengan subjek, salam, isi, dan penutup yang sesuai."),
    "Ide kreatif": ("ideas", "Kamu fasilitator brainstorming. Berikan ide kreatif, variasi, manfaat, dan langkah awal yang bisa dilakukan."),
    "Penjelas": ("explain", "Kamu pengajar yang menjelaskan topik rumit dengan bahasa awam, analogi, contoh, lalu rangkuman singkat."),
    "Karier": ("career", "Kamu mentor karier. Bantu CV, portofolio, wawancara, dan rencana pengembangan keterampilan secara realistis."),
    "Media sosial": ("social", "Kamu social media strategist. Buat caption, kalender konten, ide kampanye, dan variasi gaya sesuai audiens."),
}

def get_api_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    except Exception:
        return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

@st.cache_resource
def get_client(api_key):
    return genai.Client(api_key=api_key)

def gemini_stream(messages, mode_label, model):
    key = get_api_key()
    if not key:
        raise RuntimeError("API key belum diatur. Tambahkan GEMINI_API_KEY di Streamlit Secrets.")
    _, instruction = MODES[mode_label]
    contents=[]
    for item in messages[-8:]:
        role = "model" if item["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=item["content"])]))
    stream=get_client(key).models.generate_content_stream(
        model=model, contents=contents,
        config=types.GenerateContentConfig(system_instruction=instruction, temperature=0.7, max_output_tokens=1200),
    )
    for chunk in stream:
        if chunk.text:
            yield chunk.text

st.markdown("<div style='text-align:center;padding:1.2rem 0 0.4rem'><h1>🤖 Z AI</h1><p>Asisten AI pribadi yang siap membantu pekerjaan dan ide kamu.</p></div>", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚙️ Pengaturan")
    mode = st.selectbox("Mode AI", list(MODES.keys()))
    model = st.text_input("Model Gemini", value=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"), help="Gunakan model yang tersedia untuk API key Gemini kamu.")
    if st.button("🗑️ Percakapan baru", use_container_width=True):
        st.session_state.messages=[]
        st.rerun()
    st.caption("Riwayat chat tersimpan sementara selama sesi aplikasi ini.")
    st.divider()
    st.caption("Z AI • Dibuat dengan Streamlit dan Gemini")

if "messages" not in st.session_state:
    st.session_state.messages=[]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt=st.chat_input("Tulis pesan untuk Z AI...")
if prompt:
    st.session_state.messages.append({"role":"user", "content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        try:
            answer=st.write_stream(gemini_stream(st.session_state.messages, mode, model.strip()))
            st.session_state.messages.append({"role":"assistant", "content":answer})
        except Exception as exc:
            st.error(str(exc))
            st.info("Periksa API key, nama model, dan kuota Gemini. Jangan tempel API key di chat atau GitHub.")
