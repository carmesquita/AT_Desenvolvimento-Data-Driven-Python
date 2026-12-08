from app.agente import criar_agente
#mantenho a mesma partida nos testes
agente = criar_agente(3869685)

# Perguntas e comparação entre jogadores
perguntas = [
    "Quem deu mais passes na partida?",
    "Qual jogador teve mais finalizações no primeiro tempo?",
    "Compare Messi e Mbappé.",
]

for pergunta in perguntas:
    resultado = agente.invoke({"messages": [{"role": "user", "content": pergunta}]})
    for i, mensagem in enumerate(resultado["messages"]):
        print(f"Mensagem {i}:")
        mensagem.pretty_print()