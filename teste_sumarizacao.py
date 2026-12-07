from app.dados import carregar_eventos
from app.sumarizacao import eventos_principais, sumarizar_partida

#partida de exemplo
match_id = 3869685

#eventos principais convertidos em string
print("EVENTOS PRINCIPAIS:")
print(eventos_principais(carregar_eventos(match_id)))

#resumo gerado pela LLM
print("RESUMO:")
print(sumarizar_partida(match_id))