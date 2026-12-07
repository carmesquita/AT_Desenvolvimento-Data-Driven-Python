from statsbombpy import sb

#função que recebe o ID da partida e retorna os dados brutos (eventos) da partida
def carregar_eventos(match_id):
    return sb.events(match_id=match_id)