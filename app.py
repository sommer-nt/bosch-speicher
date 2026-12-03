"""Bosch Speicher – Speicherauswahl Wärmepumpe (Streamlit).

Start lokal:   streamlit run app.py
Server:        deploy/ (Docker + nginx, siehe deploy/ANLEITUNG.md)

Optional mit Passwort: Umgebungsvariable SPEICHER_PASSWORT.
"""
from __future__ import annotations

import hashlib
import hmac
import os

import streamlit as st

st.set_page_config(page_title="Bosch Speicher", page_icon="💧", layout="wide")

from speicher.browser import browser  # noqa: E402
from speicher.seite import seite  # noqa: E402

try:
    DUNKEL = st.context.theme.type == "dark"
except Exception:  # noqa: BLE001
    DUNKEL = False
try:
    _ua = st.context.headers.get("User-Agent", "") or ""
except Exception:  # noqa: BLE001
    _ua = ""
MOBIL = any(t in _ua for t in ("iPhone", "iPod", "Android", "Mobile"))

F = dict(seite="#1a1c1d", kachel="#2e3033", linie="#43464a", text="#ffffff", leise="#a4abb3",
         akzent="#56b0ff", akzent_bg="rgba(86,176,255,.14)", gruen="#5ec27e", gelb="#ffdf6b", rot="#ff6a6a") if DUNKEL else \
    dict(seite="#ffffff", kachel="#ffffff", linie="#e0e2e5", text="#000000", leise="#71767c",
         akzent="#007bc0", akzent_bg="#e8f1ff", gruen="#00884a", gelb="#8a5a00", rot="#ed0007")

# Bosch-Stil (angelehnt an den Bosch Brand Guide): Supergraphic als Farbband oben, Bosch Red im Schriftzug,
# Bosch Blue als Akzent, eckige Formen, flache Flächen.
st.markdown(f"""<style>
.stApp {{background:{F['seite']}}}
header[data-testid="stHeader"] {{background:transparent}}
.block-container {{padding-top:2.6rem; max-width:min(1600px, 98vw)}}
.superband {{position:fixed; top:0; left:0; right:0; height:6px; z-index:999990;
            background:linear-gradient(90deg,#ed0007 0%,#9e2896 25%,#007bc0 50%,#18837e 75%,#00884a 100%)}}
.marke {{font-weight:700; font-size:22px; letter-spacing:.5px; color:#ed0007; line-height:1.1;
        padding-bottom:12px; border-bottom:1px solid {F['linie']}}}
.marke span {{color:{F['text']}; font-weight:400; font-size:20px; letter-spacing:0; margin-left:10px;
             padding-left:12px; border-left:1px solid {F['linie']}}}
.marke small {{display:block; font-size:12px; font-weight:400; color:{F['leise']}; letter-spacing:0; margin-top:6px}}
.g-zeile {{display:flex; justify-content:space-between; font-size:13px; padding:4px 0;
          border-bottom:1px solid {F['linie']}; color:{F['text']}}}
.g-zeile span {{color:{F['leise']}}}
h1, h2, h3, h4 {{font-weight:700 !important}}
</style><div class="superband"></div>""", unsafe_allow_html=True)


def _passwort() -> str | None:
    for name in ("SPEICHER_PASSWORT",):
        if os.environ.get(name, "").strip():
            return os.environ[name].strip()
        try:
            wert = str(st.secrets[name]).strip()
            if wert:
                return wert
        except Exception:  # noqa: BLE001 – keine Secrets hinterlegt
            pass
    return None


PASSWORT = _passwort()
PRUEFWERT = hmac.new(PASSWORT.encode(), b"bosch-speicher-anmeldung", hashlib.sha256).hexdigest() if PASSWORT else ""

def _titel_mit_schalter(anmeldung: str | None, key: str) -> str | None:
    k1, k2 = st.columns([8, 1])
    k1.markdown('<div class="marke">BOSCH <span>Speicherauswahl</span><small>Wärmepumpe → Speicher → E-Heizer</small></div>',
                unsafe_allow_html=True)
    with k2:
        return browser(DUNKEL, anmeldung, key=key)


if PASSWORT and not st.session_state.get("sp_angemeldet"):
    gemerkt = _titel_mit_schalter(None, "bs_browser_login")
    if gemerkt and hmac.compare_digest(gemerkt, PRUEFWERT):     # Tab war schon angemeldet (z. B. Farbwechsel)
        st.session_state.sp_angemeldet = True
        st.rerun()
    with st.form("anmelden", border=False):
        eingabe = st.text_input("Passwort", type="password")
        if st.form_submit_button("Anmelden", type="primary", icon=":material/login:"):
            if eingabe and hmac.compare_digest(eingabe, PASSWORT):
                st.session_state.sp_angemeldet = True
                st.rerun()
            st.error("Passwort falsch.")
    st.stop()

seite(F, DUNKEL, MOBIL, kopf_rechts=lambda: browser(DUNKEL, PRUEFWERT or None, key="bs_browser"))
