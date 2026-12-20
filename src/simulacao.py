"""
Simulação para demonstração: gera um mês de gastos aleatório e o registra,
despesa por despesa, pelo próprio agente.

Cada chamada produz um caso diferente (receita, limite, dívidas e despesas),
terminando num dos estados do agente: NORMAL, PREVENTIVO, EXCESSO ou DEFICIT,
às vezes com um gasto fora do padrão (anomalia) na última despesa.
"""

import random
from typing import Any, Dict, List, Optional

from src.agent import AgenteFinanceiro
from src.memory import MemoriaTemporaria


ESTADOS = ("NORMAL", "PREVENTIVO", "EXCESSO", "DEFICIT")

# categoria -> descrições possíveis
CATALOGO = {
    "Alimentação": ["Mercado", "Feira", "Padaria", "Restaurante", "Delivery", "Açougue"],
    "Transporte": ["Combustível", "Uber", "Ônibus", "Estacionamento", "Manutenção do carro"],
    "Contas Fixas": ["Energia", "Água", "Internet", "Celular", "Streaming"],
    "Saúde": ["Farmácia", "Consulta", "Plano de saúde", "Academia"],
    "Educação": ["Faculdade", "Livros", "Curso online", "Material escolar"],
    "Lazer": ["Cinema", "Show", "Bar com amigos", "Passeio", "Jogo"],
    "Compras": ["Roupas", "Eletrônicos", "Presente", "Casa e decoração"],
}

ALUGUEIS = ["Aluguel", "Condomínio e aluguel", "Financiamento da casa"]


def _arredondar(valor: float, passo: int) -> float:
    return float(max(passo, round(valor / passo) * passo))


def _gerar_cenario(rng: random.Random, alvo: str, com_anomalia: bool) -> Dict[str, Any]:
    receita = float(rng.randrange(2500, 9001, 100))
    limite = _arredondar(receita * rng.uniform(0.65, 0.9), 50)
    dividas = rng.choice([
        0.0,
        0.0,
        _arredondar(receita * rng.uniform(0.05, 0.25), 50),
        _arredondar(receita * rng.uniform(0.35, 0.8), 50),
    ])

    if alvo == "NORMAL":
        total = limite * rng.uniform(0.35, 0.72)
    elif alvo == "PREVENTIVO":
        total = limite * rng.uniform(0.83, 0.97)
    elif alvo == "EXCESSO":
        total = rng.uniform(limite * 1.04, min(receita * 0.97, limite * 1.3))
    else:  # DEFICIT
        total = receita * rng.uniform(1.05, 1.2)

    # Despesas "comuns": peso relativo, depois escalonadas para somar o total
    itens = [("Moradia", rng.choice(ALUGUEIS), rng.uniform(5, 8))]
    categorias = rng.sample(sorted(CATALOGO), k=rng.randint(3, 5))
    for categoria in categorias:
        for descricao in rng.sample(CATALOGO[categoria], k=rng.randint(1, 2)):
            itens.append((categoria, descricao, rng.uniform(0.4, 2.0)))

    anomalia = None
    if com_anomalia:
        # 3 gastos parecidos numa categoria e, no fim, um bem acima da média
        categoria = rng.choice(sorted(CATALOGO))
        descricoes = rng.sample(CATALOGO[categoria], k=3)
        base = rng.uniform(0.6, 1.0)
        for descricao in descricoes:
            itens.append((categoria, descricao, base * rng.uniform(0.85, 1.15)))
        anomalia = (categoria, rng.choice(CATALOGO[categoria]), base * rng.uniform(2.4, 3.5))

    # Aluguel sempre primeiro; anomalia (se houver) sempre por último
    meio = itens[1:]
    rng.shuffle(meio)
    itens = itens[:1] + meio + ([anomalia] if anomalia else [])

    soma_pesos = sum(peso for _, _, peso in itens)
    despesas = [
        {
            "valor": _arredondar(total * peso / soma_pesos, 1),
            "categoria": categoria,
            "descricao": descricao,
        }
        for categoria, descricao, peso in itens
    ]

    return {
        "orcamento": {"receita": receita, "limite": limite, "dividas": dividas},
        "despesas": despesas,
    }


def _registrar(agente: AgenteFinanceiro, cenario: Dict[str, Any]) -> List[Dict[str, Any]]:
    agente.memoria.resetar_estado()
    agente.configurar_orcamento(**cenario["orcamento"])
    return [
        {"despesa": despesa, "resultado": agente.registrar_despesa(**despesa)}
        for despesa in cenario["despesas"]
    ]


def gerar_cenario(
    alvo: Optional[str] = None,
    com_anomalia: Optional[bool] = None,
    semente: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Gera um cenário aleatório já conferido: ao ser registrado pelo agente,
    termina no estado 'alvo' e só tem alerta de anomalia na última despesa
    se 'com_anomalia' for verdadeiro. Parâmetros omitidos são sorteados.
    """
    rng = random.Random(semente)
    alvo = alvo or rng.choice(ESTADOS)
    if com_anomalia is None:
        com_anomalia = rng.random() < 0.5

    for _ in range(200):
        cenario = _gerar_cenario(rng, alvo, com_anomalia)
        passos = _registrar(AgenteFinanceiro(MemoriaTemporaria()), cenario)
        ultimo = passos[-1]["resultado"]
        if ultimo["status"] == alvo and bool(ultimo["alerta_anomalia"]) == com_anomalia:
            cenario["alvo"] = alvo
            cenario["com_anomalia"] = com_anomalia
            return cenario

    raise RuntimeError(f"Não foi possível gerar um cenário para {alvo}.")


def executar_simulacao(
    agente: AgenteFinanceiro,
    alvo: Optional[str] = None,
    com_anomalia: Optional[bool] = None,
    semente: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """
    Limpa a memória do agente recebido e registra nele um cenário aleatório,
    despesa por despesa. O app passa um agente com MemoriaTemporaria, para não
    apagar os dados reais. Retorna um passo por despesa, com a resposta do
    agente naquele momento.
    """
    cenario = gerar_cenario(alvo, com_anomalia, semente)
    return _registrar(agente, cenario)
