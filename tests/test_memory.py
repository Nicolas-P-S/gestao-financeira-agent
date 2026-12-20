import json

import pytest
from src.memory import MemoriaFinanceira


@pytest.fixture
def memoria(tmp_path):
    return MemoriaFinanceira(str(tmp_path / "estado_teste.json"))


def test_listar_despesas_padroniza_e_descarta_invalidas(tmp_path):
    arquivo = tmp_path / "estado.json"
    arquivo.write_text(json.dumps({
        "receita_mensal": 0.0, "limite_despesas": 0.0, "dividas": 0.0,
        "despesas": [
            {"valor": 200, "categoria": " Alimentação ", "descricao": "Mercado"},
            {"valor": "50,90", "categoria": "Lazer"},
            {"valor": -5, "categoria": "X"},
            {"valor": True, "categoria": "X"},
            {"valor": 10, "categoria": "   "},
            "lixo",
        ],
    }), encoding="utf-8")

    assert MemoriaFinanceira(str(arquivo)).listar_despesas() == [
        {"valor": 200.0, "categoria": "Alimentação", "descricao": "Mercado"},
        {"valor": 50.9, "categoria": "Lazer", "descricao": ""},
    ]


def test_adicionar_despesa(memoria):
    salva = memoria.adicionar_despesa(200, " Alimentação ", "Mercado")
    assert salva == {"valor": 200.0, "categoria": "Alimentação", "descricao": "Mercado"}
    assert memoria.listar_despesas() == [salva]


@pytest.mark.parametrize("valor, categoria", [(0, "A"), (-1, "A"), ("abc", "A"), (10, ""), (10, "  ")])
def test_adicionar_despesa_invalida(memoria, valor, categoria):
    with pytest.raises(ValueError):
        memoria.adicionar_despesa(valor, categoria)
    assert memoria.listar_despesas() == []


def test_editar_despesa_altera_so_campos_informados(memoria):
    memoria.adicionar_despesa(200, "Alimentação", "Mercado")
    editada = memoria.editar_despesa(0, valor=250)
    assert editada == {"valor": 250.0, "categoria": "Alimentação", "descricao": "Mercado"}
    assert memoria.listar_despesas() == [editada]


def test_editar_despesa_invalida_nao_altera(memoria):
    memoria.adicionar_despesa(200, "Alimentação", "Mercado")
    with pytest.raises(ValueError):
        memoria.editar_despesa(0, valor=-10)
    assert memoria.listar_despesas()[0]["valor"] == 200.0


def test_excluir_despesa(memoria):
    memoria.adicionar_despesa(200, "Alimentação", "Mercado")
    memoria.adicionar_despesa(90, "Lazer", "Cinema")
    removida = memoria.excluir_despesa(0)
    assert removida["categoria"] == "Alimentação"
    assert memoria.listar_despesas() == [{"valor": 90.0, "categoria": "Lazer", "descricao": "Cinema"}]


@pytest.mark.parametrize("indice", [-1, 1, 5, "0", True])
def test_indice_inexistente(memoria, indice):
    memoria.adicionar_despesa(200, "Alimentação")
    with pytest.raises(IndexError):
        memoria.editar_despesa(indice, valor=10)
    with pytest.raises(IndexError):
        memoria.excluir_despesa(indice)


def test_memoria_temporaria_nao_grava_em_disco(tmp_path, monkeypatch):
    from src.memory import MemoriaTemporaria

    monkeypatch.chdir(tmp_path)
    armazenamento = {}
    memoria = MemoriaTemporaria(armazenamento)
    memoria.adicionar_despesa(200, "Alimentação", "Mercado")
    memoria.editar_despesa(0, valor=250)

    assert memoria.listar_despesas() == [
        {"valor": 250.0, "categoria": "Alimentação", "descricao": "Mercado"}
    ]
    assert list(tmp_path.iterdir()) == []  # nenhum arquivo criado
    # outra instância com o mesmo armazenamento enxerga os mesmos dados
    assert MemoriaTemporaria(armazenamento).listar_despesas()[0]["valor"] == 250.0


def test_carregar_dados_demo(memoria):
    estado = memoria.carregar_dados_demo()
    assert estado["receita_mensal"] == 3000.0
    assert len(memoria.listar_despesas()) == len(estado["despesas"]) > 0
