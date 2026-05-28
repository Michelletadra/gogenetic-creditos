"""Página 1 — Fornecedores."""
import streamlit as st
import pandas as pd
from utils import GLOBAL_CSS, brl, sidebar_header, status_badge
from db import (list_fornecedores, insert_fornecedor, update_fornecedor,
                delete_fornecedor, list_creditos)

st.set_page_config(page_title="Fornecedores | GoGenetic", page_icon="🏢", layout="wide")
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
sidebar_header()

st.markdown("""
<p class="page-title">🏢 Fornecedores</p>
<p class="page-sub">Cadastro centralizado de fornecedores</p>
""", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_lista, tab_novo = st.tabs(["📋 Lista", "➕ Novo Fornecedor"])

# ── Lista ─────────────────────────────────────────────────────────────────────
with tab_lista:
    busca = st.text_input("🔎 Buscar fornecedor", placeholder="Digite o nome...")
    fornecedores = list_fornecedores()

    if busca:
        fornecedores = [f for f in fornecedores if busca.lower() in f["nome"].lower()]

    if not fornecedores:
        st.info("Nenhum fornecedor cadastrado ainda.")
    else:
        for f in fornecedores:
            creditos = list_creditos(fornecedor_id=f["id"])
            saldo_valido = sum(
                (c["valor_original"] or 0) - (c["valor_utilizado"] or 0)
                for c in creditos if c["status"] == "VÁLIDO"
            )
            with st.expander(f"🏢 {f['nome']}  —  Saldo: {brl(saldo_valido)}"):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**Tipo:** {f.get('tipo','—')} &nbsp;|&nbsp; **CPF/CNPJ:** {f.get('cpf_cnpj','—') or '—'}")
                    if f.get("contato"):
                        st.markdown(f"**Contato:** {f['contato']}")
                    if f.get("observacoes"):
                        st.markdown(f"**Obs:** {f['observacoes']}")
                    # Créditos resumo
                    validos   = [c for c in creditos if c["status"] == "VÁLIDO"]
                    expirados = [c for c in creditos if c["status"] == "EXPIRADO"]
                    st.markdown(f"✅ **{len(validos)}** crédito(s) válido(s) &nbsp;|&nbsp; ❌ **{len(expirados)}** expirado(s)")

                with col2:
                    if st.button("✏️ Editar", key=f"edit_{f['id']}"):
                        st.session_state[f"editando_{f['id']}"] = True

                # Formulário de edição inline
                if st.session_state.get(f"editando_{f['id']}"):
                    with st.form(f"form_edit_{f['id']}"):
                        st.markdown("**Editar fornecedor**")
                        nome    = st.text_input("Nome",     value=f["nome"])
                        tipo    = st.selectbox("Tipo",      ["PF","PJ","Instituição"],
                                               index=["PF","PJ","Instituição"].index(f.get("tipo","PF")))
                        cpf     = st.text_input("CPF/CNPJ", value=f.get("cpf_cnpj","") or "")
                        contato = st.text_input("Contato",  value=f.get("contato","") or "")
                        obs     = st.text_area("Observações", value=f.get("observacoes","") or "")
                        c1, c2, c3 = st.columns(3)
                        salvar   = c1.form_submit_button("💾 Salvar",   use_container_width=True)
                        cancelar = c2.form_submit_button("❌ Cancelar", use_container_width=True)
                        excluir  = c3.form_submit_button("🗑️ Excluir",  use_container_width=True, type="primary")

                        if salvar:
                            update_fornecedor(f["id"], {"nome": nome, "tipo": tipo,
                                                        "cpf_cnpj": cpf, "contato": contato,
                                                        "observacoes": obs})
                            st.success("✅ Salvo!")
                            del st.session_state[f"editando_{f['id']}"]
                            st.rerun()
                        if cancelar:
                            del st.session_state[f"editando_{f['id']}"]
                            st.rerun()
                        if excluir:
                            delete_fornecedor(f["id"])
                            st.success("🗑️ Excluído!")
                            st.rerun()

# ── Novo Fornecedor ───────────────────────────────────────────────────────────
with tab_novo:
    with st.form("form_novo_fornecedor", clear_on_submit=True):
        st.markdown("**Dados do fornecedor**")
        nome    = st.text_input("Nome *", placeholder="Nome completo ou razão social")
        col1, col2 = st.columns(2)
        tipo    = col1.selectbox("Tipo", ["PF", "PJ", "Instituição"])
        cpf     = col2.text_input("CPF/CNPJ", placeholder="Opcional")
        contato = st.text_input("Contato", placeholder="E-mail, telefone...")
        obs     = st.text_area("Observações", placeholder="Informações adicionais...")
        submitted = st.form_submit_button("➕ Cadastrar Fornecedor", use_container_width=True)

        if submitted:
            if not nome.strip():
                st.error("Nome é obrigatório.")
            else:
                insert_fornecedor({"nome": nome.strip(), "tipo": tipo,
                                   "cpf_cnpj": cpf or None, "contato": contato or None,
                                   "observacoes": obs or None})
                st.success(f"✅ Fornecedor **{nome}** cadastrado!")
                st.rerun()
