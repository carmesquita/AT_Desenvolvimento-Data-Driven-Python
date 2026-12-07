from app.dados import carregar_eventos
from app.sumarizacao import eventos_principais
from app.llm import model

#prompt de cada estilo de narração
estilos = {
    "formal": "Narre a partida em estilo formal, técnico e objetivo, como um jornalista esportivo.",
    "humoristico": "Narre a partida em estilo humorístico, descontraído e criativo, como um narrador bem-humorado.",
    "tecnico": "Narre a partida em estilo técnico, com análise detalhada dos eventos e das estatísticas, como um comentarista tático.",
}

#estatísticas por equipe
def estatisticas_equipes(eventos):
    texto = "Estatísticas:\n"
    for time in eventos["team"].unique():
        #period 5 é a disputa de pênaltis
        equipe = eventos[(eventos["team"] == time) & (eventos["period"] < 5)]
        texto += f"{time}: {len(equipe[equipe['type'] == 'Shot'])} chutes, {len(equipe[equipe['type'] == 'Pass'])} passes, {len(equipe[equipe['type'] == 'Foul Committed'])} faltas\n"
    return texto

#função que gera a narração da partida no estilo escolhido
def narrar_partida(match_id, estilo):
    eventos = carregar_eventos(match_id)
    texto_eventos = eventos_principais(eventos) + estatisticas_equipes(eventos)
    narracao = model.invoke(
        f"{estilos[estilo]} Escreva em português, em até 200 palavras. "
        f"Use apenas os dados informados e não invente placares parciais.\n{texto_eventos}"
    ).content
    return narracao