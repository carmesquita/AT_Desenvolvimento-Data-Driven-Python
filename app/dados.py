from statsbombpy import sb

#função que recebe o ID da partida e retorna os dados brutos (eventos) da partida
def carregar_eventos(match_id):
    return sb.events(match_id=match_id)

#função que recebe o ID da partida e retorna a escalação dos dois times
def carregar_escalacoes(match_id):
    return sb.lineups(match_id=match_id)


#retorna as competições disponíveis nos dados abertos
def carregar_competicoes():
    return sb.competitions()

#retorna as partidas de uma competição e temporada
def carregar_partidas(competition_id, season_id):
    return sb.matches(competition_id=competition_id, season_id=season_id)