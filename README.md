# Z AI — Professional AI Workspace

Aplikasi asisten AI berbasis **Flask + SQLite + Google Gemini** dengan sistem akun, dashboard, chat history, dan 11 AI tools.

## Fitur
- Landing page dan dashboard responsif
- Registrasi, login, logout, password hashing
- Chat pribadi per pengguna dan riwayat percakapan
- Hapus percakapan
- 12 mode AI: Assistant, Tutor, Writer, Summarizer, Translator, Coding, Planner, Email, Brainstorm, Explainer, Career Coach, Social Media
- Rate limiting untuk endpoint sensitif
- CSRF protection untuk form
- Tampilan dark premium hitam-merah
- Health check `/health`

## Struktur
```text
Z-AI-Professional/
├── app/
│   ├── routes/          # auth, dashboard, chat API, tools
│   ├── services/        # Gemini AI service
│   ├── templates/       # halaman HTML
│   ├── static/css/      # desain
│   ├── static/js/       # interaksi browser
│   ├── database.py
│   ├── auth_utils.py
│   └── extensions.py
├── instance/            # database lokal (tidak di Git)
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
├── Procfile
└── render.yaml
```

## Menjalankan di Windows (VS Code)

1. Install Python 3.10+.
2. Buka folder project di VS Code.
3. Buka Terminal > New Terminal.
4. Jalankan satu per satu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

5. Buka `.env`, isi `GEMINI_API_KEY` dengan API key baru dari Google AI Studio dan ganti `SECRET_KEY` dengan string acak panjang.
6. Jalankan:

```powershell
python run.py
```

7. Buka `http://127.0.0.1:5000`.

Jika PowerShell menolak aktivasi environment, jalankan:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
lalu ulangi aktivasi.

## Deploy publik via GitHub + Render

Project ini menggunakan Flask. **Deploy langsung Flask ke Streamlit Community Cloud tidak didukung** karena Streamlit Cloud menjalankan aplikasi Streamlit, bukan server Flask. Gunakan Render untuk project ini.

1. Buat repository GitHub baru, misalnya `z-ai`.
2. Upload seluruh isi folder project kecuali `.env`, `.venv`, dan database lokal.
3. Buka https://render.com lalu pilih New > Web Service.
4. Hubungkan repository.
5. Build command: `pip install -r requirements.txt`
6. Start command: `gunicorn run:app`
7. Tambahkan Environment Variables:
   - `SECRET_KEY`: string acak panjang
   - `GEMINI_API_KEY`: API key Gemini baru
   - `GEMINI_MODEL`: model yang tersedia pada akunmu
   - `COOKIE_SECURE`: `true`
8. Deploy dan buka URL Render.

## Catatan produksi
SQLite pada filesystem hosting dapat hilang saat instance diganti. Untuk pengguna publik dan data permanen, migrasikan database ke PostgreSQL. Sebelum menerima banyak pengguna, tambahkan verifikasi email, reset password, kebijakan privasi, monitoring biaya, dan backup database. Rate limiting saat ini berbasis alamat IP dan penyimpanan default proses; untuk skala besar gunakan backend Redis.

## Keamanan API key
Jangan pernah menyimpan `.env` ke GitHub. Jika API key pernah dibagikan, revoke key tersebut dan buat yang baru.
