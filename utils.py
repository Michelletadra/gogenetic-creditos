"""Utilitários compartilhados."""
import bcrypt
import streamlit as st
import streamlit_authenticator as stauth
from pathlib import Path

ASSETS = Path(__file__).parent / "assets"

# ── CSS Global ────────────────────────────────────────────────────────────────
GLOBAL_CSS = """
<style>
[data-testid="stAppViewContainer"] { background: #F7F5FF; }
[data-testid="stSidebar"] { background: #1A0A2E; }
[data-testid="stSidebar"] * { color: #E8E0FF !important; }
.page-title { font-size:1.6rem; font-weight:800; color:#1A0A2E; margin-bottom:2px; }
.page-sub   { font-size:.9rem;  color:#8B6BAE; margin-bottom:20px; }
.section-title { font-size:1rem; font-weight:700; color:#7E16B8;
                 border-left:4px solid #7E16B8; padding-left:10px;
                 margin:20px 0 12px 0; }
.kpi-card { background:#fff; border-radius:12px; padding:16px 20px;
            box-shadow:0 2px 8px rgba(126,22,184,0.08); }
.kpi-positive { color:#10B981 !important; font-weight:700; }
.kpi-negative { color:#EF4444 !important; font-weight:700; }
</style>
"""

# ── Formatação ────────────────────────────────────────────────────────────────
def brl(v) -> str:
    try:
        return f"R$ {float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "R$ 0,00"

def status_badge(status: str) -> str:
    cores = {
        "VÁLIDO":    ("#10B981", "#D1FAE5"),
        "EXPIRADO":  ("#EF4444", "#FEE2E2"),
        "UTILIZADO": ("#6B7280", "#F3F4F6"),
        "CANCELADO": ("#F59E0B", "#FEF3C7"),
    }
    cor, bg = cores.get(status, ("#6B7280", "#F3F4F6"))
    return f'<span style="background:{bg};color:{cor};padding:2px 10px;border-radius:12px;font-size:.8rem;font-weight:600">{status}</span>'

# ── Autenticação ──────────────────────────────────────────────────────────────
_HASH = "$2b$12$lps5s0dBc/0dPNDuOHsKOesTq1zB/plaildClr3yVKJtTyiZAy20O"
CREDENTIALS = {
    "usernames": {
        "michelle": {"name": "Michelle Tadra",        "email": "michelle@gogenetic.com.br",      "password": _HASH},
        "neto":     {"name": "Silvino Souza Neto",    "email": "souza.neto@gogenetic.com.br",    "password": _HASH},
        "joseneis": {"name": "Joseneis Ribeiro Lima", "email": "jo@gogenetic.com.br",            "password": _HASH},
        "vania":    {"name": "Vânia Pankievicz",      "email": "vania@gogenetic.com.br",         "password": _HASH},
        "eduardo":  {"name": "Eduardo Balsanelli",    "email": "balsanelli@gogenetic.com.br",    "password": _HASH},
        "amanda":   {"name": "Amanda Mara S. Souza",  "email": "amanda@gogenetic.com.br",        "password": _HASH},
    }
}

def get_authenticator() -> stauth.Authenticate:
    if "_authenticator" not in st.session_state:
        st.session_state["_authenticator"] = stauth.Authenticate(
            CREDENTIALS,
            cookie_name="gogenetic_creditos_auth",
            cookie_key="gogenetic_creditos_2026",
            cookie_expiry_days=30,
            auto_hash=False,
        )
    return st.session_state["_authenticator"]

def require_auth():
    if not st.session_state.get("authentication_status"):
        st.error("🔒 Faça login na página inicial para acessar.")
        st.stop()

def sidebar_header():
    require_auth()
    with st.sidebar:
        st.image(str(ASSETS / "logo_gg.png"), use_column_width=True)
        st.markdown("<hr style='border:none;border-top:1px solid rgba(126,22,184,0.3);margin:12px 0'>", unsafe_allow_html=True)
        nome = st.session_state.get("name", "")
        st.caption(f"👤 {nome}")
        get_authenticator().logout("Sair", location="sidebar")
        st.markdown("<hr style='border:none;border-top:1px solid rgba(126,22,184,0.3);margin:12px 0'>", unsafe_allow_html=True)
