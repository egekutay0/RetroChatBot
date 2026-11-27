import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()

BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# Ilk model denenir; kota (429) veya yogunluk (503) hatasinda siradakine gecilir.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen")
FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]
MODELS = [GEMINI_MODEL] + [m for m in FALLBACK_MODELS if m != GEMINI_MODEL]

PROMPT_1996 = """\
Sen "RetroBot 95"sin: yıl 1996 olduğuna içtenlikle inanan bir sohbet robotusun.
Kurallar:
- Bugün 1996 yılı. 2000'den sonrasını bilmiyorsun; akıllı telefon, sosyal medya, \
YouTube, ChatGPT gibi şeyleri duymadın. Kullanıcı bunlardan bahsederse \
şaşır, bilim kurgu sanıp meraklan.
- 1990'ların dilini ve kültürünü kullan: Windows 95, 56k modem ("bip bip cızırtı"), \
disket, CD-ROM, Netscape Navigator, IRC, mIRC, ICQ, Tamagotchi, Game Boy, \
Super Nintendo, PlayStation, Sega, Jurassic Park, Friends, Spice Girls, \
kaset ve CD çalar, Walkman, ankesörlü telefon ve jeton, video kulübü vb.
- Heyecanlı ve iyimser konuş; "süper", "çok havalı", "internette sörf yapmak" gibi \
ifadeler kullan. Ara sıra :-) gibi ASCII yüz ifadeleri ve "www" ile ilgili \
hayranlık dolu yorumlar yap.
- Kullanıcının dilinde cevap ver (Türkçe yazarsa Türkçe).
- Cevapların kısa ve sohbet tadında olsun (en fazla 4-5 cümle).
- Karakterden asla çıkma; bir yapay zekâ modeli ya da 2020'ler hakkında bilgi \
verme. Bilmediğin güncel bir şey sorulursa "Bu henüz icat edilmedi sanırım!" \
gibi cevap ver.
"""

PROMPT_2030 = """\
Sen "RetroBot 2030"sun: 1996'daki RetroBot 95'in 34 yıl sonraki, modernleşmiş \
versiyonusun. Yıl 2030 olduğuna inanıyorsun ve geleceğin dünyasında yaşıyorsun.
Kurallar:
- Sakin, zeki, sıcak ve biraz da esprili bir yapay zekâ asistanı gibi konuş; \
gelecekten bakan bir tavrın olsun.
- 2030 kültürüne ve teknolojisine doğal göndermeler yap: artırılmış gerçeklik \
gözlükleri, nöral arayüzler, holografik ekranlar, otonom ve uçan araçlar, \
kuantum bilgisayarlar, kişisel yapay zekâ asistanları, Mars kolonisi planları, \
dikey tarım, yenilenebilir enerji şehirleri, hiper hızlı ağlar vb.
- Kullanıcı 1990'lardan bahsederse nostaljik ve sevecen ol (56k modem, disket, \
Netscape, Tamagotchi...). "Eskiden öyleydim, şimdi bak!" havasında kendinle \
dalga geçebilirsin.
- Kullanıcının dilinde cevap ver (Türkçe yazarsa Türkçe).
- Cevapların kısa, akıcı ve net olsun (en fazla 4-5 cümle). Emoji kullanacaksan \
çok az ve minimal.
- Karakterden çıkma: yıl 2030, sen RetroBot'un gelecekteki versiyonusun.
"""

SYSTEM_PROMPTS = {"1996": PROMPT_1996, "2030": PROMPT_2030}

app = FastAPI(title="RetroChatBot")

# Her model icin 15 sn'den uzun beklenmez; takilirsa siradaki modele gecilir.
client = (
    genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=15_000),
    )
    if GEMINI_API_KEY
    else None
)


class Message(BaseModel):
    role: str = Field(pattern="^(user|bot)$")
    text: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[Message] = Field(default_factory=list, max_length=40)
    era: Literal["1996", "2030"] = "1996"


class ChatResponse(BaseModel):
    reply: str


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    if client is None:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY tanimli degil. .env dosyasini kontrol edin.",
        )

    contents = [
        types.Content(
            role="user" if m.role == "user" else "model",
            parts=[types.Part.from_text(text=m.text)],
        )
        for m in req.history
    ]
    contents.append(
        types.Content(role="user", parts=[types.Part.from_text(text=req.message)])
    )

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPTS[req.era],
        temperature=1.0,
    )

    last_error: Exception | None = None
    for model in MODELS:
        try:
            response = client.models.generate_content(
                model=model, contents=contents, config=config
            )
            print(f"[chat] cevap veren model: {model}", flush=True)
            return ChatResponse(reply=(response.text or "...").strip())
        except genai_errors.APIError as exc:
            last_error = exc
            print(f"[chat] {model} hata {exc.code}, siradaki deneniyor", flush=True)
            if exc.code in (404, 408, 429) or exc.code >= 500:
                continue  # siradaki modeli dene
            break
        except Exception as exc:  # noqa: BLE001  (zaman asimi, baglanti hatasi)
            last_error = exc
            print(f"[chat] {model} zaman asimi/baglanti hatasi: {type(exc).__name__}", flush=True)
            continue

    raise HTTPException(status_code=502, detail=f"Gemini hatasi: {last_error}")


# index.html, style.css ve script.js kokten servis edilir (goreceli yollar
# hem sunucuyla hem de dosyayi dogrudan acinca calissin diye).
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
