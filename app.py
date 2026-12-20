
import math
import os
from pathlib import Path

import streamlit as st

from src.agent import AgenteFinanceiro
from src.memory import MemoriaFinanceira
from src.dashboard import moeda, renderizar_dashboard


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

    caminho = os.environ.get(
        "FINAGENT_DATA_PATH",
        str(RAIZ / "data" / "estado_financeiro.json")
    )

    memoria = MemoriaFinanceira(caminho)

    return AgenteFinanceiro(memoria)



def formulario_orcamento(agente, estado):

    st.subheader("Orçamento")

    with st.form("form_orcamento"):

        receita = st.number_input(
            "Receita mensal (R$)",
            min_value=0.0,
            value=float(estado["receita_mensal"]),
            step=100.0,
            format="%.2f",
            key="receita"
        )

        limite = st.number_input(
            "Limite de despesas (R$)",
            min_value=0.0,
            value=float(estado["limite_despesas"]),
            step=100.0,
            format="%.2f",
            key="limite"
        )

        dividas = st.number_input(
            "Dívidas (R$)",
            min_value=0.0,
            value=float(estado["dividas"]),
            step=100.0,
            format="%.2f",
            key="dividas"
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

        with st.sidebar:

            st.title("FinAgent")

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

            st.caption(
                "Dados armazenados localmente em JSON."
            )

        resultado = agente.analisar_situacao_atual()

        # Exibe o dashboard financeiro
        renderizar_dashboard(
            resultado,
            dividas=estado["dividas"],
            alerta_anomalia=st.session_state.get(
                "alerta_ultima_despesa"
            )
        )

    except (OSError, ValueError, KeyError, TypeError):

        st.error(
            "Não foi possível carregar ou salvar os dados financeiros. "
            "Verifique o arquivo JSON e as permissões de acesso."
        )


if __name__ == "__main__":

    main()
