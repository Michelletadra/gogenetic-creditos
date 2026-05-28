"""Dashboard principal — Sistema de Créditos GoGenetic."""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
from utils import GLOBAL_CSS, brl, sidebar_header, get_authenticator, ASSETS
from db import list_creditos, list_fornecedores

st.set_page_config(page_title="Créditos | GoGenetic", page_icon="💳", layout="wide")
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

# ── Login ─────────────────────────────────────────────────────────────────────
authenticator = get_authenticator()
authenticator.login(location="main")

if st.session_state.get("authentication_status") is False:
    st.error("❌ Usuário ou senha incorretos.")
    st.stop()
elif st.session_state.get("authentication_status") is None:
    st.markdown("""
    <div style='text-align:center;margin-top:60px'>
        <p style='color:#7E16B8;font-size:1.3rem;font-weight:700'>💳 Sistema de Créditos</p>
        <p style='color:#8B6BAE;font-size:.95rem'>Grupo GoGenetic</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Sidebar ───────────────────────────────────────────────────────────────────
sidebar_header()
with st.sidebar:
    st.markdown("**🧭 Navegação**")
    st.page_link("app.py",                      label="🏠 Dashboard")
    st.page_link("pages/1_Fornecedores.py",      label="🏢 Fornecedores")
    st.page_link("pages/2_Notas_Fiscais.py",     label="📄 Notas Fiscais")
    st.page_link("pages/3_Creditos.py",          label="💳 Créditos")
    st.page_link("pages/4_Movimentacoes.py",     label="📋 Movimentações")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<p class="page-title">💳 Sistema de Créditos</p>
<p class="page-sub">Visão geral · Grupo GoGenetic</p>
""", unsafe_allow_html=True)

# ── Carrega dados ─────────────────────────────────────────────────────────────
with st.spinner("Carregando..."):
    creditos = list_creditos()

if not creditos:
    st.info("📭 Nenhum crédito cadastrado ainda. Comece cadastrando um fornecedor.")
    st.stop()

df = pd.DataFrame(creditos)
df["valor_original"]  = pd.to_numeric(df["valor_original"],  errors="coerce").fillna(0)
df["valor_utilizado"] = pd.to_numeric(df["valor_utilizado"], errors="coerce").fillna(0)
df["saldo"]           = df["valor_original"] - df["valor_utilizado"]
df["data_vencimento"] = pd.to_datetime(df["data_vencimento"], errors="coerce")
df["fornecedor"]      = df["fornecedores"].apply(lambda x: x["nome"] if isinstance(x, dict) else "—")

hoje = pd.Timestamp.today().normalize()
df_validos   = df[df["status"] == "VÁLIDO"]
df_expirados = df[df["status"] == "EXPIRADO"]
df_vencendo  = df_validos[df_validos["data_vencimento"] <= hoje + timedelta(days=30)]

# ── KPIs ──────────────────────────────────────────────────────────────────────
st.markdown("<div class='section-title'>Resumo Geral</div>", unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""<div class='kpi-card'>
    <div style='font-size:.75rem;color:#8B6BAE;text-transform:uppercase;letter-spacing:1px'>Saldo Válido</div>
    <div style='font-size:1.5rem;font-weight:800;color:#10B981'>{brl(df_validos['saldo'].sum())}</div>
    <div style='font-size:.8rem;color:#6B7280'>{len(df_validos)} créditos</div>
    </div>""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""<div class='kpi-card'>
    <div style='font-size:.75rem;color:#8B6BAE;text-transform:uppercase;letter-spacing:1px'>Total Expirado</div>
    <div style='font-size:1.5rem;font-weight:800;color:#EF4444'>{brl(df_expirados['saldo'].sum())}</div>
    <div style='font-size:.8rem;color:#6B7280'>{len(df_expirados)} créditos</div>
    </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""<div class='kpi-card'>
    <div style='font-size:.75rem;color:#8B6BAE;text-transform:uppercase;letter-spacing:1px'>Vencendo em 30 dias</div>
    <div style='font-size:1.5rem;font-weight:800;color:#F59E0B'>{brl(df_vencendo['saldo'].sum())}</div>
    <div style='font-size:.8rem;color:#6B7280'>{len(df_vencendo)} créditos</div>
    </div>""", unsafe_allow_html=True)

with c4:
    total_utilizado = df["valor_utilizado"].sum()
    total_original  = df["valor_original"].sum()
    pct = (total_utilizado / total_original * 100) if total_original > 0 else 0
    st.markdown(f"""<div class='kpi-card'>
    <div style='font-size:.75rem;color:#8B6BAE;text-transform:uppercase;letter-spacing:1px'>Total Utilizado</div>
    <div style='font-size:1.5rem;font-weight:800;color:#7E16B8'>{brl(total_utilizado)}</div>
    <div style='font-size:.8rem;color:#6B7280'>{pct:.1f}% do total</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Alertas de vencimento ─────────────────────────────────────────────────────
if not df_vencendo.empty:
    st.markdown("<div class='section-title'>⚠️ Alertas — Vencendo nos próximos 30 dias</div>", unsafe_allow_html=True)
    for _, row in df_vencendo.iterrows():
        dias = (row["data_vencimento"] - hoje).days
        cor  = "#EF4444" if dias <= 7 else "#F59E0B"
        st.markdown(f"""
        <div style='background:#fff;border-left:4px solid {cor};border-radius:8px;
                    padding:10px 16px;margin-bottom:8px;display:flex;
                    justify-content:space-between;align-items:center'>
          <div>
            <b>{row['fornecedor']}</b>
            <span style='color:#8B6BAE;font-size:.85rem;margin-left:12px'>
              Vence em {dias} dia{'s' if dias != 1 else ''}
              ({row['data_vencimento'].strftime('%d/%m/%Y') if pd.notna(row['data_vencimento']) else '—'})
            </span>
          </div>
          <b style='color:{cor}'>{brl(row['saldo'])}</b>
        </div>
        """, unsafe_allow_html=True)

# ── Gráficos ──────────────────────────────────────────────────────────────────
st.markdown("<div class='section-title'>Análises</div>", unsafe_allow_html=True)
col1, col2 = st.columns(2)

with col1:
    st.markdown("**Top 10 Fornecedores — Saldo válido**")
    df_top = df_validos.groupby("fornecedor")["saldo"].sum().reset_index()
    df_top = df_top.sort_values("saldo", ascending=False).head(10)
    if not df_top.empty:
        fig = px.bar(df_top, x="saldo", y="fornecedor", orientation="h",
                     color_discrete_sequence=["#7E16B8"],
                     labels={"saldo": "Saldo (R$)", "fornecedor": ""})
        fig.update_layout(yaxis=dict(autorange="reversed"),
                          plot_bgcolor="#fff", paper_bgcolor="#fff",
                          margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("**Créditos por Status**")
    df_status = df.groupby("status")["saldo"].sum().reset_index()
    cores_status = {"VÁLIDO": "#10B981", "EXPIRADO": "#EF4444",
                    "UTILIZADO": "#6B7280", "CANCELADO": "#F59E0B"}
    if not df_status.empty:
        fig2 = px.pie(df_status, names="status", values="saldo",
                      color="status", color_discrete_map=cores_status,
                      hole=0.4)
        fig2.update_layout(plot_bgcolor="#fff", paper_bgcolor="#fff",
                           margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig2, use_container_width=True)
