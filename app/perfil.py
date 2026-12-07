from app.dados import carregar_eventos, carregar_escalacoes

#função que calcula os minutos jogados a partir da escalação
def minutos_jogados(match_id, nome_jogador, eventos):
    fim_partida = int(eventos["minute"].max())
    escalacoes = carregar_escalacoes(match_id)
    for time in escalacoes:
        jogadores = escalacoes[time]
        jogador = jogadores[jogadores["player_name"] == nome_jogador]
        if len(jogador) > 0:
            posicoes = jogador.iloc[0]["positions"]
            #jogador que não entrou em campo
            if len(posicoes) == 0:
                return 0
            inicio = int(posicoes[0]["from"].split(":")[0])
            fim = posicoes[-1]["to"]
            #"to" vazio: ficou em campo até o fim
            fim = fim_partida if fim is None else int(fim.split(":")[0])
            return fim - inicio
    return 0

#função que monta o perfil do jogador (sem LLM): nome e estatísticas da partida em JSON
def perfil_jogador(match_id, nome_jogador):
    eventos = carregar_eventos(match_id)
    #period 5 é a disputa de pênaltis, que fica fora das estatísticas
    eventos = eventos[eventos["period"] < 5]
    jogador = eventos[eventos["player"] == nome_jogador]
    perfil = {
        "nome": nome_jogador,
        "time": jogador["team"].iloc[0] if len(jogador) > 0 else None,
        "passes": int(len(jogador[jogador["type"] == "Pass"])),
        "passes_completos": int(len(jogador[(jogador["type"] == "Pass") & (jogador["pass_outcome"].isna())])),
        "finalizacoes": int(len(jogador[jogador["type"] == "Shot"])),
        "gols": int(len(jogador[(jogador["type"] == "Shot") & (jogador["shot_outcome"] == "Goal")])),
        "desarmes": int(len(jogador[(jogador["type"] == "Duel") & (jogador["duel_type"] == "Tackle")])),
        "minutos_jogados": minutos_jogados(match_id, nome_jogador, eventos),
    }
    return perfil