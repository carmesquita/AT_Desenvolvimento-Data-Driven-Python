import pandas as pd
from app.perfil import perfil_jogador

#partida teste
match_id = 3869685

#perfil em formato JSON
perfil = perfil_jogador(match_id, "Lionel Andrés Messi Cuccittini")
print("PERFIL (JSON):")
print(perfil)

#perfil em formato de tabela
print("PERFIL (TABELA):")
print(pd.DataFrame([perfil]).T)