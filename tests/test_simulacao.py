import pytest

from src.agent import AgenteFinanceiro
from src.memory import MemoriaFinanceira, MemoriaTemporaria
from src.simulacao import ESTADOS, executar_simulacao, gerar_cenario


@pytest.mark.parametrize("alvo", ESTADOS)
@pytest.mark.parametrize("com_anomalia", [True, False])
def test_cenario_termina_no_estado_pedido(alvo, com_anomalia):
    for semente in range(15):
        agente = AgenteFinanceiro(MemoriaTemporaria())
        passos = executar_simulacao(agente, alvo, com_anomalia, semente)
        ultimo = passos[-1]["resultado"]

        assert ultimo["status"] == alvo
        assert bool(ultimo["alerta_anomalia"]) == com_anomalia
        assert passos[0]["despesa"]["categoria"] == "Moradia"
        assert all(p["despesa"]["valor"] > 0 for p in passos)


def test_cada_simulacao_e_diferente():
    cenarios = [gerar_cenario() for _ in range(10)]
    assinaturas = {
        (c["orcamento"]["receita"], tuple(d["valor"] for d in c["despesas"]))
        for c in cenarios
    }
    assert len(assinaturas) == 10


def test_mesma_semente_gera_mesmo_cenario():
    assert gerar_cenario(semente=42) == gerar_cenario(semente=42)


def test_simulacao_nao_toca_os_dados_reais(tmp_path):
    reais = MemoriaFinanceira(str(tmp_path / "estado.json"))
    reais.adicionar_despesa(999, "Lazer", "Dado real")

    executar_simulacao(AgenteFinanceiro(MemoriaTemporaria()))

    assert reais.listar_despesas() == [
        {"valor": 999.0, "categoria": "Lazer", "descricao": "Dado real"}
    ]
