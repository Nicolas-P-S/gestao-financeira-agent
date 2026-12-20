
import math
import os
import random
from pathlib import Path

import streamlit as st

from src.agent import AgenteFinanceiro
from src.memory import MemoriaFinanceira, MemoriaTemporaria
from src.dashboard import moeda, renderizar_dashboard
from src.simulacao import ESTADOS, executar_simulacao
from src.visual import imagem_base64


RAIZ = Path(__file__).resolve().parent

CATEGORIAS = (
    "Alimentação",
    "Transporte",
    "Moradia",
    "Contas Fixas",
    "Saúde",
    "Educação",
    "Lazer",
    "Compras",
    "Outros",
)


def criar_agente():

    # Durante a simulação o agente usa uma memória temporária, guardada
    # só nesta aba do navegador: nada vai para o JSON e, ao dar F5,
    # a simulação some e os dados reais voltam.
    if "simulacao" in st.session_state:

        return AgenteFinanceiro(
            MemoriaTemporaria(st.session_state["simulacao"])
        )

    caminho = os.environ.get(
        "FINAGENT_DATA_PATH",
        str(RAIZ / "data" / "estado_financeiro.json")
    )

    memoria = MemoriaFinanceira(caminho)

    return AgenteFinanceiro(memoria)



def formulario_orcamento(agente, estado):

    # Trocar a versão recria os campos com os valores salvos
    # (usado depois da simulação, que muda o orçamento).
    versao = st.session_state.get("versao_orcamento", 0)

    st.subheader("Orçamento")

    with st.form("form_orcamento"):

        receita = st.number_input(
            "Receita mensal (R$)",
            min_value=0.0,
            value=float(estado["receita_mensal"]),
            step=100.0,
            format="%.2f",
            key=f"receita_{versao}"
        )

        limite = st.number_input(
            "Limite de despesas (R$)",
            min_value=0.0,
            value=float(estado["limite_despesas"]),
            step=100.0,
            format="%.2f",
            key=f"limite_{versao}"
        )

        dividas = st.number_input(
            "Dívidas (R$)",
            min_value=0.0,
            value=float(estado["dividas"]),
            step=100.0,
            format="%.2f",
            key=f"dividas_{versao}"
        )

        salvar = st.form_submit_button(
            "Salvar orçamento",
            width="stretch"
        )

        if salvar:

            try:

                if not all(
                    math.isfinite(v)
                    for v in (receita, limite, dividas)
                ):
                    raise ValueError(
                        "Informe valores numéricos válidos."
                    )

                agente.configurar_orcamento(
                    receita,
                    limite,
                    dividas
                )

                st.success("Orçamento salvo com sucesso!")

            except ValueError as erro:

                st.error(str(erro))



def formulario_despesa(agente, configurado):

    st.subheader("Nova despesa")

    if not configurado:
        st.caption(
            "Configure o orçamento antes de registrar despesas."
        )

    with st.form("form_despesa"):

        valor = st.number_input(
            "Valor da despesa (R$)",
            min_value=0.0,
            step=10.0,
            format="%.2f",
            key="valor_despesa",
            disabled=not configurado
        )

        categoria = st.selectbox(
            "Categoria",
            CATEGORIAS,
            key="categoria_despesa",
            disabled=not configurado
        )

        descricao = st.text_input(
            "Descrição (opcional)",
            max_chars=200,
            key="descricao_despesa",
            disabled=not configurado
        )

        registrar = st.form_submit_button(
            "Registrar despesa",
            type="primary",
            width="stretch",
            disabled=not configurado
        )

        if registrar:

            try:

                if not configurado:
                    raise ValueError(
                        "Configure o orçamento primeiro."
                    )

                if not math.isfinite(valor):
                    raise ValueError("Valor inválido.")

                resultado = agente.registrar_despesa(
                    valor,
                    categoria,
                    descricao
                )

               
                st.session_state["alerta_ultima_despesa"] = (
                    resultado.get("alerta_anomalia")
                )

                st.session_state["mensagem_despesa"] = (
                    f"Despesa de {moeda(valor)} registrada!"
                )

                st.session_state["limpar_form_despesa"] = True

                st.rerun()

            except ValueError as erro:

                st.error(str(erro))



def botao_simular(agente):

    st.subheader("Simulação")

    if "simulacao" in st.session_state:

        limpar = st.button(
            "✕ Limpar",
            width="stretch",
            help="Encerra a simulação e volta para os dados reais.",
        )

        if limpar:

            del st.session_state["simulacao"]
            st.session_state["alerta_ultima_despesa"] = None
            st.session_state["sincronizar_orcamento"] = True

            st.rerun()

        simular = False

    else:

        simular = st.button(
            "▶ Simular",
            type="primary",
            width="stretch",
            help=(
                "Gera um mês de gastos aleatório com o agente em ação. "
                "Nada é salvo nos dados reais."
            ),
        )

    if simular:

        st.session_state["simulacao"] = {}

        # Cada clique gera um caso novo; o desfecho (Normal, Preventivo,
        # Excesso ou Déficit) nunca repete o da simulação anterior.
        anterior = st.session_state.get("ultimo_alvo")
        alvo = random.choice([e for e in ESTADOS if e != anterior])
        st.session_state["ultimo_alvo"] = alvo

        passos = executar_simulacao(criar_agente(), alvo)

        st.session_state["alerta_ultima_despesa"] = (
            passos[-1]["resultado"]["alerta_anomalia"]
        )
        st.session_state["simulacao_concluida"] = True
        st.session_state["sincronizar_orcamento"] = True

        st.rerun()

    if st.session_state.pop("simulacao_concluida", False):

        # Aviso logo abaixo do botão que some sozinho depois de 5 s.
        # A animação roda no navegador, sem travar a página.
        st.markdown(
            """
            <style>
            @keyframes fa-sumir {
                0%, 85% { opacity: 1; max-height: 4rem; margin-top: .5rem; }
                100%    { opacity: 0; max-height: 0; margin-top: 0; padding: 0; }
            }
            .fa-aviso-simulacao {
                overflow: hidden; margin-top: .5rem;
                padding: .6rem .9rem; border-radius: .6rem;
                background: rgba(45, 212, 191, .18); color: #CCFBF1;
                font-weight: 600;
                animation: fa-sumir 5s ease forwards;
            }
            </style>
            <div class="fa-aviso-simulacao">✅ Simulação concluída!</div>
            """,
            unsafe_allow_html=True,
        )


def main():

    st.set_page_config(
        page_title="FinAgent | Gestão Financeira",
        page_icon="💳",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    try:

        agente = criar_agente()

        estado = agente.memoria.carregar_estado()

       
        if st.session_state.pop("limpar_form_despesa", False):

            st.session_state["valor_despesa"] = 0.0
            st.session_state["descricao_despesa"] = ""

        if st.session_state.pop("sincronizar_orcamento", False):

            st.session_state["versao_orcamento"] = (
                st.session_state.get("versao_orcamento", 0) + 1
            )

        with st.sidebar:

            st.markdown(
                f'<img src="{imagem_base64("logo.svg")}" '
                'alt="FinAgent" style="width:200px;margin:.2rem 0 .4rem 0">',
                unsafe_allow_html=True
            )

            st.caption(
                "Agente inteligente de gestão financeira"
            )

            st.divider()

            formulario_orcamento(agente, estado)

            st.divider()

            mensagem = st.session_state.pop(
                "mensagem_despesa", None
            )

            if mensagem:
                st.success(mensagem)

       
            estado = agente.memoria.carregar_estado()

            formulario_despesa(
                agente,
                estado["limite_despesas"] > 0
            )

            st.divider()

            botao_simular(agente)

        resultado = agente.analisar_situacao_atual()

        # Exibe o dashboard financeiro
        renderizar_dashboard(
            resultado,
            dividas=estado["dividas"],
            alerta_anomalia=st.session_state.get(
                "alerta_ultima_despesa"
            ),
            memoria=agente.memoria
        )

    except (OSError, ValueError, KeyError, TypeError):

        st.error(
            "Não foi possível carregar ou salvar os dados financeiros. "
            "Verifique o arquivo JSON e as permissões de acesso."
        )


if __name__ == "__main__":

    main()
