"""Resposta ao degrau: contínua pela discretização exata, discreta pela recursão x(k+1) = Gx(k) + Hu(k)."""

import math

import numpy as np

from .discretizacao import discretizar
from .dominio import modulo

AMOSTRAS = 1200
CONSTANTES_DE_TEMPO = 10
DURACAO_MINIMA = 0.2
DURACAO_MAXIMA = 400

AMOSTRAS_MINIMAS = 12
AMOSTRAS_MAXIMAS = 160
RESIDUO_ALVO = 0.01


def horizonte(polos):
    partes = [-polo.real for polo in polos if -polo.real > 1e-9]
    if not partes:
        return 10.0
    return min(max(CONSTANTES_DE_TEMPO / min(partes), DURACAO_MINIMA), DURACAO_MAXIMA)


def horizonte_discreto(polos):
    modulos = [modulo(polo) for polo in polos if 1e-9 < modulo(polo) < 1 - 1e-9]
    if not modulos:
        return 24
    amostras = math.ceil(math.log(RESIDUO_ALVO) / math.log(max(modulos)))
    return min(max(amostras, AMOSTRAS_MINIMAS), AMOSTRAS_MAXIMAS)


def _iterar(g, h, c, total, amplitude, estado_inicial, direto):
    ordem = g.shape[0]
    estados = np.zeros((ordem, total))
    estado = np.zeros(ordem) if estado_inicial is None else np.array(estado_inicial, dtype=float)
    entrada = h[:, 0] * amplitude
    for k in range(total):
        estados[:, k] = estado
        estado = g @ estado + entrada
    saidas = c[0] @ estados + direto * amplitude
    return saidas, estados


def simular(a, b, c, duracao=10.0, amplitude=1.0, estado_inicial=None, direto=0.0):
    passo = duracao / (AMOSTRAS - 1)
    discreta = discretizar(a, b, passo)
    saidas, estados = _iterar(discreta["g"], discreta["h"], c, AMOSTRAS, amplitude, estado_inicial, direto)
    return {"tempos": np.arange(AMOSTRAS) * passo, "saidas": saidas, "estados": estados, "duracao": duracao,
            "discreta": False}


def simular_discreto(g, h, c, amostras=24, amplitude=1.0, estado_inicial=None, direto=0.0, periodo=None):
    total = amostras + 1
    saidas, estados = _iterar(g, h, c, total, amplitude, estado_inicial, direto)
    tempos = np.arange(total) * (1.0 if periodo is None else periodo)
    return {"tempos": tempos, "saidas": saidas, "estados": estados, "duracao": float(tempos[-1]),
            "discreta": True, "periodo": periodo}


def _acomodacao(tempos, normalizadas, faixa):
    ultima = len(normalizadas) - 1
    for k in range(ultima, -1, -1):
        excesso = abs(normalizadas[k] - 1) - faixa
        if excesso <= 0:
            continue
        if k == ultima:
            return math.inf
        seguinte = abs(normalizadas[k + 1] - 1) - faixa
        return float(tempos[k] + (tempos[k + 1] - tempos[k]) * excesso / (excesso - seguinte))
    return 0.0


def medir(simulacao, valor_final):
    if valor_final is None or not math.isfinite(valor_final) or abs(valor_final) < 1e-12:
        return None
    tempos, saidas = simulacao["tempos"], simulacao["saidas"]
    normalizadas = saidas / valor_final
    indice_pico = int(np.argmax(normalizadas))
    sobressinal = max(0.0, float(normalizadas[indice_pico] - 1) * 100)
    return {
        "valorFinal": valor_final,
        "pico": float(saidas[indice_pico]),
        "tempoDePico": float(tempos[indice_pico]) if sobressinal > 0 else None,
        "sobressinal": sobressinal,
        "acomodacao2": _acomodacao(tempos, normalizadas, 0.02),
        "acomodacao5": _acomodacao(tempos, normalizadas, 0.05),
    }


def _norma_do_erro(simulacao):
    return {**simulacao, "saidas": np.linalg.norm(simulacao["estados"], axis=0)}


def simular_erro(dinamica, duracao):
    """Norma do erro de estimação partindo de e(0) = [1 ... 1]."""
    ordem = dinamica.shape[0]
    simulacao = simular(dinamica, np.zeros((ordem, 1)), np.zeros((1, ordem)), duracao=duracao, amplitude=0.0,
                        estado_inicial=np.ones(ordem))
    return _norma_do_erro(simulacao)


def simular_erro_discreto(dinamica, amostras, periodo=None):
    ordem = dinamica.shape[0]
    simulacao = simular_discreto(dinamica, np.zeros((ordem, 1)), np.zeros((1, ordem)), amostras=amostras,
                                 amplitude=0.0, estado_inicial=np.ones(ordem), periodo=periodo)
    return _norma_do_erro(simulacao)
