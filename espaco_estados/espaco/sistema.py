"""Planta em espaço de estados: matrizes informadas, formas canônicas e volta a G(s)."""

import math

import numpy as np

from ..nucleo import matriz as M
from ..nucleo import polinomio as P
from .discretizacao import discretizar
from .dominio import DOMINIOS, dominio_de


def separar_parte_direta(numerador, denominador):
    den = P.normalizar(denominador)
    num = P.normalizar(numerador)
    ordem = len(den) - 1

    if len(num) <= ordem:
        return {"direto": 0.0, "numerador": P.preencher(num, ordem), "denominador": den}
    if len(num) > ordem + 1:
        raise ValueError("G(s) precisa ser própria: o grau do numerador não pode passar o do denominador.")
    direto = num[0] / den[0]
    restante = P.somar(num, P.escalar(den, -direto))[1:]
    return {"direto": direto, "numerador": P.preencher(P.normalizar(restante), ordem), "denominador": den}


def coeficientes_canonicos(numerador, denominador):
    partes = separar_parte_direta(numerador, denominador)
    den = partes["denominador"]
    return {
        "direto": partes["direto"],
        "ordem": len(den) - 1,
        "alfa": [valor / den[0] for valor in den[1:]],
        "beta": [valor / den[0] for valor in partes["numerador"]],
    }


def forma_controlavel(numerador, denominador):
    base = coeficientes_canonicos(numerador, denominador)
    ordem, alfa, beta = base["ordem"], base["alfa"], base["beta"]
    a = np.zeros((ordem, ordem))
    for i in range(ordem - 1):
        a[i, i + 1] = 1.0
    for j in range(ordem):
        a[ordem - 1, j] = -alfa[ordem - 1 - j]
    b = M.coluna([1.0 if i == ordem - 1 else 0.0 for i in range(ordem)])
    c = M.linha(beta[::-1])
    return {**base, "a": a, "b": b, "c": c, "forma": "controlavel"}


def forma_observavel(numerador, denominador):
    base = coeficientes_canonicos(numerador, denominador)
    ordem, alfa, beta = base["ordem"], base["alfa"], base["beta"]
    a = np.zeros((ordem, ordem))
    for i in range(1, ordem):
        a[i, i - 1] = 1.0
    for i in range(ordem):
        a[i, ordem - 1] = -alfa[ordem - 1 - i]
    b = M.coluna(beta[::-1])
    c = M.linha([1.0 if j == ordem - 1 else 0.0 for j in range(ordem)])
    return {**base, "a": a, "b": b, "c": c, "forma": "observavel"}


FORMAS = {
    "controlavel": {"nome": "forma canônica controlável", "montar": forma_controlavel},
    "observavel": {"nome": "forma canônica observável", "montar": forma_observavel},
}


def funcao_de_transferencia(a, b, c, direto=0.0):
    """G = C adj(sI - A) B / det(sI - A) + D, com a adjunta tirada dos passos de Faddeev-LeVerrier."""
    leverrier = M.caracteristico(a)
    numerador = [float((c @ passo["adjunta"] @ b)[0, 0]) for passo in leverrier["passos"]]
    com_direto = P.somar([0.0] + numerador, P.escalar(leverrier["coeficientes"], direto))
    return {"numerador": P.normalizar(com_direto), "denominador": leverrier["coeficientes"]}


def _planta(entrada):
    if entrada["fonte"] == "matrizes":
        a, b, c = M.matriz(entrada["a"]), M.matriz(entrada["b"]), M.matriz(entrada["c"])
        ordem = a.shape[0]
        if a.ndim != 2 or a.shape[1] != ordem:
            raise ValueError("A matriz A precisa ser quadrada.")
        if b.shape != (ordem, 1):
            raise ValueError("A matriz B precisa ter uma coluna e a mesma ordem de A.")
        if c.shape != (1, ordem):
            raise ValueError("A matriz C precisa ter uma linha e a mesma ordem de A.")
        return {"a": a, "b": b, "c": c, "direto": 0.0, "ordem": ordem, "forma": None, "origem": "matrizes"}

    forma = FORMAS.get(entrada.get("forma"), FORMAS["controlavel"])
    sistema = forma["montar"](entrada["numerador"], entrada["denominador"])
    return {
        **sistema,
        "origem": "transferencia",
        "entrada": {"numerador": list(entrada["numerador"]), "denominador": list(entrada["denominador"])},
    }


def montar_sistema(entrada):
    base = _planta(entrada)
    nome = entrada.get("dominio") if entrada.get("dominio") in DOMINIOS else "continuo"
    dominio = dominio_de(nome)

    if not dominio["discretiza"]:
        return {**base, "dominio": nome, "discreto": dominio["discreto"], "periodo": None, "discretizacao": None}

    try:
        periodo = float(entrada.get("periodo"))
    except (TypeError, ValueError):
        periodo = math.nan
    if not math.isfinite(periodo) or periodo <= 0:
        raise ValueError("O período de amostragem T precisa ser um número maior que zero.")

    discreta = discretizar(base["a"], base["b"], periodo)
    return {
        **base,
        "a": discreta["g"],
        "b": discreta["h"],
        "dominio": nome,
        "discreto": True,
        "periodo": periodo,
        "discretizacao": {**discreta, "continuo": {"a": base["a"], "b": base["b"], "c": base["c"]}},
    }
