"""Página 3 — Créditos."""
import streamlit as st
import pandas as pd
from datetime import date
from utils import GLOBAL_CSS, brl, sidebar_header, status_badge
from db import (list_creditos, insert_credito, update_credito, delete_credito,
                list_fornecedores, list_notas, insert_movimentacao)

st.set_page_config(page_title="Créditos | GoGenetic", page_icon="💳", layout="wide")
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
sidebar_header()

st.markdown("""
<p class="page-title">💳 Créditos</p>
<p class="page-sub">Gestão de créditos válidos e expirados</p>
""", unsafe_allow_html=True)

fornecedores = list_fornecedores()
forn_map     = {f["id"]: f["nome"] for f in fornecedores}
forn_opts    = {f["nome"]: f["id"] for f in fornecedores}

# ── Sidebar filtros ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("**🔍 Filtros**")
    status_sel = st.multiselect("Status", ["VÁLIDO","EXPIRADO","UTILIZADO","CANCELADO"],
                                default=["VÁLIDO"])
    forn_filtro = st.selectbox("Fornecedor", ["Todos"] + list(forn_opts.keys()))
    forn_id_f   = forn_opts.get(forn_filtro) if forn_filtro != "Todos" else None

tab_lista, tab_novo, tab_consumo = st.tabs(["📋 Lista", "➕ Novo Crédito", "💸 Registrar Consumo"])

# ── Lista ─────────────────────────────────────────────────────────────────────
with tab_lista:
    creditos = list_creditos(status=status_sel or None, fornecedor_id=forn_id_f)

    if not creditos:
        st.info("Nenhum crédito encontrado para os filtros selecionados.")
    else:
        df = pd.DataFrame(creditos)
        df["valor_original"]  = pd.to_numeric(df["valor_original"],  errors="coerce").fillna(0)
        df["valor_utilizado"] = pd.to_numeric(df["valor_utilizado"], errors="coerce").fillna(0)
        df["saldo"]           = df["valor_original"] - df["valor_utilizado"]
        df["data_vencimento"] = pd.to_datetime(df["data_vencimento"], errors="coerce")
        df["fornecedor"]      = df["fornecedores"].apply(lambda x: x["nome"] if isinstance(x, dict) else "—")
        df["nf"]              = df["notas_fiscais"].apply(lambda x: f"NF {x['numero_nf']}" if isinstance(x, dict) else "—")

        st.markdown(f"<div class='section-title'>{len(df)} crédito(s) — Saldo total: {brl(df['saldo'].sum())}</div>",
                    unsafe_allow_html=True)

        for _, row in df.iterrows():
            hoje   = pd.Timestamp.today().normalize()
            venc   = row["data_vencimento"]
            dias_v = (venc - hoje).days if pd.notna(venc) else None
            alerta = "🔴" if dias_v is not None and dias_v <= 7 else ("🟡" if dias_v is not None and dias_v <= 30 else "🟢")
            if row["status"] != "VÁLIDO":
                alerta = ""

            with st.expander(f"{alerta} {row['fornecedor']}  ·  {row['nf']}  ·  Saldo: {brl(row['saldo'])}"):
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Valor Original",  brl(row["valor_original"]))
                c2.metric("Utilizado",        brl(row["valor_utilizado"]))
                c3.metric("Saldo",            brl(row["saldo"]))
                venc_str = venc.strftime("%d/%m/%Y") if pd.notna(venc) else "—"
                c4.markdown(f"**Vencimento:** {venc_str}")
                if dias_v is not None and row["status"] == "VÁLIDO":
                    c4.caption(f"{'⚠️ ' if dias_v <= 30 else ''}{dias_v} dias restantes")

                st.markdown(f"**Status:** {status_badge(row['status'])}", unsafe_allow_html=True)
                if row.get("observacoes"):
                    st.caption(f"Obs: {row['observacoes']}")

                col_e, col_exp, col_d = st.columns(3)
                if col_e.button("✏️ Editar status", key=f"est_{row['id']}"):
                    st.session_state[f"edit_cred_{row['id']}"] = True
                if row["status"] == "VÁLIDO":
                    if col_exp.button("⏰ Marcar Expirado", key=f"exp_{row['id']}"):
                        update_credito(row["id"], {"status": "EXPIRADO"})
                        st.rerun()
                if col_d.button("🗑️ Excluir", key=f"del_{row['id']}"):
                    delete_credito(row["id"])
                    st.rerun()

                if st.session_state.get(f"edit_cred_{row['id']}"):
                    with st.form(f"form_edit_cred_{row['id']}"):
                        novo_status = st.selectbox("Novo status", ["VÁLIDO","EXPIRADO","UTILIZADO","CANCELADO"])
                        nova_obs    = st.text_area("Observações", value=row.get("observacoes","") or "")
                        if st.form_submit_button("💾 Salvar"):
                            update_credito(row["id"], {"status": novo_status, "observacoes": nova_obs})
                            del st.session_state[f"edit_cred_{row['id']}"]
                            st.rerun()

# ── Novo Crédito ──────────────────────────────────────────────────────────────
with tab_novo:
    if not fornecedores:
        st.warning("Cadastre um fornecedor primeiro.")
    else:
        with st.form("form_novo_credito", clear_on_submit=True):
            st.markdown("**Dados do Crédito**")
            forn_sel  = st.selectbox("Fornecedor *", list(forn_opts.keys()))

            notas_forn = list_notas(fornecedor_id=forn_opts.get(forn_sel))
            nf_opts    = {"— Sem NF vinculada —": None}
            nf_opts.update({f"NF {n['numero_nf']}": n["id"] for n in notas_forn})

            nf_sel    = st.selectbox("Nota Fiscal (opcional)", list(nf_opts.keys()))
            col1, col2 = st.columns(2)
            valor     = col1.number_input("Valor do crédito (R$) *", min_value=0.01, step=0.01, format="%.2f")
            vencimento = col2.date_input("Data de vencimento *")
            obs       = st.text_area("Observações")
            submitted = st.form_submit_button("➕ Cadastrar Crédito", use_container_width=True)

            if submitted:
                insert_credito({
                    "fornecedor_id":  forn_opts[forn_sel],
                    "nota_fiscal_id": nf_opts[nf_sel],
                    "valor_original": float(valor),
                    "valor_utilizado": 0.0,
                    "data_vencimento": str(vencimento),
                    "status":         "VÁLIDO",
                    "observacoes":    obs or None,
                })
                st.success("✅ Crédito cadastrado!")
                st.rerun()

# ── Registrar Consumo ─────────────────────────────────────────────────────────
with tab_consumo:
    creditos_validos = list_creditos(status=["VÁLIDO"])
    if not creditos_validos:
        st.info("Nenhum crédito válido para registrar consumo.")
    else:
        cred_opts = {
            f"{(c.get('fornecedores') or {}).get('nome','?')} — NF {(c.get('notas_fiscais') or {}).get('numero_nf','—')} — Saldo: {brl((c['valor_original'] or 0) - (c['valor_utilizado'] or 0))}": c
            for c in creditos_validos
        }
        with st.form("form_consumo", clear_on_submit=True):
            cred_label = st.selectbox("Crédito *", list(cred_opts.keys()))
            cred_sel   = cred_opts[cred_label]
            saldo_disp = (cred_sel["valor_original"] or 0) - (cred_sel["valor_utilizado"] or 0)
            st.caption(f"Saldo disponível: {brl(saldo_disp)}")

            col1, col2 = st.columns(2)
            valor_uso  = col1.number_input("Valor consumido (R$) *", min_value=0.01,
                                           max_value=float(saldo_disp), step=0.01, format="%.2f")
            responsavel = col2.text_input("Responsável")
            obs_uso     = st.text_area("Observação")
            submitted   = st.form_submit_button("💸 Registrar Consumo", use_container_width=True)

            if submitted:
                novo_utilizado = (cred_sel["valor_utilizado"] or 0) + valor_uso
                novo_saldo     = (cred_sel["valor_original"] or 0) - novo_utilizado
                novo_status    = "UTILIZADO" if novo_saldo <= 0 else "VÁLIDO"

                update_credito(cred_sel["id"], {
                    "valor_utilizado": novo_utilizado,
                    "status": novo_status,
                })
                insert_movimentacao({
                    "credito_id":  cred_sel["id"],
                    "tipo":        "UTILIZAÇÃO",
                    "valor":       float(valor_uso),
                    "data":        str(date.today()),
                    "responsavel": responsavel or None,
                    "observacao":  obs_uso or None,
                })
                st.success(f"✅ Consumo de {brl(valor_uso)} registrado!")
                st.rerun()
