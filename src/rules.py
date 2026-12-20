from __future__ import annotations

import unicodedata
from typing import List, Dict, Any

FATOR_ANOMALIA = 2.0   # alerta se valor >= 2x a média da categoria
MIN_HISTORICO = 3      # mínimo de registros na categoria para comparar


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


def _normalizar(texto: str) -> str:
    """'Alimentação ' -> 'alimentacao' (ignora acento, caixa e espaços)."""
    sem_acento = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return sem_acento.strip().lower()


def _valor_valido(valor: Any) -> bool:
    return isinstance(valor, (int, float)) and not isinstance(valor, bool) and valor > 0


def detectar_anomalia(nova_despesa: Dict[str, Any], historico_despesas: List[Dict[str, Any]]) -> str | None:
    """
    Calcula a média dos gastos anteriores na mesma categoria da 'nova_despesa'.
    Se houver histórico suficiente e o novo valor for >= 2x a média,
    retorna uma string de alerta. Caso contrário, retorna None.
    """
    if (
        not isinstance(nova_despesa, dict)
        or not isinstance(nova_despesa.get("categoria"), str)
        or not _valor_valido(nova_despesa.get("valor"))
    ):
        raise ValueError("nova_despesa deve ter 'categoria' (str) e 'valor' (> 0)")

    categoria = _normalizar(nova_despesa["categoria"])
    valor = nova_despesa["valor"]

    # Considera só registros válidos da mesma categoria (ignora os inválidos)
    valores = [
        h["valor"]
        for h in (historico_despesas or [])
        if isinstance(h, dict)
        and isinstance(h.get("categoria"), str)
        and _normalizar(h["categoria"]) == categoria
        and _valor_valido(h.get("valor"))
    ]

    if len(valores) < MIN_HISTORICO:
        return None

    media = sum(valores) / len(valores)  # > 0, pois só entram valores > 0
    razao = valor / media

    if razao >= FATOR_ANOMALIA:
        return (
            f"Alerta: sua despesa de R$ {valor:.2f} em {nova_despesa['categoria']} "
            f"equivale a {razao:.1f}x a sua média da categoria (R$ {media:.2f}). "
            "Verifique se esse gasto era esperado."
        )
    return None


def gerar_recomendacao(saldo: float, dividas: float,receita: float) -> str:
    """
    Com base no saldo disponível e na existência de dívidas,
    retorna uma recomendação financeira (quitar dívidas, reserva de emergência ou investimentos).
    """
    if saldo >= 800:
        # Saldo bom, mas dívidas comprometem 50% ou mais da receita
        if dividas > 0 and dividas >= 0.5 * receita:
            return (
                "Sugestão: você possui um bom saldo disponível, mas suas dívidas "
                "comprometem 50% de sua receita. Evite gastos supérfluos e priorize "
                "a quitação das dívidas, pois elas podem gerar juros e comprometer "
                "seu orçamento futuramente."
            )
        # Saldo bom, com dívidas abaixo de 50% da receita
        if dividas > 0:
            return (
                "Sugestão: você possui um bom saldo disponível, mas ainda possui "
                "dívidas. Evite gastos supérfluos e priorize a quitação das dívidas, "
                "pois elas podem gerar juros e comprometer seu orçamento futuramente."
            )
        # Saldo bom e sem dívidas
        return (
            "Sugestão: você possui um bom saldo disponível e não tem dívidas. "
            "Considere destinar parte para sua reserva de emergência ou destine para investimentos de renda fixa(CDI,SELIC,LCI,LCA)."
        )

    # Saldo baixo, mas dívidas acima de 30% da receita
    if dividas > 0.3 * receita:
        return (
            "Sugestão: suas dívidas comprometem mais que 30% de sua receita. "
            "Evite gastos supérfluos e priorize a quitação das dívidas, pois elas "
            "podem gerar juros e comprometer seu orçamento futuramente."
        )

    # Saldo positivo e dívidas controladas
    if saldo > 0:
        return (
            f"Sugestão: você possui R$ {saldo:.2f} de saldo disponível. "
            "Considere destinar parte para sua reserva de emergência."
        )

    # Saldo zerado ou negativo
    return "Sugestão: revise suas despesas variáveis para recuperar saldo positivo."
