from app.dados import carregar_eventos
from app.llm import model

#função que identifica os eventos principais da partida (gols, assistências e cartões)
#e transforma esses eventos em uma string para a LLM
def eventos_principais(eventos):
    times = list(eventos["team"].unique())
    placar = {time: 0 for time in times}
    lista = []

    #gols (period 5 é a disputa de pênaltis, que não entra no placar)
    gols = eventos[(eventos["type"] == "Shot") & (eventos["shot_outcome"] == "Goal") & (eventos["period"] < 5)]
    for _, gol in gols.iterrows():
        placar[gol["team"]] += 1
        texto = f"{gol['minute']}' - Gol de {gol['player']} ({gol['team']})"
        #assistência: passe que originou o chute do gol
        passe = eventos[eventos["id"] == gol["shot_key_pass_id"]]
        if len(passe) > 0:
            texto += f", assistência de {passe.iloc[0]['player']}"
        lista.append((gol["minute"], texto))

    #gols contra: o gol vale para o time adversário
    gols_contra = eventos[eventos["type"] == "Own Goal Against"]
    for _, gol in gols_contra.iterrows():
        adversario = [time for time in times if time != gol["team"]][0]
        placar[adversario] += 1
        lista.append((gol["minute"], f"{gol['minute']}' - Gol contra de {gol['player']} ({gol['team']})"))

    #cartões (as colunas só existem se houver cartão na partida)
    for coluna in ["foul_committed_card", "bad_behaviour_card"]:
        if coluna in eventos.columns:
            cartoes = eventos[eventos[coluna].notna()]
            for _, cartao in cartoes.iterrows():
                lista.append((cartao["minute"], f"{cartao['minute']}' - {cartao[coluna]} para {cartao['player']} ({cartao['team']})"))

    #ordena os eventos pelo minuto e monta a string
    lista.sort()
    texto_eventos = f"Placar: {times[0]} {placar[times[0]]} x {placar[times[1]]} {times[1]}\n"
    for _, texto in lista:
        texto_eventos += texto + "\n"
    return texto_eventos

#sumarização com a técnica stuff: o texto completo vai para a LLM em um único invoke
def sumarizar_partida(match_id):
    eventos = carregar_eventos(match_id)
    texto_eventos = eventos_principais(eventos)
    resumo = model.invoke(
        f"Resuma a partida em português, em até 100 palavras, de forma clara e amigável. "
        f"Use apenas os eventos informados. "
        f"Exemplo: 'O time A venceu o time B por 3 a 1. Os destaques foram os gols de João e Lucas, "
        f"além de uma assistência de Ana.'\n{texto_eventos}"
    ).content
    return resumo