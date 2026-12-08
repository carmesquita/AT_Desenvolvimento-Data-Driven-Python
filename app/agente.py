from langchain.agents import create_agent
from langchain.tools import tool
from app.dados import carregar_eventos
from app.sumarizacao import eventos_principais
from app.perfil import perfil_jogador
from app.llm import model

#ajustei a função de nome conferindo palavra por palavra, pois houve um erro no teste
#"Lionel Messi" não é sequencial e na StatsBomb o nome é "Lionel Andrés Messi Cuccittini"
def nome_completo(match_id, nome):
    jogadores = carregar_eventos(match_id)["player"].dropna().unique()
    for jogador in jogadores:
        encontrou = True
        for parte in nome.lower().split():
            if parte not in jogador.lower():
                encontrou = False
        if encontrou:
            return jogador
    return None

@tool
def consultar_eventos_principais(match_id: int) -> str:
    """Consulta o placar, os gols, as assistências e os cartões da partida."""
    print(f"Consultando eventos principais: {match_id}")
    return eventos_principais(carregar_eventos(match_id))

@tool
def consultar_eventos(match_id: int, tipo_evento: str, tempo: int = 0) -> str:
    """Conta um tipo de evento por jogador e retorna o ranking. Tipos: Pass (passes), Shot (finalizações), Duel (desarmes), Foul Committed (faltas). Tempo: 1 (primeiro), 2 (segundo) ou 0 (jogo todo)."""
    print(f"Consultando eventos: {tipo_evento}, tempo {tempo}")
    eventos = carregar_eventos(match_id)
    #period 5 é a disputa de pênaltis, que fica fora
    eventos = eventos[(eventos["type"] == tipo_evento) & (eventos["period"] < 5)]
    if tempo in [1, 2]:
        eventos = eventos[eventos["period"] == tempo]
    if len(eventos) == 0:
        return f"Nenhum evento do tipo {tipo_evento} encontrado."
    ranking = eventos.groupby(["player", "team"]).size().sort_values(ascending=False).head(5) #cinco jogadores com mais eventos
    texto = f"Ranking de {tipo_evento} (tempo {tempo if tempo else 'todo o jogo'}):\n"
    for (jogador, time), quantidade in ranking.items():
        texto += f"{jogador} ({time}): {quantidade}\n"
    return texto

@tool
def comparar_jogadores(match_id: int, jogador1: str, jogador2: str) -> str:
    """Compara passes, finalizações, gols, desarmes e minutos jogados de dois jogadores da partida."""
    print(f"Comparando jogadores: {jogador1} x {jogador2}")
    texto = ""
    for nome in [jogador1, jogador2]:
        jogador = nome_completo(match_id, nome)
        if jogador is None:
            texto += f"Jogador {nome} não encontrado na partida.\n"
        else:
            texto += f"{perfil_jogador(match_id, jogador)}\n"
    return texto

#cria o agente reAct com as ferramentas da partida
def criar_agente(match_id):
    return create_agent(
        model=model,
        tools=[consultar_eventos_principais, consultar_eventos, comparar_jogadores],
        system_prompt=(
            f"Você é um analista de futebol. A partida analisada tem o match_id {match_id}. "
            "Use as ferramentas para consultar os dados da partida antes de responder. "
            "Nunca invente números ou jogadores. "
            "Responda em português de forma curta."
            "Passes (Pass) não são assistências. " #ajuste com base nos testes que fiz
        ),
    )