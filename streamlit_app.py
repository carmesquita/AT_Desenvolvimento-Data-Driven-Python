import streamlit as st
import pandas as pd
from app.dados import carregar_eventos, carregar_competicoes, carregar_partidas
from app.perfil import perfil_jogador
from app.sumarizacao import sumarizar_partida
from app.narracao import narrar_partida
from app.agente import criar_agente
#funções usadas

@st.cache_data
def buscar_eventos(match_id):
    return carregar_eventos(match_id)

@st.cache_data
def buscar_competicoes():
    return carregar_competicoes()

@st.cache_data
def buscar_partidas(competition_id, season_id):
    return carregar_partidas(competition_id, season_id)

@st.cache_data
def buscar_perfil(match_id, nome_jogador):
    return perfil_jogador(match_id, nome_jogador)

#guardo o resumo e a narração em cache
@st.cache_data
def gerar_resumo(match_id):
    return sumarizar_partida(match_id)

@st.cache_data
def gerar_narracao(match_id, estilo):
    return narrar_partida(match_id, estilo)

#tabela com os eventos principais (gols, gols contra e cartões)
def tabela_eventos_principais(eventos):
    #period 5 é a disputa de pênaltis, que fica fora
    eventos = eventos[eventos["period"] < 5]
    gols = eventos[(eventos["type"] == "Shot") & (eventos["shot_outcome"] == "Goal")].copy()
    gols["Evento"] = "Gol"
    gols_contra = eventos[eventos["type"] == "Own Goal Against"].copy()
    gols_contra["Evento"] = "Gol contra"
    lista = [gols, gols_contra]
    #cartões (as colunas só existem se houver cartão na partida)
    for coluna in ["foul_committed_card", "bad_behaviour_card"]:
        if coluna in eventos.columns:
            cartoes = eventos[eventos[coluna].notna()].copy()
            cartoes["Evento"] = cartoes[coluna].replace({"Yellow Card": "Cartão amarelo", "Second Yellow": "Segundo amarelo", "Red Card": "Cartão vermelho"})
            lista.append(cartoes)
    tabela = pd.concat(lista).sort_values(["minute", "second"])
    return tabela[["minute", "team", "player", "Evento"]].rename(columns={"minute": "Minuto", "team": "Equipe", "player": "Jogador"})

#estatísticas de todos os jogadores da partida (gráfico e tabela interativa)
def estatisticas_jogadores(eventos):
    eventos = eventos[eventos["period"] < 5]
    passes = eventos[eventos["type"] == "Pass"].groupby("player").size()
    finalizacoes = eventos[eventos["type"] == "Shot"].groupby("player").size()
    desarmes = eventos[(eventos["type"] == "Duel") & (eventos["duel_type"] == "Tackle")].groupby("player").size()
    tabela = pd.DataFrame({"Passes": passes, "Finalizações": finalizacoes, "Desarmes": desarmes}).fillna(0).astype(int)
    return tabela.reset_index().rename(columns={"player": "Jogador"})

st.title("⚽ Análise de partidas de futebol")
st.write("Selecione uma partida pelo ID para ver os eventos principais e o perfil de um jogador. Dados abertos da StatsBomb.")

#seleção da partida: competição e temporada no menu lateral (como no AT de Front-End)
competicoes = buscar_competicoes()
st.sidebar.header("Seleção da partida")
competicao_selecionada = st.sidebar.selectbox("Competição:", competicoes["competition_name"].unique())
temporadas = competicoes[competicoes["competition_name"] == competicao_selecionada]
temporada_selecionada = st.sidebar.selectbox("Temporada:", temporadas["season_name"])
selecao = temporadas[temporadas["season_name"] == temporada_selecionada].iloc[0]

partidas = buscar_partidas(int(selecao["competition_id"]), int(selecao["season_id"])).sort_values("match_date")

#rótulo da partida com o ID, a data e o placar
partidas["partida"] = partidas["match_id"].astype(str) + " - " + partidas["match_date"].astype(str) + " - " + partidas["home_team"] + " " + partidas["home_score"].astype(str) + " x " + partidas["away_score"].astype(str) + " " + partidas["away_team"]
partida_selecionada = st.selectbox("Selecione a partida (ID - data - placar):", partidas["partida"])
match_id = int(partidas[partidas["partida"] == partida_selecionada].iloc[0]["match_id"])
#quando a partida muda, crio um agente novo e limpo o resumo, narração e conversa
if st.session_state.get("partida_atual") != match_id:
    st.session_state["partida_atual"] = match_id
    st.session_state["agente"] = criar_agente(match_id)
    st.session_state["mensagens"] = []
    st.session_state["resumo"] = ""
    st.session_state["narracao"] = ""

with st.spinner("Carregando os eventos da partida..."):
    eventos = buscar_eventos(match_id)

tabela = tabela_eventos_principais(eventos)
times = list(eventos["team"].unique())

#placar: gols de cada equipe e gols contra para o adversário
gols_time0 = len(tabela[(tabela["Evento"] == "Gol") & (tabela["Equipe"] == times[0])]) + len(tabela[(tabela["Evento"] == "Gol contra") & (tabela["Equipe"] == times[1])])
gols_time1 = len(tabela[(tabela["Evento"] == "Gol") & (tabela["Equipe"] == times[1])]) + len(tabela[(tabela["Evento"] == "Gol contra") & (tabela["Equipe"] == times[0])])

st.subheader("Resultado da partida", divider=True)
coluna1, coluna2, coluna3 = st.columns(3)
coluna1.metric("Equipe", times[0])
coluna2.metric("Placar", f"{gols_time0} x {gols_time1}")
coluna3.metric("Equipe", times[1])

st.subheader("Eventos principais", divider=True)
#filtro para escolher quais eventos aparecem
tipos_selecionados = st.multiselect("Filtrar eventos:", tabela["Evento"].unique(), default=tabela["Evento"].unique())
st.dataframe(tabela[tabela["Evento"].isin(tipos_selecionados)], hide_index=True)

st.subheader("Perfil do jogador", divider=True)
jogador_selecionado = st.selectbox("Selecione um jogador:", eventos["player"].dropna().sort_values().unique())

perfil = buscar_perfil(int(match_id), jogador_selecionado)

st.write(f"**{perfil['nome']}** ({perfil['time']})")



#estatísticas do jogador em duas linhas de métricas
coluna1, coluna2, coluna3 = st.columns(3)
coluna1.metric("Passes", perfil["passes"])
coluna2.metric("Passes completos", perfil["passes_completos"])
coluna3.metric("Finalizações", perfil["finalizacoes"])

coluna4, coluna5, coluna6 = st.columns(3)
coluna4.metric("Gols", perfil["gols"])
coluna5.metric("Desarmes", perfil["desarmes"])
coluna6.metric("Minutos jogados", perfil["minutos_jogados"])


st.subheader("Estatísticas dos jogadores", divider=True)
estatisticas = estatisticas_jogadores(eventos)

#gráfico de barras
estatistica_selecionada = st.selectbox("Estatística:", ["Passes", "Finalizações", "Desarmes"])
ranking = estatisticas.sort_values(estatistica_selecionada, ascending=False).head(10) #10 jogadores com mais eventos
st.bar_chart(ranking, x="Jogador", y=estatistica_selecionada, sort=f"-{estatistica_selecionada}") #odenação das barras da maior para a menor quantidade da estatística escolhida

#tabela interativa com todos os jogadores
st.dataframe(estatisticas, hide_index=True)

st.subheader("Comparação entre jogadores", divider=True)
jogadores = eventos["player"].dropna().sort_values().unique()
coluna1, coluna2 = st.columns(2)
jogador1 = coluna1.selectbox("Jogador 1:", jogadores, index=0)
jogador2 = coluna2.selectbox("Jogador 2:", jogadores, index=1)

perfil1 = buscar_perfil(match_id, jogador1)
perfil2 = buscar_perfil(match_id, jogador2)

#tabela comparação
comparacao = pd.DataFrame({jogador1: perfil1, jogador2: perfil2}).drop(["nome", "time"]).astype(int)
comparacao = comparacao.rename(index={"passes": "Passes", "passes_completos": "Passes completos", "finalizacoes": "Finalizações", "gols": "Gols", "desarmes": "Desarmes", "minutos_jogados": "Minutos jogados"})
st.dataframe(comparacao)

#deixei os minutos fora do gráfico porque a escala (até 120) esconderia as outras barras
st.bar_chart(comparacao.drop("Minutos jogados"), stack=False)

#seção resumo
st.subheader("Resumo da partida", divider=True)
#usuario aciona llm
#guardo o texto no session_state para ele não sumir quando a página roda de novo e ficar mais funcional
if st.button("Gerar resumo"):
    with st.spinner("Gerando o resumo..."):
        st.session_state["resumo"] = gerar_resumo(match_id)
if st.session_state["resumo"]:
    st.write(st.session_state["resumo"])
#seção narração
st.subheader("Narração da partida", divider=True)
estilo_selecionado = st.selectbox("Estilo da narração:", ["formal", "humoristico", "tecnico"], format_func=lambda estilo: {"formal": "Formal", "humoristico": "Humorístico", "tecnico": "Técnico"}[estilo])
if st.button("Gerar narração"):
    with st.spinner("Gerando a narração..."):
        st.session_state["narracao"] = gerar_narracao(match_id, estilo_selecionado)
if st.session_state["narracao"]:
    st.write(st.session_state["narracao"])
#seçao perguntas ao agente
st.subheader("💬 Pergunte ao agente", divider=True)
st.write("Exemplos: Quem deu mais passes na partida? Qual jogador teve mais finalizações no primeiro tempo? Compare Messi e Mbappé.")

for mensagem in st.session_state["mensagens"]:
    with st.chat_message(mensagem["role"]):
        st.write(mensagem["content"])

pergunta = st.chat_input("Pergunte sobre a partida")

if pergunta and pergunta.strip():
    st.session_state["mensagens"].append({"role": "user", "content": pergunta.strip()})
    with st.chat_message("user"):
        st.write(pergunta.strip())

    try:
        #envio o histórico da conversa para o agente lembrar das perguntas anterioress
        resposta = st.session_state["agente"].invoke(
            {"messages": st.session_state["mensagens"]}
        )["messages"][-1].content

        st.session_state["mensagens"].append({"role": "assistant", "content": resposta})
        with st.chat_message("assistant"):
            st.write(resposta)

    except Exception as erro:
        st.error(f"Não foi possível consultar o agente: {erro}")