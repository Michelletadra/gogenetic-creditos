"""Cliente Supabase compartilhado."""
import os
import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

def _secret(key: str) -> str:
    val = os.getenv(key)
    if val:
        return val
    try:
        return st.secrets[key]
    except Exception:
        return ""

@st.cache_resource
def get_supabase() -> Client:
    url = _secret("SUPABASE_URL")
    key = _secret("SUPABASE_KEY")
    return create_client(url, key)

# ── Fornecedores ──────────────────────────────────────────────────────────────
def list_fornecedores():
    return get_supabase().table("fornecedores").select("*").order("nome").execute().data

def get_fornecedor(id: str):
    r = get_supabase().table("fornecedores").select("*").eq("id", id).single().execute()
    return r.data

def insert_fornecedor(data: dict):
    return get_supabase().table("fornecedores").insert(data).execute().data

def update_fornecedor(id: str, data: dict):
    return get_supabase().table("fornecedores").update(data).eq("id", id).execute().data

def delete_fornecedor(id: str):
    return get_supabase().table("fornecedores").delete().eq("id", id).execute().data

# ── Notas Fiscais ─────────────────────────────────────────────────────────────
def list_notas(fornecedor_id: str = None):
    q = get_supabase().table("notas_fiscais").select("*, fornecedores(nome)").order("data_emissao", desc=True)
    if fornecedor_id:
        q = q.eq("fornecedor_id", fornecedor_id)
    return q.execute().data

def insert_nota(data: dict):
    return get_supabase().table("notas_fiscais").insert(data).execute().data

def update_nota(id: str, data: dict):
    return get_supabase().table("notas_fiscais").update(data).eq("id", id).execute().data

def delete_nota(id: str):
    return get_supabase().table("notas_fiscais").delete().eq("id", id).execute().data

# ── Créditos ──────────────────────────────────────────────────────────────────
def list_creditos(status: list = None, fornecedor_id: str = None):
    q = get_supabase().table("creditos").select(
        "*, fornecedores(nome), notas_fiscais(numero_nf)"
    ).order("data_vencimento")
    if status:
        q = q.in_("status", status)
    if fornecedor_id:
        q = q.eq("fornecedor_id", fornecedor_id)
    return q.execute().data

def insert_credito(data: dict):
    return get_supabase().table("creditos").insert(data).execute().data

def update_credito(id: str, data: dict):
    return get_supabase().table("creditos").update(data).eq("id", id).execute().data

def delete_credito(id: str):
    return get_supabase().table("creditos").delete().eq("id", id).execute().data

# ── Movimentações ─────────────────────────────────────────────────────────────
def list_movimentacoes(credito_id: str = None):
    q = get_supabase().table("movimentacoes").select(
        "*, creditos(fornecedor_id, fornecedores(nome))"
    ).order("created_at", desc=True)
    if credito_id:
        q = q.eq("credito_id", credito_id)
    return q.execute().data

def insert_movimentacao(data: dict):
    return get_supabase().table("movimentacoes").insert(data).execute().data
