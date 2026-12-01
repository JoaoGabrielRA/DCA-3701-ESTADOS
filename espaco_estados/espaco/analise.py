"""Estabilidade, controlabilidade (U) e observabilidade (V)."""

import numpy as np

from ..nucleo import matriz as M
from ..nucleo.raizes import ordenar_para_exibicao, raizes
from .dominio import classificar_polo


def estabilidade(a, discreto=False):
    leverrier = M.caracteristico(a)
    polos = ordenar_para_exibicao(raizes(leverrier["coeficientes"]))
    classes = [classificar_polo(polo, discreto) for polo in polos]
    return {
        "coeficientes": leverrier["coeficientes"],
        "passos": leverrier["passos"],
        "polos": polos,
        "classes": classes,
        "discreto": discreto,
        "estavel": all(classe == "estavel" for classe in classes),
        "marginal": "marginal" in classes and "instavel" not in classes,
    }


def _resumo(simbolo, partes, matriz, ordem):
    escalonada = M.escalonar(matriz)
    completa = escalonada["posto"] == ordem
    return {
        "simbolo": simbolo,
        "partes": partes,
        "matriz": matriz,
        "posto": escalonada["posto"],
        "determinante": escalonada["determinante"],
        "ordem": ordem,
        "completa": completa,
        "inversa": M.inversa(matriz) if completa else None,
    }


def controlabilidade(a, b):
    """U = [B  AB  ...  A^{n-1}B]."""
    ordem = a.shape[0]
    colunas = [b]
    for _ in range(1, ordem):
        colunas.append(a @ colunas[-1])
    return _resumo("U", colunas, np.hstack(colunas), ordem)


def observabilidade(a, c):
    """V = [C; CA; ...; CA^{n-1}]."""
    ordem = a.shape[0]
    linhas = [c]
    for _ in range(1, ordem):
        linhas.append(linhas[-1] @ a)
    return _resumo("V", linhas, np.vstack(linhas), ordem)


def analisar(sistema):
    return {
        "estabilidade": estabilidade(sistema["a"], sistema.get("discreto") is True),
        "controlabilidade": controlabilidade(sistema["a"], sistema["b"]),
        "observabilidade": observabilidade(sistema["a"], sistema["c"]),
    }
