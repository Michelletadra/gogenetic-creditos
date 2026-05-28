"""Página 4 — Movimentações."""
import streamlit as st
import pandas as pd
from utils import GLOBAL_CSS, brl, sidebar_header
from db import list_movimentacoes

st.set_page_config(page_title="Movimentações | GoGenetic", page_icon="📋", layout="wide")
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
sidebar_header()

st.markdown("""
<p class="page-title">📋 Movimentações</p>
<p class="page-sub">Histórico completo de utilizações e estornos</p>
""", unsafe_allow_html=True)

movs = list_movimentacoes()

if not movs:
    st.info("Nenhuma movimentação registrada ainda.")
else:
    df = pd.DataFrame(movs)
    df["valor"]      = pd.to_numeric(df["valor"], errors="coerce").fillna(0)
    df["data"]       = pd.to_datetime(df["data"], errors="coerce")
    df["fornecedor"] = df["creditos"].apply(
        lambda x: (x.get("fornecedores") or {}).get("nome","—") if isinstance(x, dict) else "—"
    )

    # Filtros
    col1, col2 = st.columns(2)
    tipo_filtro = col1.multiselect("Tipo", ["UTILIZAÇÃO","ESTORNO","AJUSTE"], default=["UTILIZAÇÃO","ESTORNO","AJUSTE"])
    busca       = col2.text_input("🔎 Buscar fornecedor ou responsável")

    if tipo_filtro:
        df = df[df["tipo"].isin(tipo_filtro)]
    if busca:
        df = df[
            df["fornecedor"].str.contains(busca, case=False, na=False) |
            df["responsavel"].fillna("").str.contains(busca, case=False, na=False)
        ]

    st.markdown(f"<div class='section-title'>{len(df)} movimentação(ões) — Total: {brl(df['valor'].sum())}</div>",
                unsafe_allow_html=True)

    cores_tipo = {"UTILIZAÇÃO": "#EF4444", "ESTORNO": "#10B981", "AJUSTE": "#F59E0B"}

    df_show = df[["data","tipo","fornecedor","valor","responsavel","observacao"]].copy()
    df_show["data"]  = df_show["data"].dt.strftime("%d/%m/%Y")
    df_show["valor"] = df_show["valor"].apply(brl)
    df_show.columns = ["Data","Tipo","Fornecedor","Valor","Responsável","Observação"]

    st.dataframe(df_show, use_container_width=True, hide_index=True)

    # Exportar
    import io
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_show.to_excel(writer, index=False, sheet_name="Movimentações")
    st.download_button(
        label="📥 Exportar Excel",
        data=buf.getvalue(),
        file_name="movimentacoes_creditos.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
