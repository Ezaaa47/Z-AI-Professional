# Z AI — Streamlit edition

Aplikasi chat Gemini dengan Streamlit Community Cloud. Entry point: `streamlit_app.py`.

## Menjalankan lokal
1. Buat environment Python dan install dependensi: `pip install -r requirements.txt`
2. Buat `.streamlit/secrets.toml` (JANGAN commit file ini):
   ```toml
   GEMINI_API_KEY = "API_KEY_GEMINI_KAMU"
   ```
3. Jalankan: `streamlit run streamlit_app.py`

## Deploy Community Cloud
1. Push folder proyek ini ke GitHub.
2. Buka https://share.streamlit.io dan pilih repository, branch `main`, file `streamlit_app.py`.
3. Pada Advanced settings / Secrets, masukkan:
   ```toml
   GEMINI_API_KEY = "API_KEY_GEMINI_KAMU"
   GEMINI_MODEL = "gemini-3.5-flash-lite"
   ```
4. Deploy. Jangan pernah memasukkan API key ke GitHub.

## Catatan
Versi ini menyediakan antarmuka chat Streamlit dan mode AI. Login/register dan penyimpanan database dari versi Flask lama belum dipindahkan. Riwayat chat hanya ada selama sesi aplikasi. API Gemini memiliki batas kuota dan kebijakan penggunaan tersendiri.
