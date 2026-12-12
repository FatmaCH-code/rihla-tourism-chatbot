# Rihla — Multilingual Tourism Assistant

The model runs in **Google Colab** (it needs the GPU). The interface runs on your PC in **VS Code**.

## 1. In Google Colab (server)
1. Open `rihla_colab.ipynb`, choose **Runtime ▸ Change runtime type ▸ T4 GPU**.
2. Add your Hugging Face token in **🔑 Secrets** as `HF_TOKEN` (needed for Gemma 3).
3. Run all cells (≈ 30-40 min). The last cell prints:
   ```
   RIHLA_API_URL = https://xxxx.trycloudflare.com
   RIHLA_API_KEY = xxxxxxxx
   ```
   Keep the Colab tab open.

## 2. In VS Code (interface)
```bash
pip install -r requirements.txt
python app.py
```
The app opens at http://127.0.0.1:7860. Paste the URL and the key in the **Server** panel, then click **Connect**.
(Or copy `.env.example` to `.env` and paste the two values there: the app will then connect by itself.)

The URL changes every time Colab restarts, so paste the new one.
