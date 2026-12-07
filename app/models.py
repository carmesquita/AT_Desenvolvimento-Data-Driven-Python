from pydantic import BaseModel

#entrada -match_summary
class MatchSummaryIn(BaseModel):
    match_id: int

#saida -match_summary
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

#entrada do endpoint match_narration
class MatchNarrationIn(BaseModel):
    match_id: int
    estilo: str

#saida do endpoint match_narration
class MatchNarrationOut(BaseModel):
    match_id: int
    estilo: str
    narracao: str    