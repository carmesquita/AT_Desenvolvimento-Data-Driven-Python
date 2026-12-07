from pydantic import BaseModel

#entrada -match_summary
class MatchSummaryIn(BaseModel):
    match_id: int

#saída -match_summary
class MatchSummaryOut(BaseModel):
    match_id: int
    resumo: str

#entrada -player_profile
class PlayerProfileIn(BaseModel):
    match_id: int
    nome_jogador: str

#saída -player_profile
class PlayerProfileOut(BaseModel):
    nome: str
    time: str
    passes: int
    passes_completos: int
    finalizacoes: int
    gols: int
    desarmes: int
    minutos_jogados: int