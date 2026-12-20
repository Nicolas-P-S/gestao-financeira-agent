
from collections import defaultdict

import pandas as pd
import streamlit as st


STATUS_VISUAL = {
    "NORMAL": "Normal",
    "PREVENTIVO": "Preventivo",
    "EXCESSO": "Limite excedido",
    "DEFICIT": "Déficit",
}



def moeda(valor):

    return "R$ " + f"{valor:,.2f}".translate(
        str.maketrans(",.", ".,")
    )


def agrupar_despesas(despesas):

    totais = defaultdict(float)

    for despesa in despesas:

        categoria = despesa["categoria"]

        totais[categoria] += despesa["valor"]

    return pd.DataFrame(
        sorted(
            totais.items(),
            key=lambda item: (-item[1], item[0])
        ),
        columns=["Categoria", "Valor (R$)"]
    )



def renderizar_indicadores(resultado):

    col1, col2, col3, col4 = st.columns(4)

    with col1.container(border=True):

        st.metric(
            "Receita mensal",
            moeda(resultado["receita"])
        )

    with col2.container(border=True):

        st.metric(
            "Total de despesas",
            moeda(resultado["total_despesas"])
        )

    with col3.container(border=True):

        st.metric(
            "Saldo disponível",
            moeda(resultado["saldo"])
        )

    with col4.container(border=True):

        st.metric(
            "Limite de despesas",
            moeda(resultado["limite"])
        )


def renderizar_alertas(resultado, alerta_anomalia=None):

    with st.container(border=True):

        st.subheader("Situação financeira")

        if resultado["limite"] <= 0:

            st.info(
                "Configure seu orçamento para receber uma análise."
            )

        else:

            percentual = resultado["percentual_limite"]

            status = STATUS_VISUAL.get(
                resultado["status"],
                resultado["status"]
            )

            percentual_formatado = (
                f"{percentual:.1f}".replace(".", ",")
            )

            st.write(
                f"**{status} · "
                f"{percentual_formatado}% do limite utilizado**"
            )

            st.progress(
                max(0.0, min(percentual / 100, 1.0))
            )

            if percentual <= 100:

                st.caption(
                    f"{moeda(resultado['total_despesas'])} "
                    f"de {moeda(resultado['limite'])}"
                )

            else:

                excesso = (
                    resultado["total_despesas"]
                    - resultado["limite"]
                )

                st.caption(
                    f"Limite ultrapassado em {moeda(excesso)}."
                )

            severidade = resultado["severidade"]

            mensagem = resultado["alerta_orcamento"]

            if severidade == "success":

                st.success(mensagem)

            elif severidade == "warning":

                st.warning(mensagem)

            elif severidade == "error":

                st.error(mensagem)

            else:

                st.info(mensagem)

        if alerta_anomalia:

            st.warning(
                f"Última despesa — {alerta_anomalia}"
            )


def renderizar_recomendacao(resultado, dividas):

    with st.container(border=True):

        st.subheader("Recomendação do agente")

        st.caption(
            f"Dívidas informadas: {moeda(dividas)}"
        )

        if resultado["limite"] > 0:

            st.write(resultado["recomendacao"])

        else:

            st.info(
                "Configure o orçamento para receber recomendações."
            )


def renderizar_grafico(despesas):

    with st.container(border=True):

        st.subheader("Despesas por categoria")

        if not despesas:

            st.info(
                "Nenhuma despesa registrada."
            )

            return

        dados = agrupar_despesas(despesas)

        st.bar_chart(
            dados,
            x="Categoria",
            y="Valor (R$)",
            horizontal=True,
            color="#087F73",
            sort="-Valor (R$)",
            height=max(220, len(dados) * 36 + 80),
            x_label="Categoria",
            y_label="Total em reais"
        )

        maior = dados.iloc[0]

        st.caption(
            f"Maior categoria de gastos: "
            f"{maior['Categoria']} — "
            f"{moeda(maior['Valor (R$)'])}"
        )


def renderizar_historico(despesas):

    with st.container(border=True):

        st.subheader("Histórico de despesas")

        if not despesas:

            st.info("Nenhuma despesa cadastrada.")

            return

        categorias = sorted({
            despesa["categoria"]
            for despesa in despesas
        })

        selecionadas = st.multiselect(
            "Filtrar por categoria",
            categorias,
            placeholder="Todas as categorias"
        )

        filtro = set(selecionadas)

        registros = [
            despesa
            for despesa in reversed(despesas)
            if not filtro
            or despesa["categoria"] in filtro
        ]

        tabela = pd.DataFrame([
            {
                "Categoria": despesa["categoria"],
                "Descrição": despesa.get("descricao") or "—",
                "Valor (R$)": despesa["valor"]
            }
            for despesa in registros
        ])

        st.dataframe(
            tabela,
            hide_index=True,
            width="stretch",
            column_config={
                "Valor (R$)": st.column_config.NumberColumn(
                    format="R$ %.2f"
                )
            }
        )

        total = sum(
            despesa["valor"]
            for despesa in registros
        )

        st.caption(
            f"{len(registros)} lançamento(s) — "
            f"Total exibido: {moeda(total)}"
        )


def renderizar_dashboard(
    resultado,
    dividas,
    alerta_anomalia=None
):

    st.title("Visão geral")

    st.caption(
        "Acompanhe seu orçamento, seus gastos "
        "e a análise do agente financeiro."
    )

    renderizar_indicadores(resultado)

    esquerda, direita = st.columns([3, 2])

    with esquerda:

        renderizar_alertas(
            resultado,
            alerta_anomalia
        )

    with direita:

        renderizar_recomendacao(
            resultado,
            dividas
        )

    renderizar_grafico(
        resultado["despesas"]
    )

    renderizar_historico(
        resultado["despesas"]
    )

    st.caption(
        "Os gastos representam todos os lançamentos salvos. "
        "O agente atual não possui controle mensal."
    )
