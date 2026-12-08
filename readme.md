# AT - Análise de partidas de futebol

**Autora:** Carolina Gabriela Mesquita  
**Disciplina:** Desenvolvimento Data Driven Python  
**Atividade:** AT

## Descrição e objetivo

Aplicação de análise de partidas de futebol com dados abertos da StatsBomb (biblioteca StatsBombPy).
O objetivo é gerar perfis de jogadores, sumarização e narração das partidas com LLM, em duas versões independentes: FastAPI e Streamlit com agente ReAct (LangChain).

## Arquivos

- `app/dados.py`: funções que buscam os eventos e a escalação da partida na StatsBomb.
- `app/llm.py`: configuração do modelo de linguagem (OpenRouter).
- `app/sumarizacao.py`: identifica os eventos principais e gera o resumo com a LLM.
- `app/perfil.py`: perfil do jogador com passes, finalizações, desarmes e minutos jogados.
- `app/models.py`: modelos Pydantic de entrada e saída da API.
- `app/main.py`: API FastAPI com os endpoints `/match_summary`, `/player_profile` e `/match_narratione`.
- `teste_dados.py`, `teste_sumarizacao.py`, `teste_perfil.py`: testes pelo terminal.
- `requirements.txt`: bibliotecas utilizadas.
- `docs/`: documentação do projeto.
- `app/narracao.py`: narração da partida nos estilos formal, humorístico e técnico.
- `streamlit_app.py`: interface Streamlit (seleção da partida, eventos principais e perfil do jogador).
- `teste_narracao.py`: teste da narração pelo terminal.
- `app/agente.py`: agente ReAct (LangChain) com ferramentas para consultar eventos e comparar jogadores.
- `teste_agente.py`: teste do agente pelo terminal.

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
Configure a chave do OpenRouter no terminal:

```powershell
$env:OPENROUTER_API_KEY = "SUA_CHAVE"
```

Para iniciar a API:

```powershell
python -m uvicorn app.main:app --port 8001
```

Acesse http://127.0.0.1:8001/docs para testar os endpoints.

Para iniciar a interface Streamlit:

```powershell
streamlit run streamlit_app.py
```

## Exemplos de entrada e saída

### Dados brutos da partida

Entrada: `python teste_dados.py` (partida 3895292)

Saída: as colunas dos eventos e os 5 primeiros eventos da partida (Starting XI, Half Start...).

### Sumarização da partida

Entrada: `python teste_sumarizacao.py` (partida 3869685, final da Copa 2022)

Saída: "Terminou em empate por 3 a 3. Lionel Messi marcou aos 22' e 107', Ángel Di María aos 35' (com assistência de Alexis Mac Allister), e Kylian Mbappé fez três gols, aos 79', 80' (com assistência de Marcus Thuram) e 117'. Houve diversos cartões amarelos ao longo da partida."

### Perfil do jogador

Entrada: `python teste_perfil.py` (partida 3869685, jogador "Lionel Andrés Messi Cuccittini")

Saída: {'nome': 'Lionel Andrés Messi Cuccittini', 'time': 'Argentina', 'passes': 60, 'passes_completos': 49, 'finalizacoes': 5, 'gols': 2, 'desarmes': 2, 'minutos_jogados': 124}

### API FastAPI

POST /player_profile com {"match_id": 3869685, "nome_jogador": "Lionel Andrés Messi Cuccittini"} retorna 200 com o perfil.
Jogador inexistente retorna 404. "match_id": "abc" retorna 422 (validação do Pydantic). Prints em `docs/`.

Observação: nas narrações, o modelo pode errar detalhes (minutos, placar parcial, equipe de um cartão). Os gols, assistências e estatísticas enviados vêm dos dados da StatsBomb.

### Agente ReAct

Entrada: `python teste_agente.py` (partida 3869685)

- "Quem deu mais passes na partida?" → Enzo Fernandez, com 94 passes (ferramenta consultar_eventos, Pass, tempo 0).
- "Qual jogador teve mais finalizações no primeiro tempo?" → empate entre Mac Allister e Di María, com 2 cada (Shot, tempo 1).
- "Compare Messi e Mbappé." → tabela comparando passes, finalizações, gols, desarmes e minutos (ferramenta comparar_jogadores).