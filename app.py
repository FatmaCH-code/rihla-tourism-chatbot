
import os, json, html as _html
import requests
import gradio as gr

try:                                    # optional: read RIHLA_API_URL / RIHLA_API_KEY from a .env file
    from dotenv import load_dotenv; load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
except ImportError:
    pass
DEFAULT_URL = os.getenv("RIHLA_API_URL", "")
DEFAULT_KEY = os.getenv("RIHLA_API_KEY", "")

LANG_LABEL = {"en": "English", "fr": "Français", "ar": "العربية"}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Inter:wght@400;500;600&family=Amiri:wght@400;700&display=swap');
:root { --ivory:#f7f4ee; --paper:#fffdf9; --ink:#1c2420; --muted:#7c766c; --line:#e6dfd2; --green:#1f4d3f; --green-d:#143429; --gold:#b08d57; --gold-l:#d9c39a; }
body, .gradio-container { background: var(--ivory) !important; }
.gradio-container { max-width: 1280px !important; margin: 0 auto !important; font-family: 'Inter', 'Amiri', system-ui, sans-serif !important; color: var(--ink); }
.serif { font-family: 'Cormorant Garamond', 'Amiri', Georgia, serif; }

/* ---------- masthead ---------- */
#mast { position: relative; overflow: hidden; border-radius: 18px; padding: 34px 40px 30px; background: var(--green-d);
        color: #f3ecdd; border: 1px solid #0e251d; box-shadow: 0 24px 48px -30px rgba(20,52,41,.65); }
#mast::before { content:""; position:absolute; right:-60px; top:-60px; width:420px; height:420px; opacity:.16; pointer-events:none;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='70' height='70' viewBox='0 0 70 70'%3E%3Cg fill='none' stroke='%23d9c39a' stroke-width='.8'%3E%3Cpath d='M35 5l8.8 21.2L65 35l-21.2 8.8L35 65l-8.8-21.2L5 35l21.2-8.8z'/%3E%3Crect x='19' y='19' width='32' height='32' transform='rotate(45 35 35)'/%3E%3Ccircle cx='35' cy='35' r='7'/%3E%3C/g%3E%3C/svg%3E");
        -webkit-mask-image: radial-gradient(circle at 70% 30%, #000 0%, transparent 70%); mask-image: radial-gradient(circle at 70% 30%, #000 0%, transparent 70%); }
#mast .eyebrow { font-size: 11px; letter-spacing: .32em; text-transform: uppercase; color: var(--gold-l); font-weight: 500; }
#mast h1 { margin: 12px 0 0; font-family: 'Cormorant Garamond', Georgia, serif; font-weight: 600; font-size: 54px; line-height: 1; letter-spacing: -.01em; color: #fbf6ea; }
#mast h1 .ar { font-family: 'Amiri', serif; font-weight: 400; font-size: 40px; color: var(--gold-l); margin-left: 14px; }
#mast .rule { width: 64px; height: 1px; background: var(--gold); margin: 18px 0 14px; }
#mast p { margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-style: italic; font-size: 20px; color: #ddd3bf; max-width: 640px; }
#mast .stats { position: absolute; right: 40px; bottom: 30px; display: flex; gap: 28px; text-align: right; }
#mast .stats div { border-left: 1px solid rgba(217,195,154,.35); padding-left: 22px; }
#mast .stats b { display: block; font-family: 'Cormorant Garamond', serif; font-weight: 600; font-size: 30px; color: #fbf6ea; line-height: 1.1; }
#mast .stats span { font-size: 10.5px; letter-spacing: .22em; text-transform: uppercase; color: var(--gold-l); }
@media (max-width: 900px) { #mast .stats { display: none; } #mast h1 { font-size: 42px; } }

/* ---------- conversation ---------- */
#chat { background: var(--paper) !important; border: 1px solid var(--line) !important; border-radius: 16px !important; box-shadow: none !important; }
#chat .message, #chat .message * { unicode-bidi: plaintext; text-align: start; }
#chat .message { font-size: 15px; line-height: 1.7; border-radius: 14px !important; }
#chat .message.user, #chat [data-testid="user"] { background: var(--green) !important; color: #f7f1e3 !important; border: none !important; }
#chat .message.user *, #chat [data-testid="user"] * { color: #f7f1e3 !important; }
#chat .message.bot, #chat [data-testid="bot"] { background: #fff !important; border: 1px solid var(--line) !important; color: var(--ink) !important; }
#composer textarea { unicode-bidi: plaintext; font-size: 15px !important; background: var(--paper) !important; }
#send { background: var(--green) !important; color: #f7f1e3 !important; border: none !important; letter-spacing: .08em; text-transform: uppercase; font-size: 12.5px !important; font-weight: 600 !important; }
#send:hover { background: var(--green-d) !important; }

/* ---------- status line ---------- */
.meta { display: flex; flex-wrap: wrap; align-items: center; gap: 0; margin: 4px 2px 2px; min-height: 26px; font-size: 12.5px; color: var(--muted); }
.meta .it { padding: 0 14px; border-left: 1px solid var(--line); } .meta .it:first-child { padding-left: 0; border-left: none; }
.meta .k { font-size: 10px; letter-spacing: .2em; text-transform: uppercase; color: var(--gold); margin-right: 6px; font-weight: 600; }
.meta .v { color: var(--ink); font-weight: 500; }
.meta .off { color: #9a3412; }

/* ---------- side panel ---------- */
.panel { background: var(--paper) !important; border: 1px solid var(--line) !important; border-radius: 16px !important; }
.side-title { display: flex; align-items: center; gap: 12px; margin: 22px 2px 12px; font-size: 10.5px; letter-spacing: .3em; text-transform: uppercase; color: var(--gold); font-weight: 600; }
.side-title::after { content: ""; flex: 1; height: 1px; background: var(--line); }
.src-card { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 14px 16px 12px; margin-bottom: 10px; transition: border-color .2s, box-shadow .2s; }
.src-card:hover { border-color: var(--gold-l); box-shadow: 0 12px 24px -20px rgba(28,36,32,.5); }
.src-head { display: flex; align-items: baseline; gap: 10px; }
.src-n { font-family: 'Cormorant Garamond', serif; font-size: 22px; font-weight: 600; color: var(--gold); line-height: 1; }
.src-title { flex: 1; font-family: 'Cormorant Garamond', 'Amiri', serif; font-size: 19px; font-weight: 600; color: var(--ink) !important; text-decoration: none !important; }
.src-title:hover { color: var(--green) !important; }
.tag { font-size: 9.5px; letter-spacing: .18em; padding: 2px 7px; border: 1px solid var(--line); border-radius: 4px; color: var(--muted); }
.bar { height: 2px; background: #f0ebe1; margin: 10px 0 10px; } .bar > span { display: block; height: 100%; background: var(--gold); }
.snippet { font-size: 13px; line-height: 1.6; color: #4b5049; unicode-bidi: plaintext; text-align: start; }
.src-foot { display: flex; justify-content: space-between; margin-top: 10px; font-size: 10.5px; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.src-empty { border: 1px dashed var(--gold-l); border-radius: 12px; padding: 26px 18px; text-align: center; font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 17px; color: var(--muted); }
#footer { text-align: center; font-size: 11px; letter-spacing: .08em; color: var(--muted); margin: 18px 0 6px; }
#footer .dot { color: var(--gold); margin: 0 8px; }
.conn { display: flex; align-items: center; gap: 8px; font-size: 12px; letter-spacing: .04em; color: var(--muted); margin: 2px 4px 0; }
#conn-acc { margin-top: 18px; background: transparent !important; border: 1px solid var(--line) !important; border-radius: 12px !important; }
#conn-acc > button, #conn-acc .label-wrap { font-size: 10.5px !important; letter-spacing: .3em; text-transform: uppercase; color: var(--gold) !important; font-weight: 600; }
.conn .led { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
"""

# ---------------------------------------------------------------- HTML pieces
def render_hero(passages=None, articles=None):
    p = f"{passages:,}" if passages else "—"
    a = f"{articles:,}" if articles else "—"
    return f"""<div id="mast">
  <div class="eyebrow">Multilingual Tourism Assistant · English · Français · العربية</div>
  <h1>Rihla<span class="ar">رحلة</span></h1>
  <div class="rule"></div>
  <p>Attractions, itineraries and local customs, answered from Wikipedia and always with their sources.</p>
  <div class="stats"><div><b>{p}</b><span>passages</span></div><div><b>{a}</b><span>articles</span></div><div><b>3</b><span>languages</span></div></div>
</div>"""

def status_html(text, ok):
    color = "#1f4d3f" if ok else "#9a3412"
    return f'<div class="conn"><span class="led" style="background:{color}"></span><span>{_html.escape(text)}</span></div>'

PLACEHOLDER = """<div style="text-align:center;padding:40px 10px;color:#7c766c">
  <div style="font-family:'Cormorant Garamond',serif;font-size:30px;font-weight:600;color:#1c2420">Where shall we travel today?</div>
  <div style="width:40px;height:1px;background:#b08d57;margin:14px auto"></div>
  <div style="font-size:14px;line-height:1.8">Ask about places, food, festivals or how to get around.<br>
  Posez votre question en français <span style="color:#b08d57">·</span> <span style="font-family:Amiri,serif;font-size:16px">اطرح سؤالك بالعربية</span></div></div>"""
EMPTY_SRC = '<div class="src-empty">The passages behind each answer will appear here.</div>'
EMPTY_META = '<div class="meta"></div>'
FOOTER = ('<div id="footer">Wikipedia · Wikimedia dump 2023-11-01 · CC BY-SA<span class="dot">◆</span>'
          'Master IA — Université Mohamed Khider, Biskra<span class="dot">◆</span>Answers may contain errors: please check the sources</div>')
EXAMPLES = ["What can I visit in Tlemcen?", "Plan a 3-day itinerary in the Algerian Sahara.",
            "Que visiter à Ghardaïa et dans la vallée du M'Zab ?", "Quelles sont les spécialités culinaires de Constantine ?",
            "ما هي أهم المعالم السياحية في قسنطينة؟", "ما هو الطبق التقليدي في الجزائر؟"]

def sources_html(hits):
    if hits is None:
        return '<div class="src-empty">Retrieval is off: the model answers from its own memory and may invent facts.</div>'
    if not hits: return EMPTY_SRC
    top = hits[0]["score"]; cards = []
    for h in hits:
        pct = max(8, min(100, int(100 * (h["score"] - 0.5) / max(top - 0.5, 1e-6))))
        snip = _html.escape(h["text"][:230]) + ("…" if len(h["text"]) > 230 else "")
        cards.append(f"""<div class="src-card"><div class="src-head"><span class="src-n">{h['n']}</span>
          <a class="src-title" href="{_html.escape(h['url'])}" target="_blank" dir="auto">{_html.escape(h['title'])}</a>
          <span class="tag">{h['lang'].upper()}</span></div>
          <div class="bar"><span style="width:{pct}%"></span></div>
          <div class="snippet" dir="auto">{snip}</div>
          <div class="src-foot"><span>{h['topic']}</span><span>relevance {h['score']:.3f}</span></div></div>""")
    return "".join(cards)

def meta_html(m, secs=None):
    it = lambda k, v, cls="v": f'<span class="it"><span class="k">{k}</span><span class="{cls}">{v}</span></span>'
    parts = [it("Language", LANG_LABEL.get(m["lang"], m["lang"])), it("Intent", f"{m['topic']} · {int(100 * m['conf'])}%"),
             it("Model", m["model"]),
             it("Retrieval", "RAG · e5") if m["use_rag"] else it("Retrieval", "off", "off"),
             it("Time", f"{secs:.1f} s" if secs is not None else "…")]
    return '<div class="meta">' + "".join(parts) + "</div>"

# ---------------------------------------------------------------- talking to the Colab server
def connect(url, key):
    url = (url or "").strip().rstrip("/")
    if not url:
        return render_hero(), status_html("Not connected: paste the URL printed by the Colab notebook.", False)
    try:
        r = requests.get(url + "/health", headers={"x-api-key": key.strip()}, timeout=15)
        if r.status_code == 401: return render_hero(), status_html("Wrong API key.", False)
        r.raise_for_status(); h = r.json()
        return render_hero(h["passages"], h["articles"]), status_html(f"Connected · {h['model']} · {h['gpu']}", True)
    except Exception as e:
        return render_hero(), status_html(f"Cannot reach the server ({type(e).__name__}). Is the Colab cell running?", False)

def history_pairs(history):
    pairs = []
    for i in range(len(history) - 1):
        if history[i]["role"] == "user" and history[i + 1]["role"] == "assistant" and isinstance(history[i]["content"], str):
            pairs.append([history[i]["content"], str(history[i + 1]["content"])])
    return pairs

def chat_fn(message, history, use_rag, k, url, key):
    history = list(history or [])
    if not (message or "").strip():
        yield history, gr.update(), gr.update(), ""; return
    payload = {"message": message, "history": history_pairs(history)[-2:], "use_rag": bool(use_rag), "k": int(k)}
    history += [{"role": "user", "content": message}, {"role": "assistant", "content": ""}]
    src, meta, m = EMPTY_SRC, EMPTY_META, None
    yield history, src, meta, ""
    try:
        with requests.post((url or "").strip().rstrip("/") + "/chat", json=payload, headers={"x-api-key": (key or "").strip()},
                           stream=True, timeout=(15, 600)) as r:
            if r.status_code == 401: raise RuntimeError("wrong API key")
            r.raise_for_status(); r.encoding = "utf-8"
            for line in r.iter_lines(decode_unicode=True):
                if not line: continue
                ev = json.loads(line)
                if ev["type"] == "meta":
                    m = ev; src = sources_html(ev["hits"]); meta = meta_html(m)
                elif ev["type"] == "token":
                    history[-1]["content"] = ev["text"]
                elif ev["type"] == "done" and m:
                    meta = meta_html(m, ev["seconds"])
                yield history, src, meta, ""
    except Exception as e:
        history[-1]["content"] = f"⚠️ The server did not answer ({e}). Check that the Colab notebook is still running, then reconnect."
        yield history, src, meta, ""

# ---------------------------------------------------------------- layout
theme = gr.themes.Base(primary_hue=gr.themes.colors.emerald, neutral_hue=gr.themes.colors.stone,
                       font=[gr.themes.GoogleFont("Inter"), "Amiri", "system-ui", "sans-serif"], radius_size="md").set(
    body_background_fill="#f7f4ee", body_text_color="#1c2420", block_background_fill="#fffdf9", block_border_color="#e6dfd2",
    block_shadow="none", border_color_primary="#e6dfd2", input_background_fill="#fffdf9", input_border_color="#e6dfd2",
    button_primary_background_fill="#1f4d3f", button_primary_background_fill_hover="#143429", button_primary_text_color="#f7f1e3",
    button_secondary_background_fill="#fffdf9", button_secondary_border_color="#d9c39a", button_secondary_text_color="#1f4d3f",
    checkbox_background_color_selected="#1f4d3f", checkbox_border_color_selected="#1f4d3f", slider_color="#b08d57",
    block_label_text_color="#7c766c", block_title_text_color="#7c766c")
FORCE_LIGHT = """() => { const u = new URL(window.location); if (u.searchParams.get('__theme') !== 'light') { u.searchParams.set('__theme', 'light'); window.location.replace(u.href); } }"""

with gr.Blocks(theme=theme, css=CSS, js=FORCE_LIGHT, title="Rihla · Multilingual Tourism Assistant") as demo:
    hero = gr.HTML(render_hero())
    with gr.Row(equal_height=False):
        with gr.Column(scale=7):
            chat = gr.Chatbot(type="messages", height=560, show_label=False, elem_id="chat", placeholder=PLACEHOLDER, show_copy_button=True)
            meta = gr.HTML(EMPTY_META)
            with gr.Row(elem_id="composer"):
                msg = gr.Textbox(placeholder="Ask anything  ·  Posez votre question  ·  اطرح سؤالك", show_label=False,
                                 container=False, scale=9, autofocus=True, lines=1, max_lines=4)
                send = gr.Button("Ask", variant="primary", scale=1, min_width=100, elem_id="send")
            gr.Examples(EXAMPLES, inputs=msg, label="Suggestions")
        with gr.Column(scale=4):
            status = gr.HTML(status_html("Connecting…", False))
            gr.HTML('<div class="side-title">Settings</div>')
            with gr.Group(elem_classes="panel"):
                use_rag = gr.Checkbox(value=True, label="Answer from the knowledge base (RAG)")
                k_sl = gr.Slider(1, 8, value=4, step=1, label="Passages to retrieve")
            clear = gr.Button("New conversation", variant="secondary")
            gr.HTML('<div class="side-title">Sources</div>')
            src = gr.HTML(EMPTY_SRC)
            with gr.Accordion("Connection", open=not DEFAULT_URL, elem_id="conn-acc"):     # hidden unless .env is empty
                url_box = gr.Textbox(value=DEFAULT_URL, label="API URL (from Colab)", placeholder="https://....trycloudflare.com")
                key_box = gr.Textbox(value=DEFAULT_KEY, label="API key (from Colab)", type="password")
                connect_btn = gr.Button("Connect", variant="secondary")
    gr.HTML(FOOTER)

    connect_btn.click(connect, [url_box, key_box], [hero, status])
    demo.load(connect, [url_box, key_box], [hero, status])
    ins, outs = [msg, chat, use_rag, k_sl, url_box, key_box], [chat, src, meta, msg]
    send.click(chat_fn, ins, outs); msg.submit(chat_fn, ins, outs)
    clear.click(lambda: ([], EMPTY_SRC, EMPTY_META, ""), None, outs)

if __name__ == "__main__":
    demo.queue().launch(inbrowser=True)