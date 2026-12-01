"""Orquestra o projeto: sistema, análise, K, L, seguidor, dinâmica conjunta e simulações."""

import numpy as np

from ..nucleo import matriz as M
from ..nucleo.raizes import ordenar_para_exibicao, raizes
from .alocacao import projetar_observador, projetar_realimentacao
from .analise import analisar
from .dominio import dominio_de, todos_estaveis
from .seguidor import projetar_seguidor
from .simulacao import (
    horizonte,
    horizonte_discreto,
    medir,
    simular,
    simular_discreto,
    simular_erro,
    simular_erro_discreto,
)
from .sistema import funcao_de_transferencia, montar_sistema

OBJETIVOS = {
    "analise": {"nome": "Análise: estabilidade, controlabilidade e observabilidade", "curto": "Análise",
                "polos": []},
    "realimentacao": {"nome": "Realimentação de estados, u = Kx", "curto": "Realimentação de estados",
                      "polos": ["polosK"]},
    "observador": {"nome": "Observador de estados", "curto": "Observador de estados", "polos": ["polosL"]},
    "completo": {"nome": "Realimentação de estados e observador", "curto": "Realimentação e observador",
                 "polos": ["polosK", "polosL"]},
    "seguidor": {"nome": "Seguidor de referência para degrau", "curto": "Seguidor de referência",
                 "polos": ["polosSeguidor"]},
}


def _ganho_estatico(sistema, malha_fechada):
    identidade = np.eye(malha_fechada.shape[0])
    nucleo = identidade - malha_fechada if sistema["discreto"] else -malha_fechada
    inversa = M.inversa(nucleo)
    if inversa is None:
        return None
    return float((sistema["c"] @ inversa @ sistema["b"])[0, 0]) + sistema["direto"]


def _simular_degrau(sistema, a, b, c, polos, direto=0.0):
    if sistema["discreto"]:
        return simular_discreto(a, b, c, amostras=horizonte_discreto(polos), direto=direto,
                                periodo=sistema["periodo"])
    return simular(a, b, c, duracao=horizonte(polos), direto=direto)


def _resposta_da_realimentacao(sistema, realimentacao):
    if not realimentacao or not realimentacao["viavel"]:
        return None
    if not todos_estaveis(realimentacao["polosObtidos"], sistema["discreto"]):
        return None
    ganho_estatico = _ganho_estatico(sistema, realimentacao["malhaFechada"])
    simulacao = _simular_degrau(sistema, realimentacao["malhaFechada"], sistema["b"], sistema["c"],
                                realimentacao["polosObtidos"], sistema["direto"])
    return {"simulacao": simulacao, "ganhoEstatico": ganho_estatico, "metricas": medir(simulacao, ganho_estatico)}


def _resposta_do_observador(sistema, observador):
    if not observador or not observador["viavel"]:
        return None
    if not todos_estaveis(observador["polosObtidos"], sistema["discreto"]):
        return None
    if sistema["discreto"]:
        return simular_erro_discreto(observador["erro"], horizonte_discreto(observador["polosObtidos"]),
                                     sistema["periodo"])
    return simular_erro(observador["erro"], horizonte(observador["polosObtidos"]))


def _resposta_do_seguidor(sistema, seguidor):
    if not seguidor or not seguidor["viavel"]:
        return None
    if not todos_estaveis(seguidor["polosObtidos"], sistema["discreto"]):
        return None
    aumentado = seguidor["aumentado"]
    simulacao = _simular_degrau(sistema, seguidor["malhaFechada"], aumentado["referencia"], aumentado["c"],
                                seguidor["polosObtidos"])
    return {"simulacao": simulacao, "metricas": medir(simulacao, seguidor["ganhoEstatico"])}


def _montar_compensado(sistema, realimentacao, observador):
    """Dinâmica conjunta de ordem 2n com o controlador alimentado pelo estado estimado."""
    if not (realimentacao and realimentacao["viavel"] and observador and observador["viavel"]):
        return None
    a, b, c = sistema["a"], sistema["b"], sistema["c"]
    bk = b @ realimentacao["ganho"]
    lc = observador["ganho"] @ c
    matriz = np.block([[a, bk], [lc, a + bk - lc]])
    coeficientes = M.caracteristico(matriz)["coeficientes"]
    return {"matriz": matriz, "caracteristico": coeficientes, "polos": ordenar_para_exibicao(raizes(coeficientes))}


def projetar(entrada):
    sistema = montar_sistema(entrada)
    transferencia = funcao_de_transferencia(sistema["a"], sistema["b"], sistema["c"], sistema["direto"])
    analise = analisar(sistema)
    objetivo = entrada.get("objetivo") if entrada.get("objetivo") in OBJETIVOS else "analise"

    quer_realimentacao = objetivo in ("realimentacao", "completo")
    quer_observador = objetivo in ("observador", "completo")

    realimentacao = projetar_realimentacao(sistema, entrada["polosK"]) if quer_realimentacao else None
    observador = projetar_observador(sistema, entrada["polosL"]) if quer_observador else None
    seguidor = projetar_seguidor(sistema, entrada["polosSeguidor"]) if objetivo == "seguidor" else None

    return {
        "entrada": entrada,
        "objetivo": objetivo,
        "sistema": sistema,
        "dominio": {
            **dominio_de(sistema["dominio"]),
            "periodo": sistema["periodo"],
            "temPeriodo": sistema["periodo"] is not None,
        },
        "transferencia": transferencia,
        "analise": analise,
        "realimentacao": realimentacao,
        "observador": observador,
        "seguidor": seguidor,
        "compensado": _montar_compensado(sistema, realimentacao, observador),
        "resposta": _resposta_da_realimentacao(sistema, realimentacao),
        "erroDoObservador": _resposta_do_observador(sistema, observador),
        "respostaDoSeguidor": _resposta_do_seguidor(sistema, seguidor),
    }
