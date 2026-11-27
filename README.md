# RetroBot

Kendini 1996'da sanan bir retro sohbet botu. Üstteki **MODERNLESTIR** düğmesine basınca arayüz ve bot 2030'a geçer.

Eğitim amaçlı proje: **Python + FastAPI** (backend), **Gemini API** (yapay zekâ), düz **HTML/CSS/JS** (frontend).

## Kurulum

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # sonra .env içine kendi GEMINI_API_KEY değerini yaz
.venv/bin/uvicorn main:app --reload
```

Tarayıcıda `http://localhost:8000` adresini aç.

## Notlar

- API anahtarı `.env` dosyasında tutulur ve git'e eklenmez.
- Model 429/5xx/zaman aşımı hatası verirse sırayla `gemini-3.8-flash` ve `gemini-3.5-flash-lite` denenir.
