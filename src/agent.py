from typing import Dict, Any, Optional
from src.memory import MemoriaFinanceira
from src.rules import avaliar_orcamento, detectar_anomalia, gerar_recomendacao


class AgenteFinanceiro:
    def __init__(self, memoria: Optional[MemoriaFinanceira] = None): # Optional para rodar os testes isoladamente
        self.memoria = memoria or MemoriaFinanceira()

    def configurar_orcamento(self, receita: float, limite: float, dividas: float = 0.0) -> Dict[str, Any]:
        if receita < 0 or limite <= 0 or dividas < 0:
            raise ValueError("Receita e dívidas não podem ser negativas, e o limite deve ser maior que zero.")

        estado = self.memoria.carregar_estado()
        estado["receita_mensal"] = float(receita)
        estado["limite_despesas"] = float(limite)
        estado["dividas"] = float(dividas)
        self.memoria.salvar_estado(estado)

        return self.analisar_situacao_atual()

    def registrar_despesa(self, valor: float, categoria: str, descricao: str = "") -> Dict[str, Any]:
        # 1. PERCEBER & 2. PROCESSAR (Validação básica)
        if valor <= 0:
            raise ValueError("O valor da despesa deve ser maior que zero.")
        if not categoria or not categoria.strip():
            raise ValueError("A categoria da despesa é obrigatória.")

        nova_despesa = {
            "valor": float(valor),
            "categoria": categoria.strip(),
            "descricao": descricao.strip(),
        }

        # Carrega histórico anterior antes de inserir (para detecção de anomalia)
        estado = self.memoria.carregar_estado()
        historico_anterior = list(estado["despesas"])

        # 3. ATUALIZAR O ESTADO INTERNO
        estado["despesas"].append(nova_despesa)
        self.memoria.salvar_estado(estado)

        # 4. SELECIONAR AÇÃO & 5. EXECUTAR (Retorna relatório estruturado para os atuadores)
        return self.analisar_situacao_atual(
            nova_despesa=nova_despesa,
            historico_anterior=historico_anterior,
        )

    def analisar_situacao_atual(
        self,
        nova_despesa: Optional[Dict[str, Any]] = None,
        historico_anterior: Optional[list] = None,
    ) -> Dict[str, Any]:
        """Avalia o estado atual e monta a resposta completa para a interface (Atuadores)."""
        estado = self.memoria.carregar_estado()
        receita = estado["receita_mensal"]
        limite = estado["limite_despesas"]
        dividas = estado["dividas"]
        total_despesas = sum(item["valor"] for item in estado["despesas"])

        avaliacao = avaliar_orcamento(receita, total_despesas, limite)

        alerta_anomalia = None
        if nova_despesa and historico_anterior:
            alerta_anomalia = detectar_anomalia(nova_despesa, historico_anterior)

        recomendacao = gerar_recomendacao(avaliacao["saldo"], dividas, receita)

        return {
            "receita": receita,
            "limite": limite,
            "total_despesas": total_despesas,
            "saldo": avaliacao["saldo"],
            "percentual_limite": avaliacao["percentual_limite"],
            "status": avaliacao["status"],
            "severidade": avaliacao["severidade"],
            "alerta_orcamento": avaliacao["mensagem"],
            "alerta_anomalia": alerta_anomalia,
            "recomendacao": recomendacao,
            "despesas": estado["despesas"],
        }