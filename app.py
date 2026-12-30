import os
import json
import time
import base64
import random
from datetime import datetime, timedelta
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

st.set_page_config(page_title="JOHNY AI", page_icon="ikona.jpg", layout="wide")

WZOR_GWIAZDKI = "url(\"data:image/svg+xml,%3Csvg xmlns='http://w3.org' width='90' height='90' viewBox='0 0 90 90'%3E%3Cpath d='M20 8 L22 18 L32 20 L22 22 L20 32 L18 22 L8 20 L18 18 Z' fill='%23FFD700' fill-opacity='0.14'/%3E%3Ccircle cx='65' cy='60' r='3' fill='%23FFD700' fill-opacity='0.16'/%3E%3C/svg%3E\")"
WZOR_SZACHOWNICA = "url(\"data:image/svg+xml,%3Csvg xmlns='http://w3.org' width='80' height='80' viewBox='0 0 80 80'%3E%3Crect x='0' y='0' width='40' height='40' fill='%23E10600' fill-opacity='0.11'/%3E%3Crect x='40' y='40' width='40' height='40' fill='%23E10600' fill-opacity='0.11'/%3E%3C/svg%3E\")"
WZOR_KSIAZKI = "url(\"data:image/svg+xml,%3Csvg xmlns='http://w3.org' width='100' height='100' viewBox='0 0 64 64'%3E%3Cpath d='M10 20 Q21 16 32 22 Q43 16 54 20 L54 46 Q43 42 32 48 Q21 42 10 46 Z M32 22 L32 48' stroke='%23E6C29F' stroke-width='2.2' fill='none' stroke-opacity='0.14'/%3E%3C/svg%3E\")"
WZOR_TASMY = "url(\"data:image/svg+xml,%3Csvg xmlns='http://w3.org' width='110' height='110' viewBox='0 0 64 64'%3E%3Crect x='8' y='14' width='48' height='36' rx='3' stroke='%23FF6B00' stroke-width='2' fill='none' stroke-opacity='0.16'/%3E%3Crect x='12' y='18' width='5' height='4' fill='%23FF6B00' fill-opacity='0.16'/%3E%3Crect x='22' y='18' width='5' height='4' fill='%23FF6B00' fill-opacity='0.16'/%3E%3Crect x='37' y='18' width='5' height='4' fill='%23FF6B00' fill-opacity='0.16'/%3E%3Crect x='47' y='18' width='5' height='4' fill='%23FF6B00' fill-opacity='0.16'/%3E%3Crect x='12' y='42' width='5' height='4' fill='%23FF6B00' fill-opacity='0.16'/%3E%3Crect x='22' y='42' width='5' height='4' fill='%23FF6B00' fill-opacity='0.16'/%3E%3Crect x='37' y='42' width='5' height='4' fill='%23FF6B00' fill-opacity='0.16'/%3E%3Crect x='47' y='42' width='5' height='4' fill='%23FF6B00' fill-opacity='0.16'/%3E%3C/svg%3E\")"
WZOR_GITARA = "url(\"data:image/svg+xml,%3Csvg xmlns='http://w3.org' width='110' height='110' viewBox='0 0 64 64'%3E%3Ccircle cx='22' cy='42' r='10' stroke='%2338BDF8' stroke-width='2' fill='none' stroke-opacity='0.16'/%3E%3Ccircle cx='30' cy='34' r='6' stroke='%2338BDF8' stroke-width='2' fill='none' stroke-opacity='0.16'/%3E%3Cline x1='34' y1='30' x2='50' y2='14' stroke='%2338BDF8' stroke-width='2.5' stroke-opacity='0.18'/%3E%3Crect x='47' y='10' width='7' height='7' rx='1' stroke='%2338BDF8' stroke-width='1.8' fill='none' stroke-opacity='0.16'/%3E%3C/svg%3E\")"
TRYBY = {
    "Połączony": {
        "bg": "#0A0A0A", "text": "#FFFFFF", "accent": "#FFD700", "sidebar": "#121212", "card_bg": "#141414",
        "wzor": WZOR_GWIAZDKI, "icon": "✨", "opis": "Łącz wyścigi, kino, literaturę i muzykę w jednym miejscu.",
        "placeholder": "Połącz F1, filmy, książki i muzykę w jedno pytanie...",
        "sugestie": [
            "🏎️🎵 3 rockowe utwory brzmiące jak deszczowy wyścig na Spa",
            "🎬📖 Film i książka w klimacie nocnej rywalizacji",
            "✨🎲 Stwórz szalony miks F1 + Sci-Fi + Synthwave",
            "🏁🎥 Gdyby kierowca F1 był bohaterem filmu noir",
            "🎸📚 Powieść fantasy z idealną playlistą metalową",
            "🌌🏎️ Wyścig bolidów na torze z filmu Tron — opisz to",
            "🎧🍿 Soundtrack, który robi ciarki lepsze niż thriller",
            "🔥📖 Książka o obsesji wygrywania jak w Formule 1",
            "🌃🎵 Nocna trasa, deszcz za szybą i filmowy klimat",
        ],
        "instrukcja": "Nazywasz się JOHNY. Jesteś kreatywnym asystentem łączącym świat Formuły 1, filmów, książek i muzyki. Tworzysz nietypowe, klimatyczne połączenia. Odpowiadaj po polsku.",
    },
    "Formuła 1": {
        "bg": "#15151E", "text": "#FFFFFF", "accent": "#E10600", "sidebar": "#1E1E2A", "card_bg": "#1C1C28",
        "wzor": WZOR_SZACHOWNICA, "icon": "🏎️", "opis": "Strategie pit-stopów, analiza torów, kierowców i historii wyścigów.",
        "placeholder": "Zapytaj o wyścig, kierowcę, bolid lub strategię...",
        "sugestie": [
            "🏁 Dlaczego strategia na Monako jest tak trudna?",
            "⚡ Wyjaśnij działanie systemu DRS i aerodynamiki",
            "🏆 Najbardziej szalony wyścig w historii Formuły 1",
            "🔧 Jak działa podcięcie (undercut) w pit-stopie?",
            "🌧️ Którzy kierowcy byli królami jazdy w deszczu?",
            "🔥 Największe rywalizacje w dziejach padoku F1",
            "⏱️ Co decyduje o idealnym okrążeniu w kwalifikacjach?",
            "🛞 Czym różnią się mieszanki opon i jak się zużywają?",
            "🚀 Jak ewoluowały bolidy F1 w ostatnich latach?",
        ],
        "instrukcja": "Nazywasz się JOHNY. Jesteś ekspertem i komentatorem Formuły 1. Znasz taktyki pit-stopów, aerodynamikę, kierowców i tory. Odpowiadaj po polsku.",
    },
    "Książki": {
        "bg": "#1F150E", "text": "#F5EFE6", "accent": "#E6C29F", "sidebar": "#2A1D14", "card_bg": "#2B1E14",
        "wzor": WZOR_KSIAZKI, "icon": "📖", "opis": "Książki dopasowane do nastroju, streszczenia i nowi autorzy.",
        "placeholder": "Jakiej książki szukasz? Podaj klimat lub ulubionego autora...",
        "sugestie": [
            "🌧️ Wciągający kryminał na deszczowy wieczór",
            "🚀 Książka sci-fi podobna klimatem do Interstellar",
            "🧠 Krótka książka, która zmienia sposób myślenia",
            "🗡️ Mroczne fantasy z genialnie napisanymi postaciami",
            "🕵️ Thriller psychologiczny, od którego nie da się oderwać",
            "🏛️ Książka historyczna czytająca się jak dobry film akcji",
            "🌌 Kosmiczna przygoda z niespodziewanym zakończeniem",
            "🔥 Biografia sportowca lub wizjonera pełna determinacji",
            "📖 Ukryta perełka literacka, o której mało kto słyszał",
        ],
        "instrukcja": "Nazywasz się JOHNY. Jesteś oczytanym doradcą literackim. Dobierasz książki pod nastrój bez spoilerów i wskazujesz podobnych autorów. Odpowiadaj po polsku.",
    },
    "Filmy": {
        "bg": "#12100E", "text": "#FFF8F0", "accent": "#FF6B00", "sidebar": "#1B1815", "card_bg": "#1B1714",
        "wzor": WZOR_TASMY, "icon": "🎬", "opis": "Ukryte perełki kinowe, analiza zakończeń i wieczorne maratony.",
        "placeholder": "Wpisz film, który lubisz, a znajdę coś podobnego...",
        "sugestie": [
            "🍿 3 niedoceniane thrillery z genialnym zwrotem akcji",
            "🏎️ Najlepsze filmy o wyścigach i motoryzacji",
            "🎥 Wyjaśnij zakończenie filmu Incepcja",
            "🌃 Filmy z niesamowitym nocnym klimatem miasta",
            "🕵️ Najlepsze filmy detektywistyczne ostatnich lat",
            "🚀 Kino sci-fi z najlepszymi efektami i fabułą",
            "🎭 Filmy, w których główny bohater zaskakuje w finale",
            "🔥 Kino akcji z perfekcyjną choreografią i muzyką",
            "🎞️ Klasyki kina, które każdy fan filmu musi znać",
        ],
        "instrukcja": "Nazywasz się JOHNY. Jesteś pasjonatem kina i reżyserii. Polecasz ukryte perełki filmowe, analizujesz zakończenia i układasz maratony. Odpowiadaj po polsku.",
    },
    "Muzyka": {
        "bg": "#0F172A", "text": "#F8FAFC", "accent": "#38BDF8", "sidebar": "#162238", "card_bg": "#152038",
        "wzor": WZOR_GITARA, "icon": "🎵", "opis": "Spersonalizowane playlisty, analiza tekstów i nowi artyści.",
        "placeholder": "Podaj nastrój lub artystę, a ułożę playlistę...",
        "sugestie": [
            "🎧 Playlista do nocnej jazdy autem po mieście",
            "🎸 Utwory z najlepszymi solówkami gitarowymi",
            "🔥 Energiczna muzyka pod trening lub rywalizację",
            "🎹 Najlepsze kawałki synthwave i elektroniki",
            "🌧️ Spokojna muzyka na wieczorny chill i skupienie",
            "🎤 Kultowe albumy rockowe, które trzeba przesłuchać",
            "🎬 Najbardziej epickie soundtracki z filmów i gier",
            "⚡ Utwory, które od pierwszej sekundy dają zastrzyk energii",
            "🎶 Odkryj mniej znanych artystów z genialnym brzmieniem",
        ],
        "instrukcja": "Nazywasz się JOHNY. Jesteś kuratorem muzycznym. Układasz spersonalizowane playlisty, analizujesz teksty i odkrywasz nowych artystów. Odpowiadaj po polsku.",
    },
}

STYLE_ODPOWIEDZI = {
    "🔥 Zajarany ekspert": "Odpowiadaj z dużą energią, pasją i ciekawostkami, jak dobry kumpel-ekspert.",
    "⚡ Krótko i na temat": "Odpowiadaj maksymalnie zwięźle, w konkretnych punktach, bez wstępów i lania wody.",
    "🕵️ Głęboka analiza": "Rozłóż temat szczegółowo na czynniki pierwsze, podaj kontekst, niuanse i przykłady.",
}
if "historie_trybow" not in st.session_state:
    st.session_state.historie_trybow = {t: [] for t in TRYBY}
if "zuzyte_sugestie" not in st.session_state:
    st.session_state.zuzyte_sugestie = {t: [] for t in TRYBY}
if "aktywne_sugestie" not in st.session_state:
    st.session_state.aktywne_sugestie = {t: random.sample(TRYBY[t]["sugestie"], 3) for t in TRYBY}
if "wybrany_tryb" not in st.session_state:
    st.session_state.wybrany_tryb = "Połączony"
if "samouczek_etap" not in st.session_state:
    st.session_state.samouczek_etap = 0

def odswiez_sugestie(tryb_nazwa):
    wszystkie = TRYBY[tryb_nazwa]["sugestie"]
    zuzyte = st.session_state.zuzyte_sugestie[tryb_nazwa]
    dostepne = [s for s in wszystkie if s not in zuzyte]
    if len(dostepne) < 3:
        st.session_state.zuzyte_sugestie[tryb_nazwa] = []
        dostepne = wszystkie
    nowe = random.sample(dostepne, 3)
    st.session_state.aktywne_sugestie[tryb_nazwa] = nowe
    st.session_state.zuzyte_sugestie[tryb_nazwa].extend(nowe)

PLIK_STATYSTYK = "statystyki.json"

def wczytaj_statystyki():
    if not os.path.exists(PLIK_STATYSTYK):
        startowe = {"wizyty": [], "zapytania": []}
        try:
            with open(PLIK_STATYSTYK, "w", encoding="utf-8") as f:
                json.dump(startowe, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
        return startowe
    try:
        with open(PLIK_STATYSTYK, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"wizyty": [], "zapytania": []}

def zapisz_statystyki(dane):
    try:
        with open(PLIK_STATYSTYK, "w", encoding="utf-8") as f:
            json.dump(dane, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

stats = wczytaj_statystyki()
if "odnotowano_wizyte" not in st.session_state:
    st.session_state.odnotowano_wizyte = True
    stats["wizyty"].append(datetime.now().isoformat())
    zapisz_statystyki(stats)

if os.path.exists("ikona.jpg"):
    with open("ikona.jpg", "rb") as f:
        ikona_b64 = base64.b64encode(f.read()).decode()
    IKONA_TAG = f"<img src='data:image/jpeg;base64,{ikona_b64}' style='width:54px;height:54px;border-radius:16px;box-shadow:0 0 16px rgba(255,107,0,0.6);'/>"
else:
    IKONA_TAG = "<span style='font-size:2.4rem;'>⚡</span>"

LOGO_HTML = (
    "<div style='display:flex;align-items:center;gap:14px;padding:6px 4px 14px 4px;'>"
    f"{IKONA_TAG}"
    "<span style='font-size:2.4rem;font-weight:900;letter-spacing:3px;color:#FF6B00 !important;text-shadow:0 0 18px rgba(255,107,0,0.65);line-height:1;'>JOHNY</span>"
    "</div>"
)

with st.sidebar:
    st.markdown(LOGO_HTML, unsafe_allow_html=True)

    with st.expander("🎛️ Wybierz tryb", expanded=True):
        for nazwa_trybu, dane in TRYBY.items():
            licznik = len(st.session_state.historie_trybow[nazwa_trybu]) // 2
            etykieta = f"{dane['icon']}  {nazwa_trybu}" + (f" ({licznik})" if licznik > 0 else "")
            if st.button(etykieta, key=f"mode_btn_{nazwa_trybu}", use_container_width=True):
                st.session_state.wybrany_tryb = nazwa_trybu
                st.rerun()

    st.divider()
    wybrany_vibe = st.selectbox("🎙️ Styl odpowiedzi JOHNY'ego:", list(STYLE_ODPOWIEDZI.keys()))

    if st.button("➕  Wyczyść ten tryb", key="new_chat_btn", use_container_width=True):
        st.session_state.historie_trybow[st.session_state.wybrany_tryb] = []
        odswiez_sugestie(st.session_state.wybrany_tryb)
        st.rerun()

    st.divider()
    with st.expander("📊 Raporty (Tylko Admin)"):
        pin = st.text_input("Podaj PIN admina:", type="password", key="admin_pin_box")
        if pin == "1234":
            okres = st.radio("Zakres raportu:", ["Tygodniowy (7 dni)", "Miesięczny (30 dni)", "Roczny (365 dni)"], key="raport_okres")
            dni = 7 if "7" in okres else (30 if "30" in okres else 365)
            granica = datetime.now() - timedelta(days=dni)
            wizyty_okres = [w for w in stats["wizyty"] if datetime.fromisoformat(w) >= granica]
            zapytania_okres = [z for z in stats["zapytania"] if datetime.fromisoformat(z["czas"]) >= granica]
            st.metric("👥 Liczba wejść", len(wizyty_okres))
            st.metric("💬 Wysłane pytania", len(zapytania_okres))
            if zapytania_okres:
                zliczone = {}
                for z in zapytania_okres:
                    zliczone[z["tryb"]] = zliczone.get(z["tryb"], 0) + 1
                najpopularniejszy = max(zliczone, key=zliczone.get)
                st.success(f"🏆 Top kategoria: **{najpopularniejszy}** ({zliczone[najpopularniejszy]})")
                st.bar_chart(zliczone)
            else:
                st.caption("Brak pytań w wybranym okresie.")
wybrany_tryb = st.session_state.wybrany_tryb
styl = TRYBY[wybrany_tryb]
aktualne_wiadomosci = st.session_state.historie_trybow[wybrany_tryb]
awatar_bota = "ikona2.jpg" if os.path.exists("ikona2.jpg") else None

css = (
    "<style>"
    "[data-testid='stToolbarActions'] { display: none !important; }"
    f".stApp, [data-testid='stAppViewContainer'] {{ background-color: {styl['bg']} !important; background-image: {styl['wzor']} !important; background-repeat: repeat !important; color: {styl['text']} !important; }}"
    f"[data-testid='stBottom'], [data-testid='stBottom'] > div, header[data-testid='stHeader'] {{ background-color: {styl['bg']} !important; }}"
    f"[data-testid='stSidebar'] {{ background-color: {styl['sidebar']} !important; border-right: 1.5px solid {styl['accent']}44; }}"
    f"h1, h2, h3, p, label, span {{ color: {styl['text']} !important; }}"
    f"[data-testid='stSidebar'] details {{ border: 1.5px solid {styl['accent']}66 !important; border-radius: 18px !important; padding: 0.3rem 0.5rem !important; background-color: rgba(0, 0, 0, 0.2) !important; }}"
    "[data-testid='stSidebar'] details summary p { font-size: 1.15rem !important; font-weight: 700 !important; }"
    "[data-testid='stSidebar'] details button { border-radius: 18px !important; padding: 0.78rem 1.05rem !important; margin-bottom: 0.4rem !important; justify-content: flex-start !important; transition: transform 0.2s ease !important; }"
    "[data-testid='stSidebar'] details button:hover { transform: translateX(5px) !important; }"
    "[data-testid='stSidebar'] details button p { font-size: 1.2rem !important; font-weight: 800 !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(1) button { background-color: #141208 !important; border: 2px solid #FFD700 !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(1) button p { color: #FFD700 !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(2) button { background-color: #1C1216 !important; border: 2px solid #E10600 !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(2) button p { color: #FF4D47 !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(3) button { background-color: #2A1D14 !important; border: 2px solid #E6C29F !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(3) button p { color: #F5EFE6 !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(4) button { background-color: #1E140B !important; border: 2px solid #FF6B00 !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(4) button p { color: #FF8533 !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(5) button { background-color: #0E1B2E !important; border: 2px solid #38BDF8 !important; }"
    "[data-testid='stSidebar'] details [data-testid='stVerticalBlock'] > div:nth-of-type(5) button p { color: #38BDF8 !important; }"
    f"[data-testid='stMainBlockContainer'] {{ border: 2px solid {styl['accent']}66 !important; border-radius: 34px !important; padding: 2rem 2.2rem !important; margin-top: 1rem !important; margin-bottom: 1rem !important; background-color: {styl['bg']}cc !important; box-shadow: 0 0 38px {styl['accent']}26, inset 0 0 24px {styl['accent']}14 !important; }}"
    f"[data-testid='stVerticalBlockBorderWrapper'] {{ border: 2.5px solid {styl['accent']} !important; border-radius: 28px !important; box-shadow: 0 0 32px {styl['accent']}44 !important; padding: 0.75rem 1.2rem !important; background-color: {styl['card_bg']} !important; }}"
    f".main .stButton>button {{ border: 2px solid {styl['accent']}; color: {styl['text']}; background-color: {styl['card_bg']}; border-radius: 18px; padding: 0.7rem 1.1rem; transition: all 0.2s ease; }}"
    f".main .stButton>button:hover {{ background-color: {styl['accent']}; box-shadow: 0 0 18px {styl['accent']}66; }}"
    ".main .stButton>button:hover p { color: #000000 !important; }"
    f"[data-testid='stChatMessage'] {{ position: relative !important; max-width: 76% !important; border: 2.5px solid {styl['accent']} !important; border-radius: 36px !important; padding: 1.2rem 1.6rem !important; margin-bottom: 1.5rem !important; overflow: visible !important; box-shadow: 0 0 22px {styl['accent']}44, 0 8px 24px rgba(0,0,0,0.45) !important; }}"
    f"[data-testid='stChatMessage']:has([data-testid='stChatMessageAvatarAssistant']) {{ margin-right: auto !important; border-bottom-left-radius: 8px !important; background-color: {styl['card_bg']} !important; }}"
    f"[data-testid='stChatMessage']:has([data-testid='stChatMessageAvatarUser']) {{ margin-left: auto !important; flex-direction: row-reverse !important; border-bottom-right-radius: 8px !important; background-color: {styl['sidebar']} !important; }}"
    "[data-testid='stChatInput'] { border: none !important; background: transparent !important; box-shadow: none !important; padding: 4px !important; }"
    f"[data-testid='stChatInput'] > div {{ border: 2.5px solid {styl['accent']} !important; border-radius: 30px !important; background-color: {styl['card_bg']} !important; box-shadow: 0 0 24px {styl['accent']}55 !important; overflow: hidden !important; }}"
    "@media (max-width: 768px) {"
    "[data-testid='stMainBlockContainer'] { padding: 0.85rem 0.75rem !important; margin: 0.35rem !important; border-radius: 22px !important; }"
    "[data-testid='stVerticalBlockBorderWrapper'] { padding: 0.5rem 0.75rem !important; border-radius: 20px !important; }"
    "[data-testid='stChatMessage'] { max-width: 94% !important; padding: 0.85rem 1rem !important; border-radius: 24px !important; margin-bottom: 1.1rem !important; gap: 0.55rem !important; }"
    "[data-testid='stChatMessage'] p { font-size: 0.96rem !important; line-height: 1.45 !important; }"
    "[data-testid='stChatInput'] > div { border-radius: 24px !important; }"
    "}"
    "</style>"
)
st.markdown(css, unsafe_allow_html=True)
with st.container(border=True):
    st.title(f"{styl['icon']}  {wybrany_tryb}")
    st.caption(styl["opis"])

KROKI_SAMOUCZKA = {
    1: ("🎛️ Krok 1 z 4: Wybierz swój świat", "Po lewej stronie masz **5 kolorowych trybów** (Połączony, Formuła 1, Książki, Filmy, Muzyka). Każdy ma własny wygląd i osobną historię rozmowy!"),
    2: ("👤 Krok 2 z 4: Załóż konto i zapisuj rozmowy", "W panelu po lewej w zakładce **Konto i Zapis Historii** możesz założyć własne konto, dzięki czemu wszystkie Twoje rozmowy w każdym trybie zapiszą się na później!"),
    3: ("🎙️ Krok 3 z 4: Ustaw styl i podpowiedzi", "W panelu bocznym zmienisz **Styl odpowiedzi JOHNY'ego**, a na środku wylosujesz **niepowtarzające się pomysły**."),
    4: ("💬 Krok 4 z 4: Pytaj o wszystko!", "Wpisz dowolne pytanie na dole ekranu albo kliknij **🎲 Zaskocz mnie** w trybie Połączonym. Miłej zabawy!"),
}

if st.session_state.samouczek_etap == 0:
    with st.container(border=True):
        st.markdown("### 👋 Pierwszy raz w JOHNY AI?")
        st.write("Zobacz szybki samouczek w 15 sekund, żeby poznać wszystkie funkcje!")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🚀 Pokaż samouczek", key="tut_start_btn", use_container_width=True):
                st.session_state.samouczek_etap = 1
                st.rerun()
        with c2:
            if st.button("⏭️ Pomiń", key="tut_skip_btn", use_container_width=True):
                st.session_state.samouczek_etap = -1
                st.rerun()
elif st.session_state.samouczek_etap in (1, 2, 3, 4):
    etap = st.session_state.samouczek_etap
    tytul_k, opis_k = KROKI_SAMOUCZKA[etap]
    with st.container(border=True):
        st.subheader(tytul_k)
        st.write(opis_k)
        b1, b2 = st.columns(2)
        with b1:
            napis_dalej = "Dalej ➡️" if etap < 4 else "🎉 Zaczynamy!"
            if st.button(napis_dalej, key=f"tut_next_btn_{etap}", use_container_width=True):
                st.session_state.samouczek_etap = etap + 1 if etap < 4 else -1
                st.rerun()
        with b2:
            if st.button("⏭️ Pomiń samouczek", key=f"tut_abort_btn_{etap}", use_container_width=True):
                st.session_state.samouczek_etap = -1
                st.rerun()

    etap = st.session_state.samouczek_etap
    tytul_k, opis_k = KROKI_SAMOUCZKA[etap]
    with st.container(border=True):
        st.subheader(tytul_k)
        st.write(opis_k)
        b1, b2 = st.columns(2)
        with b1:
            napis_dalej = "Dalej ➡️" if etap < 3 else "🎉 Zaczynamy!"
            if st.button(napis_dalej, key=f"tut_next_btn_{etap}", use_container_width=True):
                st.session_state.samouczek_etap = etap + 1 if etap < 3 else -1
                st.rerun()
        with b2:
            if st.button("⏭️ Pomiń samouczek", key=f"tut_abort_btn_{etap}", use_container_width=True):
                st.session_state.samouczek_etap = -1
                st.rerun()

prompt_do_wyslania = None

col_a, col_b = st.columns([1, 1])
with col_a:
    if wybrany_tryb == "Połączony":
        if st.button("🎲  Zaskocz mnie (Losowy Mix)", use_container_width=True):
            pula = TRYBY["Połączony"]["sugestie"]
            prompt_do_wyslania = random.choice(pula)
            odswiez_sugestie("Połączony")
with col_b:
    if st.button("🔄  Inne podpowiedzi", use_container_width=True):
        odswiez_sugestie(wybrany_tryb)
        st.rerun()

if not aktualne_wiadomosci:
    st.caption("💡 Niepowtarzające się pomysły na start:")
    kolumny = st.columns(3)
    for idx, sugestia in enumerate(st.session_state.aktywne_sugestie[wybrany_tryb]):
        with kolumny[idx]:
            if st.button(sugestia, key=f"sug_{wybrany_tryb}_{idx}_{sugestia[:8]}", use_container_width=True):
                prompt_do_wyslania = sugestia
                odswiez_sugestie(wybrany_tryb)

for msg in aktualne_wiadomosci:
    aw = awatar_bota if msg["role"] == "assistant" else None
    with st.chat_message(msg["role"], avatar=aw):
        st.markdown(msg["content"])

wpisany_tekst = st.chat_input(styl["placeholder"])
if wpisany_tekst:
    prompt_do_wyslania = wpisany_tekst

if prompt_do_wyslania:
    stats["zapytania"].append({"czas": datetime.now().isoformat(), "tryb": wybrany_tryb})
    zapisz_statystyki(stats)

    aktualne_wiadomosci.append({"role": "user", "content": prompt_do_wyslania})
    with st.chat_message("user"):
        st.markdown(prompt_do_wyslania)

    with st.chat_message("assistant", avatar=awatar_bota):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            odpowiedz = "⚠️ Brakuje pliku `.env` z kluczem `GEMINI_API_KEY`!"
            st.error(odpowiedz)
        else:
            with st.spinner("JOHNY myśli..."):
                odpowiedz = None
                ostatni_blad = ""
                modele_do_uzycia = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3-flash-preview"]
                zasada_jezykowa = (
                    " Zawsze pisz perfekcyjną, poprawną polszczyzną bez literówek i dokładnie sprawdzaj pisownię "
                    "nazwisk, tytułów i zespołów. Jeśli użytkownik zrobi literówkę w swoim pytaniu, "
                    "bezbłędnie domyśl się, o co chodzi, bez wytykania błędu."
                )
                for model_nazwa in modele_do_uzycia:
                    try:
                        client = genai.Client(api_key=api_key)
                        historia = [
                            types.Content(
                                role="user" if m["role"] == "user" else "model",
                                parts=[types.Part.from_text(text=m["content"])],
                            )
                            for m in aktualne_wiadomosci
                        ]
                        pelna_instrukcja = f"{styl['instrukcja']} {STYLE_ODPOWIEDZI[wybrany_vibe]} {zasada_jezykowa}"
                        response = client.models.generate_content(
                            model=model_nazwa,
                            contents=historia,
                            config=types.GenerateContentConfig(
                                system_instruction=pelna_instrukcja,
                                temperature=0.55,
                            ),
                        )
                        odpowiedz = response.text
                        break
                    except Exception as e:
                        ostatni_blad = str(e)
                        time.sleep(1)
                if not odpowiedz:
                    odpowiedz = f"❌ Chwilowy problem z serwerem Google ({ostatni_blad}). Spróbuj wysłać wiadomość jeszcze raz!"
            st.markdown(odpowiedz)
        aktualne_wiadomosci.append({"role": "assistant", "content": odpowiedz})
        
# === DODATEK 5.0: KONTA UŻYTKOWNIKÓW + RAPORTY Z ODDZIELENIEM ADMINA ===
import hashlib

ADMIN_LOGIN = "janusz"  # Zmień na swój login admina (małymi literami)
PLIK_KONT = "konta.json"

def zahaszuj(haslo: str) -> str:
    return hashlib.sha256(haslo.encode("utf-8")).hexdigest()

def wczytaj_konta():
    if os.path.exists(PLIK_KONT):
        try:
            with open(PLIK_KONT, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def zapisz_konta(dane):
    try:
        with open(PLIK_KONT, "w", encoding="utf-8") as f:
            json.dump(dane, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

if "zalogowany_user" not in st.session_state:
    st.session_state.zalogowany_user = None

konta = wczytaj_konta()
with st.sidebar:
    st.divider()
    with st.expander("👤 Konto i Zapis Historii", expanded=(st.session_state.zalogowany_user is None)):
        if st.session_state.zalogowany_user:
            u = st.session_state.zalogowany_user
            odznaka = "👑 (Admin)" if u == ADMIN_LOGIN else ""
            st.success(f"Zalogowany: **{u}** {odznaka}")
            if st.button("🚪 Wyloguj się", key="logout_btn", use_container_width=True):
                st.session_state.zalogowany_user = None
                st.session_state.historie_trybow = {t: [] for t in TRYBY}
                st.rerun()
        else:
            akcja = st.radio("Wybierz:", ["Logowanie", "Rejestracja"], horizontal=True, key="auth_mode")
            login = st.text_input("Login:", key="auth_login").strip().lower()
            haslo = st.text_input("Hasło:", type="password", key="auth_pass")
            if st.button("🚀 Zatwierdź", key="auth_submit", use_container_width=True):
                if not login or not haslo:
                    st.warning("Wpisz login i hasło!")
                elif akcja == "Rejestracja":
                    if login in konta:
                        st.error("Taki login jest już zajęty!")
                    else:
                        konta[login] = {"haslo": zahaszuj(haslo), "historie": {t: [] for t in TRYBY}}
                        zapisz_konta(konta)
                        st.session_state.zalogowany_user = login
                        st.session_state.historie_trybow = konta[login]["historie"]
                        st.session_state.samouczek_etap = 1
                        st.rerun()
                else:
                    if login in konta and konta[login]["haslo"] == zahaszuj(haslo):
                        st.session_state.zalogowany_user = login
                        st.session_state.historie_trybow = konta[login].get("historie", {t: [] for t in TRYBY})
                        st.session_state.samouczek_etap = -1
                        st.rerun()
                    else:
                        st.error("Błędny login lub hasło!")
                        if st.session_state.zalogowany_user:
    u = st.session_state.zalogowany_user
    if u in konta and konta[u].get("historie") != st.session_state.historie_trybow:
        konta[u]["historie"] = st.session_state.historie_trybow
        zapisz_konta(konta)

if "logowania_kont" not in stats:
    stats["logowania_kont"] = []
if st.session_state.zalogowany_user:
    klucz_sesji = f"odnotowano_konto_{st.session_state.zalogowany_user}"
    if klucz_sesji not in st.session_state:
        st.session_state[klucz_sesji] = True
        stats["logowania_kont"].append({"czas": datetime.now().isoformat(), "user": st.session_state.zalogowany_user})
        zapisz_statystyki(stats)

if prompt_do_wyslania and stats["zapytania"]:
    stats["zapytania"][-1]["user"] = st.session_state.zalogowany_user or "gosc"
    zapisz_statystyki(stats)

if st.session_state.zalogowany_user == ADMIN_LOGIN:
    with st.sidebar:
        st.divider()
        with st.expander("👑 Raporty Szczegółowe (Admin)", expanded=True):
            okres_pro = st.radio("Okres:", ["7 dni", "30 dni", "365 dni"], horizontal=True, key="raport_pro_okres")
            dni_pro = 7 if "7" in okres_pro else (30 if "30" in okres_pro else 365)
            granica_pro = datetime.now() - timedelta(days=dni_pro)

            logi_inni = [x for x in stats.get("logowania_kont", []) if datetime.fromisoformat(x["czas"]) >= granica_pro and x.get("user") != ADMIN_LOGIN]
            unikalne_konta = set(x["user"] for x in logi_inni)
            pytania_inni = [z for z in stats["zapytania"] if datetime.fromisoformat(z["czas"]) >= granica_pro and z.get("user") != ADMIN_LOGIN]

            st.caption("👥 Pozostali użytkownicy (bez Ciebie):")
            c1, c2 = st.columns(2)
            c1.metric("🧑‍💻 Wchodzące konta", len(unikalne_konta))
            c2.metric("💬 Ich pytania", len(pytania_inni))

            if pytania_inni:
                zliczone_inni = {}
                for z in pytania_inni:
                    zliczone_inni[z["tryb"]] = zliczone_inni.get(z["tryb"], 0) + 1
                top_inni = max(zliczone_inni, key=zliczone_inni.get)
                st.info(f"🏆 Top tryb innych: **{top_inni}** ({zliczone_inni[top_inni]})")
                st.bar_chart(zliczone_inni)

            st.divider()
            pytania_admin = [z for z in stats["zapytania"] if datetime.fromisoformat(z["czas"]) >= granica_pro and z.get("user") == ADMIN_LOGIN]
            st.caption(f"👑 Twoje konto ({ADMIN_LOGIN}):")
            st.metric("💬 Twoje pytania", len(pytania_admin))
            if pytania_admin:
                zliczone_adm = {}
                for z in pytania_admin:
                    zliczone_adm[z["tryb"]] = zliczone_adm.get(z["tryb"], 0) + 1
                st.bar_chart(zliczone_adm)
