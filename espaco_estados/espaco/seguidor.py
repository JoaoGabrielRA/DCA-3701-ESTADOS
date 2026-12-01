"""Seguidor de referência para o degrau: integrador (ou acumulador) do erro e Ackermann no par aumentado."""

import numpy as np

from ..nucleo import matriz as M
from ..nucleo.raizes import ordenar_para_exibicao, raizes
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


def projetar_seguidor_da_apostila(sistema, polos_desejados):
    """Seção 7.18 da apostila: estado aumentado [x_e; u_e], u(k) = -k2 x(k) + k1 v(k), v(k) = v(k-1) + r(k) - y(k).

    Ackermann sobre Ĝ = [G H; 0 0], Ĥ = [0; 1] dá w = -K̂ξ, e (7.48) recupera os ganhos:
    [k2 k1] = (K̂ + [0 ... 1]) M^{-1}, com M = [G - I  H; CG  CH].
    """
    g, h, c = sistema["a"], sistema["b"], sistema["c"]
    ordem = g.shape[0]
    aumentado = {
        "a": np.block([[g, h], [np.zeros((1, ordem + 1))]]),
        "b": np.vstack([np.zeros((ordem, 1)), [[1.0]]]),
    }
    alocacao = projetar_realimentacao(aumentado, polos_desejados)
    if not alocacao["viavel"]:
        return {"viavel": False, "aumentado": aumentado, "alocacao": alocacao,
                "motivo": "O par aumentado da seção 7.18 não é controlável."}

    ganho_apostila = -alocacao["ganho"]  # a apostila usa w = -K̂ξ; o ganho da disciplina é u = Kx
    seletor = np.hstack([np.zeros((1, ordem)), [[1.0]]])
    juncao = np.block([[g - np.eye(ordem), h], [c @ g, c @ h]])
    inversa = M.inversa(juncao)
    if inversa is None:
        return {"viavel": False, "aumentado": aumentado, "alocacao": alocacao, "juncao": juncao,
                "motivo": "A matriz [G − I  H; CG  CH] é singular, então (7.48) não tem solução."}

    ganhos = (ganho_apostila + seletor) @ inversa
    k2, k1 = ganhos[:, :ordem], float(ganhos[0, ordem])
    # Mesma (7.48), mas com o K̂ da convenção u = Kx no lugar do K̂ da apostila: é o que o gabarito da lista usa.
    ganhos_trocados = (alocacao["ganho"] + seletor) @ inversa

    def malha_fechada(k2, k1):
        """Matriz dinâmica de (7.46), com o par [x; u]."""
        return np.block([[g, h], [k2 - k2 @ g - k1 * (c @ g), 1 - k2 @ h - k1 * (c @ h)]])

    fechada = malha_fechada(k2, k1)
    fechada_trocada = malha_fechada(ganhos_trocados[:, :ordem], float(ganhos_trocados[0, ordem]))
    entrada = np.vstack([np.zeros((ordem, 1)), [[k1]]])
    saida = np.hstack([c, [[0.0]]])
    nucleo = M.inversa(np.eye(ordem + 1) - fechada)
    ganho_estatico = None if nucleo is None else float((saida @ nucleo @ entrada)[0, 0])

    return {
        "viavel": True,
        "aumentado": aumentado,
        "alocacao": alocacao,
        "ganhoAumentado": ganho_apostila,
        "juncao": juncao,
        "juncaoInversa": inversa,
        "k2": k2,
        "k1": k1,
        "malhaFechada": fechada,
        "polosObtidos": ordenar_para_exibicao(raizes(M.caracteristico(fechada)["coeficientes"])),
        "ganhoEstatico": ganho_estatico,
        "k2Trocado": ganhos_trocados[:, :ordem],
        "k1Trocado": float(ganhos_trocados[0, ordem]),
        "polosTrocados": ordenar_para_exibicao(raizes(M.caracteristico(fechada_trocada)["coeficientes"])),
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
        "apostila": projetar_seguidor_da_apostila(sistema, polos_desejados) if aumentado["discreto"] else None,
        "ganhoEstados": ganho_completo[:, :ordem],
        "ganhoIntegral": float(ganho_completo[0, ordem]),
        "ganhoCompleto": ganho_completo,
        "malhaFechada": malha_fechada,
        "ganhoEstatico": ganho_estatico,
        "polosObtidos": alocacao["polosObtidos"],
        "polosDesejados": list(polos_desejados),
    }
