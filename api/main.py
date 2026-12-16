"""API do controlador supervisório.

Endpoints:
- GET  /oi        teste de conexão (usado no ESP32 do Wokwi)
- POST /decisao   recebe o sol medido na hora, a previsão das próximas horas e o preço;
                  decide a carga de cada pilha com o controlador de custo, envia ao CLP
                  e devolve a decisão junto com a resposta do CLP.

A decisão só vale se o CLP aceitar. A API guarda o estado entre as chamadas (quais pilhas
estão ligadas), porque o controlador precisa saber se uma partida vai acontecer.
"""
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from api import clp_cliente
from controlador import decisao as D
from controlador import restricoes as R
from controlador import premissas as K
from controlador.evidencias import Evidencia, Registro
from controlador import perda as PERDA
from controlador import perfil as PERFIL
from controlador import investigacao as INV
from controlador import diagnostico as DG
from simulacao import correcao_ramos as CR
from simulacao import config as SC
from planta_virtual import planta as PL

import os as _os  # noqa: E402
# Só para a análise de sensibilidade (ver docs/registro_2026-12-10): troca o custo de partida nesta execução.
# Sem a variável, vale o valor de controlador/premissas.py (150 µV, Tegani 2026).
if _os.environ.get("PEM_DESG_PARTIDA_UV"):
    K.DESG_PARTIDA_V = float(_os.environ["PEM_DESG_PARTIDA_UV"]) * 1e-6

app = FastAPI(title="Controlador supervisório PEM")

from fastapi.middleware.cors import CORSMiddleware  # noqa: E402  (o painel da IA roda em outra porta)
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:8090", "http://localhost:8090"],
                   allow_methods=["GET", "POST"], allow_headers=["*"])
_ultima = {}
_ramos = CR.CorrecaoRamos()           # estado dos ramos de correção de ripple (ligados/desligados)
_trilha = Registro(K.TRILHA_LIMITE)   # registro de análise (o que foi visto, o que foi decidido, o que o CLP respondeu)
restricoes = R.restricoes   # atalho: a regra mora em controlador/restricoes.py

_estado = D.Estado()


class Situacao(BaseModel):
    hora: int = Field(ge=0, le=23, description="hora do dia (0 a 23)")
    cenario: str = Field(default="A", pattern="^(A|B)$",
        description="A: sol dedicado (Pecém). B: corte do ONS mais compra da rede (João Câmara III)")
    potencia_disponivel_kw: float | None = Field(default=None, ge=0,
        description="cenário A: potência do sol (kW). Se não for enviada, a API lê o sensor de sol pelo CLP. "
                    "No cenário B é ignorada: o grátis é o corte_kw")
    corte_kw: float | None = Field(default=None, ge=0, description="cenário B: corte do ONS nesta hora (kW, grátis)")
    previsao_corte_kw: list[float] = Field(default_factory=list,
        description="cenário B: corte previsto para as próximas horas (kW)")
    previsao_kw: list[float] = Field(default_factory=list,
                                     description="cenário A: potência prevista para as próximas horas (kW), até 12")
    preco_rs_mwh: float = Field(ge=0, description="PLD (R$/MWh). Cenário A: não usado. Cenário B: preço da compra")


class Decisao(BaseModel):
    acao: str
    carga: float = Field(description="carga da pilha A pedida (fração da nominal)")
    carga_bc: float = Field(description="carga da pilha BC pedida (fração da nominal)")
    motivo: str
    clp_aceito: bool
    clp_situacao: int
    clp_carga_aplicada: float
    clp_carga_aplicada_bc: float


@app.get("/sensores")
def sensores():
    """Valores que o CLP está lendo agora dos sensores, e os que estão com falha."""
    try:
        valores, falhas = clp_cliente.ler_todos_sensores()
    except clp_cliente.ConexaoClp as erro:
        raise HTTPException(status_code=503, detail=str(erro))
    return {"valores": valores, "falhas": falhas}


@app.get("/ultima_decisao")
def ultima_decisao():
    """A última decisão da IA, com o motivo e as restrições que pesaram."""
    return _ultima or {"acao": "ainda não decidiu"}


@app.get("/saude")
def saude():
    """Histórico e previsão de troca de cada pilha."""
    from controlador.saude import previsao_troca
    return {s: {"horas": h.horas, "partidas": h.partidas, "desgaste_v": h.desgaste_v,
                **previsao_troca(h)} for s, h in _estado.saude.items()}


@app.get("/oi")
def oi():
    return {"mensagem": "oi, eu sou a API do controlador", "versao": "controlador de custo"}


@app.post("/hora_sem_decisao")
def hora_sem_decisao():
    """Uma hora em que o CLP ficou fora: sem pedido, o CLP (watchdog) desliga as pilhas. A API conta a hora
    como parada, para que a volta seja tratada como partida (custo), e não como se a pilha nunca tivesse parado."""
    zero = {"A": 0.0, "BC": 0.0}
    _estado.registrar(dict(_estado.cargas), zero)
    _estado.cargas = dict(zero)
    _ultima.clear()
    _ultima.update({"acao": "sem decisão (CLP fora)", "carga_A": 0.0, "carga_BC": 0.0})
    _trilha.registrar(Evidencia(hora=None, fonte="CLP", dado="CLP fora (watchdog)",
                                hipotese="FALHA_CLP", decisao="sem decisão (CLP fora)",
                                resultado="pilhas desligadas pelo CLP"))
    return {"ok": True}


@app.post("/reiniciar")
def reiniciar():
    """Zera o estado (pilhas ligadas, histórico de saúde). Usar antes de cada dia simulado."""
    global _estado, _trilha
    _estado = D.Estado()
    _ultima.clear()
    _trilha = Registro(K.TRILHA_LIMITE)
    global _ramos
    _ramos = CR.CorrecaoRamos()
    return {"ok": True}


@app.get("/analise")
def analise(n: int = Query(20, ge=0, le=K.TRILHA_LIMITE)):
    """Últimos registros de análise (mais recente por último): o que foi visto, a hipótese, a decisão e o resultado."""
    return [vars(ev) for ev in _trilha.ultimas(n)]


@app.post("/decisao", response_model=Decisao)
def decisao(s: Situacao):
    try:
        sensores, falhas = clp_cliente.ler_todos_sensores()
    except clp_cliente.ConexaoClp as erro:
        raise HTTPException(status_code=503, detail=str(erro))
    if s.cenario == "B":
        return _decidir_b(s, sensores, falhas)
    if "potencia_solar" in falhas:
        raise HTTPException(status_code=503, detail="sensor de potência solar com falha (CLP)")
    if s.potencia_disponivel_kw is None:
        s.potencia_disponivel_kw = sensores["potencia_solar"]
    cargas_max, motivos = _com_diagnostico(*R.restricoes(sensores, falhas))
    previsao = s.previsao_kw[: K.HORIZONTE_PREVISAO_H]
    d = D.decidir_sol(_estado, s.potencia_disponivel_kw, previsao, cargas_max)
    cargas = d["cargas"]
    if cargas["A"] == 0 and cargas["BC"] == 0:
        acao = "esperar"
        motivo = f"sol de {s.potencia_disponivel_kw:.0f} kW não compensa operar (valor {d['valor_r']:.0f} R$)"
        if motivos:
            motivo = "; ".join(motivos)
    else:
        acao = "operar"
        motivo = (f"sol de {s.potencia_disponivel_kw:.0f} kW; valor da hora e das próximas "
                  f"{len(previsao)} h (previsão) é o melhor entre as opções que cabem")
    return _responder(s.potencia_disponivel_kw, cargas, acao, motivo, motivos, sensores, falhas, previsao,
                      hora=s.hora)


def _decidir_b(s: Situacao, sensores, falhas) -> Decisao:
    """Cenário B: o grátis é o corte do ONS; o resto é comprado da rede pelo PLD + tarifa da hora."""
    from controlador import contexto as X
    if s.corte_kw is None:
        raise HTTPException(status_code=422, detail="cenário B exige corte_kw")
    ctx = X.ctx_b(s.corte_kw, s.preco_rs_mwh, s.hora)
    futuros = [X.ctx_b(c, s.preco_rs_mwh, (s.hora + i + 1) % 24)
               for i, c in enumerate(s.previsao_corte_kw[: K.HORIZONTE_PREVISAO_H])]
    cargas_max, motivos = _com_diagnostico(*R.restricoes(sensores, falhas))
    d = D.decidir(_estado, ctx, futuros, cargas_max)
    cargas = d["cargas"]
    disponivel = ctx.limite_kw()
    if cargas["A"] == 0 and cargas["BC"] == 0:
        acao = "esperar"
        motivo = f"corte de {s.corte_kw:.0f} kW e PLD de R$ {s.preco_rs_mwh:.0f}/MWh: não compensa operar"
    else:
        acao = "operar"
        motivo = (f"corte de {s.corte_kw:.0f} kW, PLD de R$ {s.preco_rs_mwh:.0f}/MWh; a rede completa até "
                  f"{ctx.grid_max_kw:.0f} kW, a energia comprada custa o PLD + tarifa")
    return _responder(disponivel, cargas, acao, motivo, motivos, sensores, falhas, [], hora=s.hora)


def _com_diagnostico(cargas_max, motivos):
    """Diagnóstico da trilha e da saúde limita a carga quando recomenda parar ou reduzir."""
    from controlador import saude as _S
    registros = [vars(ev) for ev in _trilha.ultimas(24)]
    saude = {s: _S.previsao_troca(h) for s, h in _estado.saude.items()}
    diag = DG.diagnosticar(registros, saude)
    teto = DG.teto_de_carga(diag)
    if teto is None:
        return cargas_max, motivos
    cargas_max = {k: min(v, teto) for k, v in cargas_max.items()}
    return cargas_max, list(motivos) + [f"diagnóstico: {diag['tipo_principal']} ({diag['recomendacoes'][0]['problema']})"]


def _hipotese(falhas, motivos) -> str:
    """Rótulo da situação vista nesta hora (fatos do CLP, sem classificação de sombra: ver DECISOES.md)."""
    if falhas:
        return "FALHA_SENSOR"
    if motivos:
        return "RESTRICAO_CLP"
    return "SEM_FALHA"


def _responder(disponivel, cargas, acao, motivo, motivos, sensores, falhas, previsao, hora=None) -> Decisao:
    try:
        resposta = clp_cliente.enviar(disponivel, cargas["A"], cargas["BC"])
    except clp_cliente.ConexaoClp as erro:
        raise HTTPException(status_code=503, detail=str(erro))

    if motivos:
        motivo = motivo + " | restrições: " + "; ".join(motivos)
    _ultima.clear()
    _ultima.update({"acao": acao, "carga_A": cargas["A"], "carga_BC": cargas["BC"], "motivo": motivo,
                    "sensores": sensores, "falhas": falhas, "restricoes": motivos,
                    "previsao_kw": previsao[:3],
                    "clp_carga_aplicada": resposta["carga_aplicada"]["A"],
                    "clp_carga_aplicada_bc": resposta["carga_aplicada"]["BC"]})
    aplicada = {"A": resposta["carga_aplicada"]["A"], "BC": resposta["carga_aplicada"]["BC"]}
    teorica = PERDA.teorica_kg_h(aplicada)
    medido = None if "vazao_h2" in falhas else sensores.get("vazao_h2")
    _trilha.registrar(Evidencia(
        hora=hora, fonte="CLP",
        dado=f"sol {disponivel:.0f} kW; falhas: {', '.join(falhas) or 'nenhuma'}",
        hipotese=_hipotese(falhas, motivos), decisao=f"{acao}: A {cargas['A']:.2f}, BC {cargas['BC']:.2f}",
        resultado=("CLP aceitou" if resposta["aceito"] else f"CLP recusou (situação {resposta['situacao']})"),
        carga_media=(aplicada["A"] + aplicada["BC"]) / 2, teorica_kg=teorica, medido_kg=medido,
        perda_kg=PERDA.perda_kg_h(teorica, medido), potencial_kg=PERDA.potencial_kg_h(disponivel),
        sol_kw=disponivel))
    if not resposta["aceito"]:
        motivo = f"CLP recusou o pedido (situação {resposta['situacao']}): {motivo}"

    return Decisao(
        acao=acao,
        carga=cargas["A"],
        carga_bc=cargas["BC"],
        motivo=motivo,
        clp_aceito=resposta["aceito"],
        clp_situacao=resposta["situacao"],
        clp_carga_aplicada=resposta["carga_aplicada"]["A"],
        clp_carga_aplicada_bc=resposta["carga_aplicada"]["BC"],
    )


from api import cenarios as _cenarios  # noqa: E402


@app.get("/cenarios")
def listar_cenarios_banca():
    """Nomes dos cenários da banca."""
    return _cenarios.listar_cenarios()


@app.get("/cenarios/{nome}")
def cenario_banca(nome: str):
    """Linha do tempo e resumo de um cenário, lidos dos CSV de dados_demo/."""
    c = _cenarios.carregar_cenario(nome)
    if c is None:
        raise HTTPException(status_code=404, detail="cenário desconhecido")
    return c


@app.get("/aprendizado")
def aprendizado(dias: int = Query(60, ge=1, le=365)):
    """Curva de aprendizado da taxa de desgaste (semente fixa em premissas.py)."""
    from controlador.aprendizado_painel import curva_aprendizado
    return curva_aprendizado(dias, K.SEMENTE_APRENDIZADO)


@app.get("/perfil")
def perfil_instalacao():
    """Perfil da instalação: sensores instalados, faixa e unidade."""
    return PERFIL.carregar()


@app.get("/adaptacao")
def adaptacao():
    """Perda de produção das últimas 24 h, hipóteses testadas, alertas e log da investigação (só leitura)."""
    from controlador import diagnostico as DG
    from controlador.saude import previsao_troca
    registros = [vars(ev) for ev in _trilha.ultimas(24)]
    saude = {s: previsao_troca(h) for s, h in _estado.saude.items()}
    res = INV.investigar(registros, PERFIL.carregar())
    res["diagnostico"] = DG.diagnosticar(registros, saude)
    res["ramos"] = {"ligado": {str(f): v for f, v in _ramos.ligado.items()}, "mascara": CR.mascara(_ramos.ligado)}
    return res


class Ramos(BaseModel):
    pp: dict[str, float] = Field(description="pico a pico equivalente por frequência de ramo, ex.: {\"10000\": 0.12}")


@app.post("/ramos")
def ramos_correcao(r: Ramos):
    """Recebe o ripple por frequência, decide ligar ou desligar cada ramo e manda a máscara ao CLP (HR16)."""
    pp = {f: 0.0 for f in SC.CORRECAO_RAMOS_HZ}
    for chave, valor in r.pp.items():
        f = float(chave)
        if f in pp:
            pp[f] = max(valor, 0.0)
    res = _ramos.passo_amplitudes(pp)
    mascara = CR.mascara(res["ligado"])
    try:
        eco = clp_cliente.enviar_ramos(mascara)
    except clp_cliente.ConexaoClp as erro:
        raise HTTPException(status_code=503, detail=str(erro))
    depois = CR.ripple_depois(pp, res["ligado"])
    return {"ligado": {str(f): v for f, v in res["ligado"].items()},
            "comando": {str(f): v for f, v in res["comando"].items()},
            "mascara": mascara, "eco_clp": eco,
            "pp_antes": {str(f): pp[f] for f in pp}, "pp_depois": {str(f): depois[f] for f in depois}}


@app.get("/ramos")
def ramos_estado():
    return {"ligado": {str(f): v for f, v in _ramos.ligado.items()}, "mascara": CR.mascara(_ramos.ligado)}
