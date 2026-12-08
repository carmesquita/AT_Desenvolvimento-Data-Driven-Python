import streamlit as st
import pandas as pd
from app.dados import carregar_eventos, carregar_competicoes, carregar_partidas
from app.perfil import perfil_jogador

#funções usadas na página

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
st.dataframe(tabela, hide_index=True)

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