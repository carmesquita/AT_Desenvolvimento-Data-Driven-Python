# AT - Análise de partidas de futebol

**Autora:** Carolina Gabriela Mesquita  
**Disciplina:** Desenvolvimento Data Driven Python  
**Atividade:** AT

## Descrição e objetivo

Aplicação de análise de partidas de futebol com dados abertos da StatsBomb (biblioteca StatsBombPy).
O objetivo é gerar perfis de jogadores, sumarização e narração das partidas com LLM, em duas versões independentes: FastAPI e Streamlit com agente ReAct (LangChain).

## Arquivos

- `app/dados.py`: função que recebe o ID da partida e retorna os eventos.
- `teste_dados.py`: teste da função pelo terminal.
- `requirements.txt`: bibliotecas utilizadas.
- `docs/`: prints das saídas.

## Instalação e execução

Na pasta do projeto, abra o PowerShell e execute:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente, execute o comando abaixo e repita a ativação:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Exemplos de entrada e saída

### Dados brutos da partida

Entrada: `python teste_dados.py` (partida 3895292)

Saída: as colunas dos eventos e os 5 primeiros eventos da partida (Starting XI, Half Start...).