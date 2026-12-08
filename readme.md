# AT - Análise de partidas de futebol

**Autora:** Carolina Gabriela Mesquita  
**Disciplina:** Desenvolvimento Data Driven Python  
**Link GIT:** https://github.com/carmesquita/AT_Desenvolvimento-Data-Driven-Python

## Descrição e objetivo

Aplicação de análise de partidas de futebol com os dados abertos da StatsBomb.
Gera resumo, narração e perfil de jogadores com LLM, em duas versões independentes: API com FastAPI e interface Streamlit com agente ReAct (LangChain).

## Arquivos

- `app/`: funções de dados, resumo, perfil, narração, agente e a API FastAPI (`main.py`).
- `streamlit_app.py`: interface Streamlit.
- `teste_*.py`: testes pelo terminal.
- `docs/`: prints dos testes da API.

## Instalação e execução

Na pasta do projeto, abra o PowerShell e execute:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente, execute o comando abaixo e repita a ativação:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Configure a chave do OpenRouter no terminal (vale enquanto a janela estiver aberta):

```powershell
$env:OPENROUTER_API_KEY = "SUA_CHAVE"
```

Para iniciar a API, acesse http://127.0.0.1:8001/docs depois de executar:

```powershell
python -m uvicorn app.main:app --port 8001
```

Para iniciar a interface Streamlit:

```powershell
streamlit run streamlit_app.py
```

## Alguns exemplos de entrada e saída

Partida 3869685 (final da Copa 2022).

- Resumo (`POST /match_summary`): "Terminou em empate por 3 a 3. Lionel Messi marcou aos 22' e 107', Ángel Di María aos 35' (com assistência de Alexis Mac Allister), e Kylian Mbappé fez três gols, aos 79', 80' (com assistência de Thuram) e 117'..."
- Perfil (`POST /player_profile`, "Lionel Andrés Messi Cuccittini"): 60 passes, 5 finalizações, 2 gols, 2 desarmes, 124 minutos.
- Narração (`POST /match_narration`, estilo "humoristico"): texto descontraído com os gols e as estatísticas da partida.
- Agente: "Quem deu mais passes na partida?" → Enzo Fernandez, com 94 passes.