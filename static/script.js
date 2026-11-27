// ---------- Ortak sohbet mantigi (her cag icin ayri sohbet) ----------
function setupChat(cfg) {
  const history = [];

  function say(who, text, cls) {
    cfg.addMessage(cfg.chat, who, text, cls);
    cfg.chat.scrollTop = cfg.chat.scrollHeight;
  }

  function setBusy(busy) {
    cfg.input.disabled = busy;
    cfg.send.disabled = busy;
    cfg.onBusy(busy);
    cfg.chat.scrollTop = cfg.chat.scrollHeight;
    if (!busy) cfg.input.focus();
  }

  say(cfg.botName, cfg.greeting, "bot");

  cfg.form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = cfg.input.value.trim();
    if (!text) return;

    say(cfg.userName, text, "user");
    cfg.input.value = "";
    setBusy(true);

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, history, era: cfg.era }),
        signal: AbortSignal.timeout(60000),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || "HTTP " + res.status);

      setBusy(false);
      say(cfg.botName, data.reply, "bot");
      history.push({ role: "user", text });
      history.push({ role: "bot", text: data.reply });
      if (history.length > 40) history.splice(0, history.length - 40);
    } catch (err) {
      setBusy(false);
      say(cfg.errName, cfg.errPrefix + err.message, "err");
    }
  });

  return { say };
}

// ---------- 1996 ----------
const retroStatus = document.getElementById("status");

function retroAdd(chat, who, text, cls) {
  const div = document.createElement("div");
  div.className = "msg " + cls;
  const label = document.createElement("span");
  label.className = "who";
  label.textContent = who + ": ";
  div.appendChild(label);
  div.appendChild(document.createTextNode(text));
  chat.appendChild(div);
}

const retro = setupChat({
  era: "1996",
  chat: document.getElementById("chat"),
  form: document.getElementById("form"),
  input: document.getElementById("input"),
  send: document.getElementById("send"),
  botName: "RetroBot",
  userName: "Sen",
  errName: "SISTEM",
  errPrefix: "Hata! Baglanti koptu: ",
  greeting: "Merhaba! Yil 1996 ve internet harika, degil mi? Bana istedigini sor! :-)",
  addMessage: retroAdd,
  onBusy(busy) {
    retroStatus.textContent = busy
      ? "RetroBot baglaniyor... (56k modem cizirtisi)"
      : "Hazir.";
  },
});

// Sahte ziyaretci sayaci
(function counter() {
  const el = document.getElementById("counter");
  const n = parseInt(localStorage.getItem("visits") || "42", 10) + 1;
  localStorage.setItem("visits", String(n));
  el.textContent = String(n).padStart(6, "0");
})();

// Gorev cubugu saati
(function clock() {
  const el = document.getElementById("clock");
  const tick = () => {
    el.textContent = new Date().toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" });
  };
  tick();
  setInterval(tick, 30000);
})();

// ---------- 2030 ----------
const mChat = document.getElementById("m-chat");
let typingEl = null;

function modernAdd(chat, who, text, cls) {
  const wrap = document.createElement("div");
  wrap.className = "m-msg " + cls;
  const bubble = document.createElement("div");
  bubble.className = "m-bubble";
  bubble.textContent = text;
  wrap.appendChild(bubble);
  chat.appendChild(wrap);
}

const modern = setupChat({
  era: "2030",
  chat: mChat,
  form: document.getElementById("m-form"),
  input: document.getElementById("m-input"),
  send: document.getElementById("m-send"),
  botName: "RetroBot 2030",
  userName: "Sen",
  errName: "Sistem",
  errPrefix: "Baglanti hatasi: ",
  greeting:
    "Merhaba! Ben RetroBot 2030, 1996'daki halimin 34 yil sonraki surumuyum. Ne ogrenmek istersin?",
  addMessage: modernAdd,
  onBusy(busy) {
    if (busy) {
      typingEl = document.createElement("div");
      typingEl.className = "m-msg bot m-typing";
      typingEl.innerHTML = '<div class="m-bubble"><i></i><i></i><i></i></div>';
      mChat.appendChild(typingEl);
    } else if (typingEl) {
      typingEl.remove();
      typingEl = null;
    }
  },
});

// Hazir soru butonlari
document.querySelectorAll(".m-chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    const input = document.getElementById("m-input");
    if (input.disabled) return;
    input.value = chip.textContent;
    document.getElementById("m-form").requestSubmit();
  });
});

// ---------- Cag degistirme ----------
const retroPage = document.getElementById("retro-page");
const modernPage = document.getElementById("modern-page");
const warp = document.getElementById("warp");
const warpText = document.getElementById("warp-text");
let switching = false;

function setEra(era) {
  document.body.dataset.era = era;
  const isModern = era === "2030";
  modernPage.hidden = !isModern;
  retroPage.hidden = isModern;
  document.title = isModern ? "RetroBot 2030" : "RetroBot 95 - Ana Sayfa";
  window.scrollTo(0, 0);
  const input = document.getElementById(isModern ? "m-input" : "input");
  input.focus({ preventScroll: true });
  const chat = isModern ? mChat : document.getElementById("chat");
  chat.scrollTop = chat.scrollHeight;
}

function travel(toEra) {
  if (switching) return;
  switching = true;
  warpText.innerHTML =
    toEra === "2030"
      ? "&gt;&gt; ZAMAN YOLCULUGU BASLATILIYOR &lt;&lt;<br>1996 &rarr; 2030"
      : "&lt;&lt; GERI SARILIYOR &gt;&gt;<br>2030 &rarr; 1996<br>(modem sesi: bip bip cizirti)";
  warp.classList.add("show");
  setTimeout(() => setEra(toEra), 550);
  setTimeout(() => {
    warp.classList.remove("show");
    switching = false;
  }, 1100);
}

document.getElementById("to-modern").addEventListener("click", () => travel("2030"));
document.getElementById("to-retro").addEventListener("click", () => travel("1996"));
