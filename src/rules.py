from typing import List, Dict, Any


def avaliar_orcamento(receita: float, total_despesas: float, limite: float) -> Dict[str, Any]:
    # Retorna o status, nível de severidade (para o Streamlit), saldo e percentual do limite.   
    saldo = receita - total_despesas
    percentual_limite = (total_despesas / limite * 100) if limite > 0 else 0.0

    if total_despesas > receita:
        return {
            "status": "DEFICIT",
            "severidade": "error",
            "mensagem": f"Alerta de Déficit: suas despesas (R$ {total_despesas:.2f}) ultrapassaram sua receita (R$ {receita:.2f}).",
            "saldo": saldo,
            "percentual_limite": round(percentual_limite, 2),
        }

    if total_despesas > limite:
        return {
            "status": "EXCESSO",
            "severidade": "error",
            "mensagem": f"Alerta de Excesso: você ultrapassou o limite definido de R$ {limite:.2f} ({percentual_limite:.1f}% utilizado).",
            "saldo": saldo,
            "percentual_limite": round(percentual_limite, 2),
        }

    if total_despesas >= 0.8 * limite:
        return {
            "status": "PREVENTIVO",
            "severidade": "warning",
            "mensagem": f"Alerta Preventivo: você já utilizou {percentual_limite:.1f}% do seu limite de despesas (R$ {total_despesas:.2f} de R$ {limite:.2f}).",
            "saldo": saldo,
            "percentual_limite": round(percentual_limite, 2),
        }

    return {
        "status": "NORMAL",
        "severidade": "success",
        "mensagem": f"Situação Normal: gastos dentro do planejado ({percentual_limite:.1f}% do limite utilizado).",
        "saldo": saldo,
        "percentual_limite": round(percentual_limite, 2),
    }



def detectar_anomalia(nova_despesa: Dict[str, Any], historico_despesas: List[Dict[str, Any]]) -> str | None:
    """
    [TODO - Kayky]: Calcular a média dos gastos anteriores na mesma categoria da 'nova_despesa'.
    Se houver histórico suficiente e o novo valor for muito acima da média (ex: >= 2x a média),
    retornar uma string de alerta. Caso contrário, retornar None.
    """
    return None


def gerar_recomendacao(saldo: float, dividas: float = 0.0) -> str:
    """
    [TODO - Kayky]: Com base no saldo disponível e na existência de dívidas,
    retornar uma recomendação financeira (quitar dívidas, reserva de emergência ou investimentos).
    """
    if saldo > 0:
        return f"Sugestão: você possui R$ {saldo:.2f} de saldo disponível. Considere destinar parte para sua reserva de emergência."
    return "Sugestão: revise suas despesas variáveis para recuperar saldo positivo."
