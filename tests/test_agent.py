import pytest
from src.memory import MemoriaFinanceira
from src.agent import AgenteFinanceiro


@pytest.fixture
def agente_teste(tmp_path):
    """
    Fixture que cria uma instância isolada do AgenteFinanceiro para cada teste,
    utilizando um arquivo JSON temporário gerado pelo pytest (tmp_path).
    Isso garante que os testes não alterem dados reais em 'data/'.
    """
    arquivo_temp = tmp_path / "estado_financeiro_teste.json"
    memoria = MemoriaFinanceira(str(arquivo_temp))
    return AgenteFinanceiro(memoria=memoria)


# --- 1. TESTE DO CENÁRIO OFICIAL DO RELATÓRIO (SEÇÃO 5.3) ---

def test_cenario_secao_5_3_pdf(agente_teste):
    """
    Reproduz o exemplo de execução da Seção 5.3 do documento:
    - Receita mensal: R$ 3.000,00
    - Limite de despesas: R$ 2.500,00
    - Despesas iniciais: R$ 1.900,00
    - Nova despesa: R$ 300,00 -> Total: R$ 2.200,00 (88% do limite)
    - Esperado: Alerta Preventivo e Saldo de R$ 800,00.
    """
    agente_teste.configurar_orcamento(receita=3000.0, limite=2500.0)
    agente_teste.registrar_despesa(
        valor=1900.0, categoria="Contas Fixas", descricao="Despesas iniciais"
    )
    resultado = agente_teste.registrar_despesa(
        valor=300.0, categoria="Lazer", descricao="Nova despesa"
    )

    assert resultado["total_despesas"] == 2200.0
    assert resultado["percentual_limite"] == 88.0
    assert resultado["saldo"] == 800.0
    assert resultado["status"] == "PREVENTIVO"
    assert resultado["severidade"] == "warning"
    assert len(resultado["despesas"]) == 2


# --- 2. TESTES DOS ESTADOS E BORDAS DO FLUXOGRAMA (SEÇÃO 5.2) ---

def test_situacao_normal_abaixo_de_80_porcento(agente_teste):
    """Gastos em 79.9% do limite devem manter o status NORMAL."""
    agente_teste.configurar_orcamento(receita=3000.0, limite=1000.0)
    resultado = agente_teste.registrar_despesa(valor=799.0, categoria="Alimentação")

    assert resultado["status"] == "NORMAL"
    assert resultado["severidade"] == "success"
    assert resultado["percentual_limite"] == 79.9
    assert resultado["saldo"] == 2201.0


def test_borda_exata_80_porcento_dispara_preventivo(agente_teste):
    """Exatamente 80% do limite já deve acionar o Alerta Preventivo (>= 80%)."""
    agente_teste.configurar_orcamento(receita=3000.0, limite=1000.0)
    resultado = agente_teste.registrar_despesa(valor=800.0, categoria="Transporte")

    assert resultado["status"] == "PREVENTIVO"
    assert resultado["severidade"] == "warning"
    assert resultado["percentual_limite"] == 80.0


def test_alerta_excesso_de_limite(agente_teste):
    """Despesas acima do limite, mas dentro da receita, devem gerar status EXCESSO."""
    agente_teste.configurar_orcamento(receita=3000.0, limite=1500.0)
    resultado = agente_teste.registrar_despesa(valor=1600.0, categoria="Compras")

    assert resultado["status"] == "EXCESSO"
    assert resultado["severidade"] == "error"
    assert resultado["saldo"] == 1400.0


def test_alerta_deficit_prioridade_maxima(agente_teste):
    """
    Despesas acima da receita devem disparar DEFICIT mesmo se o limite
    tiver sido configurado acima da própria receita.
    """
    agente_teste.configurar_orcamento(receita=2000.0, limite=2500.0)
    resultado = agente_teste.registrar_despesa(valor=2100.0, categoria="Saúde")

    assert resultado["status"] == "DEFICIT"
    assert resultado["severidade"] == "error"
    assert resultado["saldo"] == -100.0


# --- 3. TESTES DE VALIDAÇÃO E INTEGRIDADE (SEÇÃO 7.1) ---

@pytest.mark.parametrize(
    "receita, limite, dividas",
    [
        (-100.0, 1000.0, 0.0),   # Receita negativa
        (2000.0, 0.0, 0.0),      # Limite zerado
        (2000.0, -500.0, 0.0),   # Limite negativo
        (2000.0, 1000.0, -50.0), # Dívida negativa
    ],
)
def test_configurar_orcamento_invalido(agente_teste, receita, limite, dividas):
    """Bloqueia configurações financeiras inválidas antes de alterar o estado."""
    with pytest.raises(ValueError):
        agente_teste.configurar_orcamento(receita=receita, limite=limite, dividas=dividas)


@pytest.mark.parametrize(
    "valor, categoria",
    [
        (0.0, "Alimentação"),     # Valor zerado
        (-25.0, "Alimentação"),   # Valor negativo
        (50.0, ""),               # Categoria vazia
        (50.0, "   "),            # Categoria apenas com espaços
    ],
)
def test_registrar_despesa_invalida(agente_teste, valor, categoria):
    """Garante que lançamentos inválidos disparem ValueError e não poluam o histórico."""
    agente_teste.configurar_orcamento(receita=3000.0, limite=2000.0)
    with pytest.raises(ValueError):
        agente_teste.registrar_despesa(valor=valor, categoria=categoria)

    situacao = agente_teste.analisar_situacao_atual()
    assert len(situacao["despesas"]) == 0
    assert situacao["total_despesas"] == 0.0