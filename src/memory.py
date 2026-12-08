import json
from pathlib import Path
from typing import Dict, Any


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
            return json.load(f)

    def salvar_estado(self, estado: Dict[str, Any]):
        with open(self.caminho, "w", encoding="utf-8") as f:
            json.dump(estado, f, indent=4, ensure_ascii=False)

    # [TODO - Antônio]: Adicionar validações de entrada (Seção 7.1), exclusão/edição de despesas e carga de dados demo.
    