from fastapi import FastAPI, HTTPException
from app.models import MatchSummaryIn, MatchSummaryOut, PlayerProfileIn, PlayerProfileOut
from app.sumarizacao import sumarizar_partida
from app.perfil import perfil_jogador
from app.models import MatchSummaryIn, MatchSummaryOut, PlayerProfileIn, PlayerProfileOut, MatchNarrationIn, MatchNarrationOut
from app.narracao import narrar_partida, estilos
app = FastAPI()

#rota inicial
@app.get("/")
def status():
    return {"message": "OK!"}

#retorna a sumarização da partida
@app.post("/match_summary", response_model=MatchSummaryOut)
def match_summary(data: MatchSummaryIn):
    resumo = sumarizar_partida(data.match_id)
    return MatchSummaryOut(match_id=data.match_id, resumo=resumo)

#retorna o perfil detalhado do jogador
@app.post("/player_profile", response_model=PlayerProfileOut)
def player_profile(data: PlayerProfileIn):
    perfil = perfil_jogador(data.match_id, data.nome_jogador)
    #jogador sem eventos na partida: nome não encontrado
    if perfil["time"] is None:
        raise HTTPException(
            status_code=404,
            detail=f"Jogador '{data.nome_jogador}' não encontrado na partida {data.match_id}."
        )
    return PlayerProfileOut(**perfil)


#retorna a narração da partida no estilo escolhido
@app.post("/match_narration", response_model=MatchNarrationOut)
def match_narration(data: MatchNarrationIn):
    if data.estilo not in estilos:
        raise HTTPException(
            status_code=400,
            detail=f"Estilo '{data.estilo}' inválido. Use: formal, humoristico ou tecnico."
        )
    narracao = narrar_partida(data.match_id, data.estilo)
    return MatchNarrationOut(match_id=data.match_id, estilo=data.estilo, narracao=narracao)