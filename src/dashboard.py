
from collections import defaultdict

import pandas as pd
import streamlit as st

from src.visual import (
    aplicar_estilo,
    caixa_recomendacao,
    cartao_indicador,
    com_icone,
    estado_vazio,
    renderizar_banner,
)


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

    receita = resultado["receita"]
    saldo = resultado["saldo"]
    limite = resultado["limite"]
    total = resultado["total_despesas"]

    pct_receita = (total / receita * 100) if receita > 0 else 0.0
    restante = limite - total

    col1, col2, col3, col4 = st.columns(4)

    cartao_indicador(
        col1, "💰", "Receita mensal", moeda(receita),
        "Entrada prevista no mês", "#DCFCE7"
    )

    cartao_indicador(
        col2, "🧾", "Total de despesas", moeda(total),
        f"{pct_receita:.0f}% da receita".replace(".", ","), "#FFE4E6"
    )

    cartao_indicador(
        col3, "🏦", "Saldo disponível", moeda(saldo),
        "Receita menos despesas", "#E0F2FE",
        "#DC2626" if saldo < 0 else "inherit"
    )

    cartao_indicador(
        col4, "🎯", "Limite de despesas", moeda(limite),
        (f"Ainda pode gastar {moeda(restante)}" if restante >= 0
         else f"Passou {moeda(-restante)} do limite") if limite > 0
        else "Defina na barra lateral",
        "#FEF3C7"
    )

    st.write("")


def renderizar_alertas(resultado, alerta_anomalia=None):

    with st.container(border=True):

        st.subheader("📊 Situação financeira")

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

        st.subheader("🧭 Recomendação do agente")

        st.caption(
            f"Dívidas informadas: {moeda(dividas)}"
        )

        if resultado["limite"] > 0:

            caixa_recomendacao(resultado["recomendacao"])

        else:

            st.info(
                "Configure o orçamento para receber recomendações."
            )


def renderizar_grafico(despesas):

    with st.container(border=True):

        st.subheader("• Despesas por categoria")

        if not despesas:

            estado_vazio(
                "Nenhuma despesa registrada ainda.",
                "vazio_categorias.svg"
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

        st.subheader("• Histórico de despesas")

        if not despesas:

            estado_vazio(
                "Seu histórico aparece aqui quando você cadastrar uma despesa.",
                "vazio_historico.svg"
            )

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
                "Categoria": com_icone(despesa["categoria"]),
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


def _rotulo_despesa(indice, despesa):

    descricao = despesa.get("descricao") or "sem descrição"

    return (
        f"#{indice + 1} · {com_icone(despesa['categoria'])} — "
        f"{moeda(despesa['valor'])} ({descricao})"
    )


def renderizar_gerenciar_despesas(despesas, memoria):

    with st.container(border=True):

        st.subheader("• Editar ou excluir despesa")

        if not despesas:

            estado_vazio(
                "As despesas cadastradas poderão ser editadas ou excluídas aqui.",
                "vazio_editar.svg"
            )

            return

        # Mais recentes primeiro, como no histórico; o índice real
        # na memória é guardado na própria opção.
        indice = st.selectbox(
            "Despesa",
            list(reversed(range(len(despesas)))),
            format_func=lambda i: _rotulo_despesa(i, despesas[i]),
        )

        despesa = despesas[indice]

        # A key inclui o índice e a despesa: ao trocar de
        # seleção, os campos recarregam com os valores dela.
        chave = f"{indice}-{despesa['valor']}-{despesa['categoria']}-{despesa['descricao']}"

        with st.form(f"form_editar_{chave}"):

            col1, col2 = st.columns(2)

            valor = col1.number_input(
                "Valor (R$)",
                min_value=0.01,
                value=float(despesa["valor"]),
                step=10.0,
                format="%.2f",
            )

            categoria = col2.text_input(
                "Categoria",
                value=despesa["categoria"],
            )

            descricao = st.text_input(
                "Descrição",
                value=despesa.get("descricao", ""),
            )

            confirmar = st.checkbox("Confirmo que quero excluir esta despesa")

            botao_salvar, botao_excluir = st.columns(2)

            salvar = botao_salvar.form_submit_button(
                "Salvar alterações",
                type="primary",
                width="stretch",
            )

            excluir = botao_excluir.form_submit_button(
                "Excluir despesa",
                width="stretch",
            )

        if salvar:

            try:

                memoria.editar_despesa(
                    indice,
                    valor=valor,
                    categoria=categoria,
                    descricao=descricao,
                )

            except (ValueError, IndexError) as erro:

                st.error(str(erro))

            else:

                st.session_state["mensagem_despesa"] = "Despesa atualizada!"
                st.session_state["alerta_ultima_despesa"] = None
                st.rerun()

        if excluir:

            if not confirmar:

                st.warning("Marque a confirmação para excluir a despesa.")

            else:

                try:

                    memoria.excluir_despesa(indice)

                except IndexError as erro:

                    st.error(str(erro))

                else:

                    st.session_state["mensagem_despesa"] = "Despesa excluída!"
                    st.session_state["alerta_ultima_despesa"] = None
                    st.rerun()


def renderizar_dashboard(
    resultado,
    dividas,
    alerta_anomalia=None,
    memoria=None
):

    aplicar_estilo()

    renderizar_banner(resultado)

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

    if memoria is not None:

        renderizar_gerenciar_despesas(
            resultado["despesas"],
            memoria
        )

