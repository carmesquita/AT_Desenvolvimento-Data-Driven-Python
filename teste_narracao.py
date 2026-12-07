from app.narracao import narrar_partida

#mesma partida no teste
match_id = 3869685

#uma narração para cada estilo
for estilo in ["formal", "humoristico", "tecnico"]:
    print(f"NARRAÇÃO {estilo.upper()}:")
    print(narrar_partida(match_id, estilo))
    print()