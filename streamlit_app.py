import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Z AI â€” Asisten AI Pribadi",
    page_icon="ðŸ¤–",
    layout="wide",
    initial_sidebar_state="expanded",
)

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

CUSTOM_CSS = """
<style>
.stApp {
  background:
    radial-gradient(ellipse at 78% 0%, rgba(91, 65, 190, .16), transparent 34%),
    radial-gradient(ellipse at 10% 85%, rgba(28, 112, 170, .10), transparent 30%),
    #0b0d14;
  color: #eef0ff;
}
[data-testid="stHeader"] { background: rgba(11,13,20,.72); }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #151827 0%, #101321 100%);
  border-right: 1px solid rgba(160,160,220,.13);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
.block-container { max-width: 1120px; padding-top: 2.2rem; padding-bottom: 7rem; }
h1, h2, h3, p, label { color: #eef0ff; }
.brand-card {
  padding: 18px 16px; border-radius: 18px; margin-bottom: 24px;
  background: linear-gradient(135deg, rgba(124,92,255,.22), rgba(47,160,220,.10));
  border: 1px solid rgba(157,139,255,.25);
}
.brand-mark {
  display: inline-flex; width: 42px; height: 42px; align-items: center;
  justify-content: center; border-radius: 14px; font-size: 23px;
  background: linear-gradient(135deg,#8767ff,#39b8e8); margin-right: 10px;
  box-shadow: 0 8px 26px rgba(111,86,255,.28);
}
.brand-name { font-size: 22px; font-weight: 800; letter-spacing: -.7px; }
.brand-sub { color: #a9aec8; font-size: 12px; margin-top: 8px; }
.hero {
  text-align: center; padding: 42px 18px 25px; margin: 10px auto 22px;
}
.hero-badge {
  display: inline-block; padding: 7px 13px; border-radius: 99px;
  color: #c9bdff; background: rgba(126,98,255,.12);
  border: 1px solid rgba(155,132,255,.25); font-size: 12px;
  letter-spacing: .3px; margin-bottom: 18px;
}
.hero h1 {
  font-size: clamp(38px, 6vw, 58px); font-weight: 850;
  letter-spacing: -2.4px; margin: 0;
  background: linear-gradient(100deg,#fff 25%,#b9aaff 58%,#7edcf4 100%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero p { color: #aeb4ce; font-size: 16px; margin-top: 12px; }
.section-label { color:#aab0ca; font-size:12px; text-transform:uppercase; letter-spacing:1.2px; margin: 20px 0 10px; }
div[data-testid="stChatMessage"] {
  background: rgba(25,29,46,.72); border: 1px solid rgba(157,164,210,.12);
  border-radius: 18px; padding: 16px 18px; margin: 12px 0;
}
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
  background: rgba(87,68,155,.18); border-color: rgba(153,126,255,.2);
}
[data-testid="stChatInput"] {
  border: 1px solid rgba(151,126,255,.55) !important;
  border-radius: 18px !important; background: #171a29 !important;
  box-shadow: 0 8px 34px rgba(0,0,0,.22);
}
[data-testid="stChatInput"] textarea { color: #f5f3ff !important; }
.stButton > button {
  border-radius: 12px; border: 1px solid rgba(157,139,255,.22);
  background: rgba(28,32,51,.88); color: #e9e6ff;
  transition: all .18s ease; min-height: 44px;
}
.stButton > button:hover {
  border-color: #927cff; color: white;
  background: rgba(104,81,190,.24); transform: translateY(-1px);
}
[data-testid="stSelectbox"] > div > div, [data-testid="stTextInput"] input {
  background: #171a29; border-radius: 11px; border-color: rgba(157,164,210,.2);
}
.sidebar-note {
  padding: 12px 13px; border-radius: 12px; color: #aab0c7;
  background: rgba(255,255,255,.035); border: 1px solid rgba(255,255,255,.07);
  font-size: 12px; line-height: 1.6;
}
.footer-note { text-align:center; color:#777f9d; font-size:11px; padding:28px 0 0; }
@media (max-width: 700px) {
  .block-container { padding: 1rem 1rem 6rem; }
  .hero { padding-top: 24px; }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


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
    contents = []
    for item in messages[-8:]:
        role = "model" if item["role"] == "assistant" else "user"
        contents.append(
            types.Content(role=role, parts=[types.Part.from_text(text=item["content"])])
        )
    stream = get_client(key).models.generate_content_stream(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=instruction,
            temperature=0.7,
            max_output_tokens=1200,
        ),
    )
    for chunk in stream:
        if chunk.text:
            yield chunk.text


if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.markdown(
        """
        <div class="brand-card">
          <div><span class="brand-mark">âœ¦</span><span class="brand-name">Z AI</span></div>
          <div class="brand-sub">YOUR PERSONAL AI COMPANION</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### âš™ï¸ Pengaturan")
    mode = st.selectbox("Mode AI", list(MODES.keys()))
    model = st.text_input(
        "Model Gemini",
        value=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        help="Gunakan model yang tersedia untuk API key Gemini kamu.",
    )
    if st.button("ï¼‹  Percakapan baru", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.markdown(
        '<div class="sidebar-note">âœ§ Riwayat percakapan tersimpan sementara selama sesi aplikasi ini.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.caption("Ditenagai oleh Gemini")
    st.caption("Z AI Â· Dibuat untuk membantu ide dan pekerjaanmu")


if not st.session_state.messages:
    st.markdown(
        """
        <div class="hero">
          <div class="hero-badge">âœ¦ AI ASSISTANT Â· READY TO HELP</div>
          <h1>Halo, ada yang bisa<br> Z AI bantu?</h1>
          <p>Tempat ide berkembang, pekerjaan terasa lebih mudah,<br>dan pertanyaan menemukan jawabannya.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="section-label">Mulai dari sini</div>', unsafe_allow_html=True)
    suggestions = [
        ("âœï¸  Bantu menulis", "Bantu saya menulis sesuatu dengan rapi dan menarik."),
        ("ðŸ’¡  Cari ide kreatif", "Berikan saya ide kreatif untuk proyek baru."),
        ("ðŸ’»  Bantu coding", "Bantu saya memahami dan memperbaiki kode program."),
    ]
    cols = st.columns(3)
    for col, (label, value) in zip(cols, suggestions):
        with col:
            if st.button(label, use_container_width=True):
                st.session_state.pending_prompt = value
                st.rerun()
else:
    st.markdown("### âœ¦ Percakapan")
    st.caption("Z AI siap melanjutkan obrolanmu.")

for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="assistant" if message["role"] == "user" else "assistant"):
        st.markdown(message["content"])

prompt = st.chat_input("Ketik pesan untuk Z AI...")
prompt = prompt or st.session_state.pop("pending_prompt", None)

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="assistant"):
        st.markdown(prompt)
    with st.chat_message("assistant", avatar="assistant"):
        try:
            answer = st.write_stream(
                gemini_stream(st.session_state.messages, mode, model.strip())
            )
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as exc:
            st.error(str(exc))
            st.info("Periksa API key, nama model, dan kuota Gemini. Jangan tempel API key di chat atau GitHub.")

st.markdown('<div class="footer-note">Z AI Â· Ruang kerja cerdas untuk ide, belajar, dan berkarya</div>', unsafe_allow_html=True)




