import json
import math
from pathlib import Path
from typing import Dict, Any, List, Optional


class MemoriaFinanceira:
    def __init__(self, caminho_arquivo: str = "data/estado_financeiro.json"):
        self.caminho = Path(caminho_arquivo)
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        if not self.caminho.exists():
            self.resetar_estado()

    def resetar_estado(self) -> Dict[str, Any]:
        estado_inicial = {
            "receita_mensal": 0.0,
            "limite_despesas": 0.0,
            "dividas": 0.0,
            "despesas": [],  # Lista de dicts: {"valor": float, "categoria": str, "descricao": str}
        }
        self.salvar_estado(estado_inicial)
        return estado_inicial

    def carregar_estado(self) -> Dict[str, Any]:
        with open(self.caminho, "r", encoding="utf-8") as f:
            estado = json.load(f)
        # Garante que o restante do sistema sempre receba despesas no formato padrão
        estado["despesas"] = self.padronizar_despesas(estado.get("despesas"))
        return estado

    def salvar_estado(self, estado: Dict[str, Any]):
        with open(self.caminho, "w", encoding="utf-8") as f:
            json.dump(estado, f, indent=4, ensure_ascii=False)

    def listar_despesas(self) -> List[Dict[str, Any]]:
        """
        Retorna a lista de despesas salvas no formato padrão:
        [{"valor": 200.0, "categoria": "Alimentação", "descricao": "Mercado"}, ...]
        """
        return self.carregar_estado()["despesas"]

    # --- CRUD de despesas -------------------------------------------------
    # As despesas são identificadas pela posição (índice) na lista retornada
    # por listar_despesas(), começando em 0.

    def adicionar_despesa(self, valor: Any, categoria: str, descricao: str = "") -> Dict[str, Any]:
        """Valida, padroniza e salva uma nova despesa. Retorna a despesa salva."""
        despesa = self._validar({"valor": valor, "categoria": categoria, "descricao": descricao})
        estado = self.carregar_estado()
        estado["despesas"].append(despesa)
        self.salvar_estado(estado)
        return despesa

    def editar_despesa(
        self,
        indice: int,
        valor: Any = None,
        categoria: Optional[str] = None,
        descricao: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Altera a despesa da posição 'indice'. Só os campos informados (diferentes
        de None) são alterados. Retorna a despesa já atualizada.
        """
        estado = self.carregar_estado()
        self._checar_indice(indice, estado["despesas"])

        atualizada = dict(estado["despesas"][indice])
        if valor is not None:
            atualizada["valor"] = valor
        if categoria is not None:
            atualizada["categoria"] = categoria
        if descricao is not None:
            atualizada["descricao"] = descricao

        estado["despesas"][indice] = self._validar(atualizada)
        self.salvar_estado(estado)
        return estado["despesas"][indice]

    def excluir_despesa(self, indice: int) -> Dict[str, Any]:
        """Remove a despesa da posição 'indice'. Retorna a despesa removida."""
        estado = self.carregar_estado()
        self._checar_indice(indice, estado["despesas"])
        removida = estado["despesas"].pop(indice)
        self.salvar_estado(estado)
        return removida

    def carregar_dados_demo(self) -> Dict[str, Any]:
        """Substitui o estado atual por um orçamento de exemplo para demonstração."""
        estado = {
            "receita_mensal": 3000.0,
            "limite_despesas": 2500.0,
            "dividas": 500.0,
            "despesas": self.padronizar_despesas([
                {"valor": 1200.0, "categoria": "Moradia", "descricao": "Aluguel"},
                {"valor": 200.0, "categoria": "Alimentação", "descricao": "Mercado"},
                {"valor": 180.0, "categoria": "Alimentação", "descricao": "Feira"},
                {"valor": 220.0, "categoria": "Alimentação", "descricao": "Mercado"},
                {"valor": 150.0, "categoria": "Transporte", "descricao": "Combustível"},
                {"valor": 90.0, "categoria": "Lazer", "descricao": "Cinema"},
            ]),
        }
        self.salvar_estado(estado)
        return estado

    def _validar(self, despesa: Dict[str, Any]) -> Dict[str, Any]:
        padronizada = self.padronizar_despesa(despesa)
        if padronizada is None:
            raise ValueError(
                "Despesa inválida: o valor deve ser maior que zero e a categoria é obrigatória."
            )
        return padronizada

    @staticmethod
    def _checar_indice(indice: Any, despesas: List[Dict[str, Any]]) -> None:
        if isinstance(indice, bool) or not isinstance(indice, int) or not 0 <= indice < len(despesas):
            raise IndexError(f"Despesa não encontrada na posição {indice}.")

    # --- Padronização -----------------------------------------------------

    @staticmethod
    def padronizar_despesa(despesa: Any) -> Optional[Dict[str, Any]]:
        """
        Converte um registro para {"valor": float, "categoria": str, "descricao": str}.
        - valor: aceita int, float ou texto ("200", "200,50"); precisa ser > 0
        - categoria: texto obrigatório, sem espaços nas pontas
        - descricao: opcional; vira "" quando ausente
        Retorna None se o registro for inválido.
        """
        if not isinstance(despesa, dict):
            return None

        valor = despesa.get("valor")
        if isinstance(valor, bool):
            return None
        if isinstance(valor, str):
            valor = valor.strip().replace("R$", "").strip().replace(",", ".")
        try:
            valor = float(valor)
        except (TypeError, ValueError):
            return None
        if not math.isfinite(valor) or valor <= 0:
            return None

        categoria = despesa.get("categoria")
        if not isinstance(categoria, str) or not categoria.strip():
            return None

        descricao = despesa.get("descricao")
        descricao = descricao.strip() if isinstance(descricao, str) else ""

        return {
            "valor": valor,
            "categoria": categoria.strip(),
            "descricao": descricao,
        }

    @classmethod
    def padronizar_despesas(cls, despesas: Any) -> List[Dict[str, Any]]:
        """Padroniza uma lista de despesas, descartando os registros inválidos."""
        if not isinstance(despesas, list):
            return []
        padronizadas = (cls.padronizar_despesa(d) for d in despesas)
        return [d for d in padronizadas if d is not None]


class MemoriaTemporaria(MemoriaFinanceira):
    """
    Mesma interface da MemoriaFinanceira, mas guarda o estado num dicionário
    em vez do arquivo JSON. Usada na simulação: nada é gravado em disco e os
    dados reais não são tocados.
    """

    def __init__(self, armazenamento: Optional[Dict[str, Any]] = None):
        self._armazenamento = armazenamento if armazenamento is not None else {}
        if "estado" not in self._armazenamento:
            self.resetar_estado()

    def carregar_estado(self) -> Dict[str, Any]:
        estado = json.loads(json.dumps(self._armazenamento["estado"]))  # cópia
        estado["despesas"] = self.padronizar_despesas(estado.get("despesas"))
        return estado

    def salvar_estado(self, estado: Dict[str, Any]):
        self._armazenamento["estado"] = json.loads(json.dumps(estado))
