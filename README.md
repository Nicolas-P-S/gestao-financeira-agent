# Gestão Financeira Agent

Agente inteligente de gestão financeira pessoal. O usuário informa a receita mensal, o limite de despesas e as dívidas, registra os gastos do dia a dia, e o agente avalia a situação do orçamento, emite alertas, detecta gastos fora do padrão e sugere o que fazer.

Projeto desenvolvido para a disciplina de **Inteligência Artificial** do curso de **Ciência da Computação** da **Universidade Estadual da Paraíba (UEPB)**.

## Autores

- Nicolas Pereira de Souza
- Antônio Augusto Ramalho Nunes
- Kayky da Costa Cajuí
- Fernando José Almeida Silva Alves

## Como o agente funciona

A cada despesa registrada, o agente segue o ciclo:

1. **Perceber**: recebe a despesa (valor, categoria e descrição) pela interface.
2. **Processar**: valida os dados.
3. **Atualizar o estado interno**: grava a despesa na memória (arquivo JSON).
4. **Selecionar a ação**: aplica as regras sobre o orçamento.
5. **Executar**: devolve a análise para a interface, que exibe alertas e recomendações.

### Regras

| Situação | Condição | Alerta |
|---|---|---|
| Normal | gastos abaixo de 80% do limite | situação sob controle |
| Preventivo | gastos a partir de 80% do limite | atenção ao limite |
| Excesso | gastos acima do limite | limite excedido |
| Déficit | gastos acima da receita | despesas maiores que a receita |

- **Anomalia:** se uma despesa for 2x ou mais a média da mesma categoria (com pelo menos 3 registros anteriores), o agente avisa que o gasto está fora do padrão.
- **Recomendação:** com base no saldo e nas dívidas, o agente sugere quitar dívidas, montar uma reserva de emergência ou investir em renda fixa.

## Funcionalidades

- Configuração do orçamento (receita, limite e dívidas)
- Registro, edição e exclusão de despesas
- Painel com indicadores, situação do orçamento, recomendação, gráfico por categoria e histórico com filtro
- Botão **Simular**: gera um mês de gastos aleatório para demonstração, passando pelos diferentes estados do agente. A simulação não altera os dados salvos, e o botão **Limpar** volta aos dados reais
- Tema claro e escuro (menu ⋮ > Settings)

## Estrutura

```
app.py                  # ponto de entrada da interface (Streamlit)
src/
  agent.py              # AgenteFinanceiro: ciclo perceber → agir
  rules.py              # regras de orçamento, anomalia e recomendação
  memory.py             # memória do agente (JSON) e memória temporária
  dashboard.py          # componentes do painel
  simulacao.py          # geração dos cenários de simulação
  visual.py             # estilos, banner e cartões
assets/                 # logo e ilustrações
tests/                  # testes automatizados (pytest)
.streamlit/config.toml  # tema da interface
```

## Como executar

Requisitos: Python 3.10 ou superior.

```bash
git clone https://github.com/Nicolas-P-S/gestao-financeira-agent.git
cd gestao-financeira-agent

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

A interface abre em `http://localhost:8501`. Os dados ficam em `data/estado_financeiro.json`, que não é enviado ao repositório.

## Testes

```bash
pytest
```
