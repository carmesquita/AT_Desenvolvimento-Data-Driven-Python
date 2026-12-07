from app.dados import carregar_eventos

#partida de teste (dados abertos da StatsBomb)
eventos = carregar_eventos(3895292)

#colunas disponíveis nos eventos
print(eventos.columns)

#primeiros eventos da partida
print(eventos.head(5))