"""Seguidor de referência para o degrau: integrador (ou acumulador) do erro e Ackermann no par aumentado."""

import numpy as np

from ..nucleo import matriz as M
from .alocacao import projetar_realimentacao


def montar_aumentado(sistema):
    a, b, c = sistema["a"], sistema["b"], sistema["c"]
    discreto = sistema.get("discreto") is True
    ordem = a.shape[0]
    zero_coluna = np.zeros((ordem, 1))
    canto = 1.0 if discreto else 0.0

    return {
        "a": np.block([[a, zero_coluna], [-c, np.array([[canto]])]]),
        "b": np.vstack([b, [[0.0]]]),
        "c": np.hstack([c, [[0.0]]]),
        "referencia": np.vstack([zero_coluna, [[1.0]]]),
        "ordem": ordem + 1,
        "direto": 0.0,
        "discreto": discreto,
    }


def projetar_seguidor(sistema, polos_desejados):
    aumentado = montar_aumentado(sistema)
    ordem = sistema["a"].shape[0]

    if len(polos_desejados) != ordem + 1:
        return {
            "viavel": False,
            "aumentado": aumentado,
            "motivo": f"O seguidor tem {ordem + 1} polos (a planta de ordem {ordem} mais o integrador), "
                      f"mas foram informados {len(polos_desejados)}.",
        }

    alocacao = projetar_realimentacao(aumentado, polos_desejados)
    if not alocacao["viavel"]:
        return {
            "viavel": False,
            "aumentado": aumentado,
            "alocacao": alocacao,
            "motivo": "O sistema aumentado não é controlável: com esta planta o seguidor com integrador não "
                      "pode ter todos os polos alocados.",
        }

    ganho_completo = alocacao["ganho"]
    malha_fechada = alocacao["malhaFechada"]
    identidade = np.eye(malha_fechada.shape[0])
    nucleo = identidade - malha_fechada if aumentado["discreto"] else -malha_fechada
    inversa = M.inversa(nucleo)
    ganho_estatico = None if inversa is None else float((aumentado["c"] @ inversa @ aumentado["referencia"])[0, 0])

    return {
        "viavel": True,
        "aumentado": aumentado,
        "alocacao": alocacao,
        "ganhoEstados": ganho_completo[:, :ordem],
        "ganhoIntegral": float(ganho_completo[0, ordem]),
        "ganhoCompleto": ganho_completo,
        "malhaFechada": malha_fechada,
        "ganhoEstatico": ganho_estatico,
        "polosObtidos": alocacao["polosObtidos"],
        "polosDesejados": list(polos_desejados),
    }
