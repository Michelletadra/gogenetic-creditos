"""Página 2 — Notas Fiscais."""
import streamlit as st
import pandas as pd
from utils import GLOBAL_CSS, brl, sidebar_header
from db import list_notas, insert_nota, update_nota, delete_nota, list_fornecedores

st.set_page_config(page_title="Notas Fiscais | GoGenetic", page_icon="📄", layout="wide")
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
sidebar_header()

st.markdown("""
<p class="page-title">📄 Notas Fiscais</p>
<p class="page-sub">Todas as NFs organizadas por fornecedor</p>
""", unsafe_allow_html=True)

fornecedores = list_fornecedores()
forn_map     = {f["id"]: f["nome"] for f in fornecedores}
forn_opts    = {f["nome"]: f["id"] for f in fornecedores}

tab_lista, tab_nova = st.tabs(["📋 Lista", "➕ Nova NF"])

# ── Lista ─────────────────────────────────────────────────────────────────────
with tab_lista:
    col1, col2 = st.columns([2, 1])
    busca         = col1.text_input("🔎 Buscar NF ou fornecedor")
    forn_filtro   = col2.selectbox("Filtrar por fornecedor", ["Todos"] + list(forn_opts.keys()))

    forn_id_filtro = forn_opts.get(forn_filtro) if forn_filtro != "Todos" else None
    notas = list_notas(fornecedor_id=forn_id_filtro)

    if busca:
        notas = [n for n in notas
                 if busca.lower() in n["numero_nf"].lower()
                 or busca.lower() in (n.get("fornecedores") or {}).get("nome", "").lower()]

    if not notas:
        st.info("Nenhuma nota fiscal encontrada.")
    else:
        df = pd.DataFrame(notas)
        df["fornecedor"]    = df["fornecedores"].apply(lambda x: x["nome"] if isinstance(x, dict) else "—")
        df["data_emissao"]  = pd.to_datetime(df["data_emissao"], errors="coerce")
        df["valor_total"]   = pd.to_numeric(df["valor_total"], errors="coerce").fillna(0)

        st.markdown(f"<div class='section-title'>{len(df)} nota(s) fiscal(is)</div>", unsafe_allow_html=True)

        for _, row in df.iterrows():
            with st.expander(f"📄 NF {row['numero_nf']}  —  {row['fornecedor']}  —  {brl(row['valor_total'])}"):
                c1, c2, c3 = st.columns([2, 2, 1])
                c1.markdown(f"**Fornecedor:** {row['fornecedor']}")
                c2.markdown(f"**Data emissão:** {row['data_emissao'].strftime('%d/%m/%Y') if pd.notna(row['data_emissao']) else '—'}")
                c1.markdown(f"**Valor:** {brl(row['valor_total'])}")
                if row.get("observacoes"):
                    st.markdown(f"**Obs:** {row['observacoes']}")

                if c3.button("🗑️ Excluir", key=f"del_nf_{row['id']}"):
                    delete_nota(row["id"])
                    st.rerun()

# ── Nova NF ───────────────────────────────────────────────────────────────────
with tab_nova:
    if not fornecedores:
        st.warning("Cadastre um fornecedor primeiro.")
    else:
        with st.form("form_nova_nf", clear_on_submit=True):
            st.markdown("**Dados da Nota Fiscal**")
            forn_sel  = st.selectbox("Fornecedor *", list(forn_opts.keys()))
            col1, col2 = st.columns(2)
            numero_nf = col1.text_input("Número da NF *", placeholder="Ex: 7601")
            valor     = col2.number_input("Valor total (R$)", min_value=0.0, step=0.01, format="%.2f")
            data_em   = col1.date_input("Data de emissão")
            obs       = st.text_area("Observações")
            submitted = st.form_submit_button("➕ Cadastrar NF", use_container_width=True)

            if submitted:
                if not numero_nf.strip():
                    st.error("Número da NF é obrigatório.")
                else:
                    insert_nota({
                        "numero_nf":     numero_nf.strip(),
                        "fornecedor_id": forn_opts[forn_sel],
                        "data_emissao":  str(data_em),
                        "valor_total":   float(valor),
                        "observacoes":   obs or None,
                    })
                    st.success(f"✅ NF {numero_nf} cadastrada!")
                    st.rerun()
