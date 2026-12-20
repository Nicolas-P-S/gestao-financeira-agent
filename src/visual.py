"""Elementos visuais da interface: estilos, banner, cartões e ícones."""

import base64
import unicodedata
from functools import lru_cache
from html import escape
from pathlib import Path

import streamlit as st


PASTA_ASSETS = Path(__file__).resolve().parent.parent / "assets"


ICONES_CATEGORIA = {
    "alimentacao": "🍽️",
    "transporte": "🚗",
    "moradia": "🏠",
    "contas fixas": "🧾",
    "saude": "💊",
    "educacao": "📚",
    "lazer": "🎬",
    "compras": "🛍️",
    "outros": "📦",
}

# status do agente -> (rótulo, cor do texto, cor de fundo, emoji)
ESTILO_STATUS = {
    "NORMAL": ("Tudo sob controle", "#065F46", "#D1FAE5", "✅"),
    "PREVENTIVO": ("Atenção ao limite", "#92400E", "#FEF3C7", "⚠️"),
    "EXCESSO": ("Limite excedido", "#991B1B", "#FEE2E2", "🚨"),
    "DEFICIT": ("Déficit", "#991B1B", "#FEE2E2", "🔻"),
}


CSS = """
<style>
.block-container { padding-top: 3.5rem; }

/* Banner */
.fa-hero {
    display: flex; align-items: center; justify-content: space-between;
    gap: 1.5rem; padding: 1.6rem 2rem; margin-bottom: 1.2rem;
    border-radius: 1.25rem; color: #FFFFFF;
    background: linear-gradient(120deg, #0B3D3A 0%, #087F73 55%, #14B8A6 100%);
    box-shadow: 0 10px 30px rgba(8, 127, 115, .25);
}
.fa-hero h1 {
    color: #FFFFFF; font-size: 2rem; font-weight: 800;
    margin: 0 0 .35rem 0; padding: 0;
}
.fa-hero p { color: #D7F5F0; margin: 0 0 .9rem 0; font-size: 1rem; }
.fa-hero img { width: 260px; max-width: 38%; flex-shrink: 0; }
.fa-pill {
    display: inline-block; padding: .35rem .85rem; border-radius: 999px;
    font-weight: 700; font-size: .9rem;
}
@media (max-width: 800px) { .fa-hero img { display: none; } }

/* Cartões de indicadores */
.fa-kpi {
    background: rgba(128, 145, 155, .07);
    border: 1px solid rgba(128, 145, 155, .25); border-radius: 1rem;
    padding: 1.1rem 1.2rem; height: 100%;
    box-shadow: 0 2px 10px rgba(22, 43, 59, .05);
    transition: transform .15s ease, box-shadow .15s ease;
}
.fa-kpi:hover { transform: translateY(-2px); box-shadow: 0 8px 22px rgba(22, 43, 59, .09); }
.fa-kpi-topo { display: flex; align-items: center; gap: .6rem; margin-bottom: .55rem; }
.fa-kpi-icone {
    width: 2.3rem; height: 2.3rem; border-radius: .75rem;
    display: flex; align-items: center; justify-content: center; font-size: 1.2rem;
}
.fa-kpi-rotulo { opacity: .75; font-size: .9rem; font-weight: 600; }
.fa-kpi-valor { font-size: 1.55rem; font-weight: 800; line-height: 1.2; }
.fa-kpi-dica { opacity: .6; font-size: .8rem; margin-top: .25rem; }

/* Estado vazio */
.fa-vazio { text-align: center; padding: 1rem 0 .5rem 0; opacity: .8; }
.fa-vazio img { width: 150px; margin-bottom: .4rem; }

/* Recomendação */
.fa-dica {
    display: flex; gap: .8rem; align-items: flex-start;
    background: rgba(20, 184, 166, .10); border-left: 4px solid #14B8A6;
    border-radius: .75rem; padding: .9rem 1rem;
}
.fa-dica span { font-size: 1.5rem; line-height: 1; }

/* Barra lateral */
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #FFFFFF; }
</style>
"""


def aplicar_estilo():
    st.markdown(CSS, unsafe_allow_html=True)


@lru_cache(maxsize=None)
def imagem_base64(nome):
    """Lê um SVG de assets/ e devolve como data URI para usar em <img>."""
    dados = (PASTA_ASSETS / nome).read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(dados).decode()


def caminho_asset(nome):
    return str(PASTA_ASSETS / nome)


def _normalizar(texto):
    sem_acento = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem_acento if not unicodedata.combining(c)).strip().lower()


def icone_categoria(categoria):
    return ICONES_CATEGORIA.get(_normalizar(categoria), "💸")


def com_icone(categoria):
    return f"{icone_categoria(categoria)}  {categoria}"


def renderizar_banner(resultado):

    if resultado["limite"] > 0:
        rotulo, cor, fundo, emoji = ESTILO_STATUS.get(
            resultado["status"], (resultado["status"], "#162B3B", "#FFFFFF", "•")
        )
        pill = (
            f'<span class="fa-pill" style="color:{cor};background:{fundo}">'
            f"{emoji} {escape(rotulo)}</span>"
        )
    else:
        pill = (
            '<span class="fa-pill" style="color:#134E4A;background:#CCFBF1">'
            "👋 Configure seu orçamento na barra lateral para começar</span>"
        )

    st.markdown(
        f"""
        <div class="fa-hero">
            <div>
                <h1>Visão geral</h1>
                <p>Acompanhe seu orçamento, seus gastos e a análise do agente financeiro.</p>
                {pill}
            </div>
            <img src="{imagem_base64('banner.svg')}" alt="Ilustração de carteira e gráfico em alta">
        </div>
        """,
        unsafe_allow_html=True,
    )


def cartao_indicador(coluna, icone, rotulo, valor, dica="", cor_fundo="#ECFDF9", cor_valor="inherit"):
    coluna.markdown(
        f"""
        <div class="fa-kpi">
            <div class="fa-kpi-topo">
                <div class="fa-kpi-icone" style="background:{cor_fundo}">{icone}</div>
                <div class="fa-kpi-rotulo">{escape(rotulo)}</div>
            </div>
            <div class="fa-kpi-valor" style="color:{cor_valor}">{escape(valor)}</div>
            <div class="fa-kpi-dica">{escape(dica) or "&nbsp;"}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def estado_vazio(mensagem, imagem):
    st.markdown(
        f"""
        <div class="fa-vazio">
            <img src="{imagem_base64(imagem)}" alt="">
            <div>{escape(mensagem)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def caixa_recomendacao(texto):
    st.markdown(
        f'<div class="fa-dica"><span>💡</span><div>{escape(texto)}</div></div>',
        unsafe_allow_html=True,
    )
